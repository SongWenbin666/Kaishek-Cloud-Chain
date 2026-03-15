# -*- coding: utf-8 -*-
"""
库存 API 路由（/inventory）
按网点、货物等级查询库存，支持入库、出库；出库前校验数量避免负库存。
"""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Inventory, InventoryLog, Outlet, GoodsTier
from app.schemas.inventory import InventoryResponse, StockInRequest, StockOutRequest

router = APIRouter(prefix="/inventory", tags=["库存"])


def _get_or_create_inventory(db: Session, outlet_id: int, goods_tier_id: int) -> Inventory:
    """
    按网点、货物等级取库存记录；若不存在则创建一条数量为 0 的记录并返回。
    """
    inv = db.query(Inventory).filter(
        Inventory.outlet_id == outlet_id,
        Inventory.goods_tier_id == goods_tier_id,
    ).first()
    if inv is not None:
        return inv
    inv = Inventory(outlet_id=outlet_id, goods_tier_id=goods_tier_id, quantity=0)
    db.add(inv)
    db.flush()
    return inv


def _write_log(db: Session, outlet_id: int, goods_tier_id: int, change_type: str, quantity_delta: int, quantity_after: int, remark: str = ""):
    """写入一条库存流水。"""
    log = InventoryLog(
        outlet_id=outlet_id,
        goods_tier_id=goods_tier_id,
        change_type=change_type,
        quantity_delta=quantity_delta,
        quantity_after=quantity_after,
        ref_type="manual",
        remark=remark or "",
    )
    db.add(log)


# ---------- 列表：查询库存（可选按网点、货物等级筛选） ----------
@router.get("", response_model=list[InventoryResponse], summary="获取库存列表（可按网点/等级筛选）")
def list_inventory(
    db: Session = Depends(get_db),
    outlet_id: int | None = Query(None, description="按网点 id 筛选"),
    goods_tier_id: int | None = Query(None, description="按货物等级 id 筛选"),
):
    """不传参数返回全部；可只传 outlet_id 或 goods_tier_id 做筛选。"""
    q = db.query(Inventory)
    if outlet_id is not None:
        q = q.filter(Inventory.outlet_id == outlet_id)
    if goods_tier_id is not None:
        q = q.filter(Inventory.goods_tier_id == goods_tier_id)
    rows = q.order_by(Inventory.outlet_id, Inventory.goods_tier_id).all()
    return rows


# ---------- 按网点查库存：某网点下所有货物等级的库存 ----------
@router.get("/outlets/{outlet_id}", response_model=list[InventoryResponse], summary="按网点 id 查该网点全部库存")
def list_inventory_by_outlet(outlet_id: int, db: Session = Depends(get_db)):
    """若网点不存在返回 404。"""
    if db.query(Outlet).filter(Outlet.id == outlet_id).first() is None:
        raise HTTPException(status_code=404, detail="网点不存在")
    rows = db.query(Inventory).filter(Inventory.outlet_id == outlet_id).order_by(Inventory.goods_tier_id).all()
    return rows


# ---------- 单条库存：某网点某货物等级的库存 ----------
@router.get("/outlets/{outlet_id}/goods-tiers/{goods_tier_id}", response_model=InventoryResponse, summary="查某网点某货物等级的库存")
def get_inventory(outlet_id: int, goods_tier_id: int, db: Session = Depends(get_db)):
    """无记录时返回数量 0，不自动写库。"""
    inv = db.query(Inventory).filter(
        Inventory.outlet_id == outlet_id,
        Inventory.goods_tier_id == goods_tier_id,
    ).first()
    if inv is not None:
        return inv
    # 网点、等级存在性校验
    if db.query(Outlet).filter(Outlet.id == outlet_id).first() is None:
        raise HTTPException(status_code=404, detail="网点不存在")
    if db.query(GoodsTier).filter(GoodsTier.id == goods_tier_id).first() is None:
        raise HTTPException(status_code=404, detail="货物等级不存在")
    # 无记录视为数量 0，返回虚拟响应（不落库）
    return InventoryResponse(id=0, outlet_id=outlet_id, goods_tier_id=goods_tier_id, quantity=0, updated_at=datetime.now(timezone.utc))


# ---------- 入库 ----------
@router.post("/stock-in", response_model=InventoryResponse, status_code=200, summary="入库（增加库存）")
def stock_in(payload: StockInRequest, db: Session = Depends(get_db)):
    """增加某网点某货物等级的数量；无记录则先建再加。请求体见 Example Value。"""
    if db.query(Outlet).filter(Outlet.id == payload.outlet_id).first() is None:
        raise HTTPException(status_code=404, detail="网点不存在")
    if db.query(GoodsTier).filter(GoodsTier.id == payload.goods_tier_id).first() is None:
        raise HTTPException(status_code=404, detail="货物等级不存在")
    inv = _get_or_create_inventory(db, payload.outlet_id, payload.goods_tier_id)
    inv.quantity += payload.quantity
    _write_log(db, payload.outlet_id, payload.goods_tier_id, "stock_in", payload.quantity, inv.quantity, payload.remark)
    db.commit()
    db.refresh(inv)
    return inv


# ---------- 出库 ----------
@router.post("/stock-out", response_model=InventoryResponse, status_code=200, summary="出库（减少库存）")
def stock_out(payload: StockOutRequest, db: Session = Depends(get_db)):
    """减少某网点某货物等级的数量；不足时返回 400。请求体见 Example Value。"""
    if db.query(Outlet).filter(Outlet.id == payload.outlet_id).first() is None:
        raise HTTPException(status_code=404, detail="网点不存在")
    if db.query(GoodsTier).filter(GoodsTier.id == payload.goods_tier_id).first() is None:
        raise HTTPException(status_code=404, detail="货物等级不存在")
    inv = db.query(Inventory).filter(
        Inventory.outlet_id == payload.outlet_id,
        Inventory.goods_tier_id == payload.goods_tier_id,
    ).first()
    if inv is None or inv.quantity < payload.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"库存不足：当前数量 {inv.quantity if inv else 0}，请求出库 {payload.quantity}",
        )
    inv.quantity -= payload.quantity
    _write_log(db, payload.outlet_id, payload.goods_tier_id, "stock_out", -payload.quantity, inv.quantity, payload.remark)
    db.commit()
    db.refresh(inv)
    return inv
