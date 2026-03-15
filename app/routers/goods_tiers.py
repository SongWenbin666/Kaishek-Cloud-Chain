# -*- coding: utf-8 -*-
"""
货物等级 API 路由（/goods-tiers）
提供货物等级（5kg/10kg/15kg/20kg/25kg）的增删改查。
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import GoodsTier
from app.schemas.goods_tier import GoodsTierCreate, GoodsTierUpdate, GoodsTierResponse

router = APIRouter(prefix="/goods-tiers", tags=["货物等级"])


# 允许的重量档位（公斤）
ALLOWED_WEIGHT_KG = (5, 10, 15, 20, 25)


def _validate_weight_kg(weight_kg: int) -> None:
    """校验 weight_kg 是否在允许的 5 档内，否则抛 400。"""
    if weight_kg not in ALLOWED_WEIGHT_KG:
        raise HTTPException(
            status_code=400,
            detail=f"重量必须为以下之一：{ALLOWED_WEIGHT_KG}",
        )


# ---------- 列表：获取所有货物等级 ----------
@router.get("", response_model=list[GoodsTierResponse], summary="获取货物等级列表")
def list_goods_tiers(db: Session = Depends(get_db)):
    """按重量 5/10/15/20/25 kg 升序返回；id 1~5 对应各档。"""
    tiers = db.query(GoodsTier).order_by(GoodsTier.weight_kg).all()
    return tiers


# ---------- 详情：根据 id 获取单个货物等级 ----------
@router.get("/{tier_id}", response_model=GoodsTierResponse, summary="根据 id 获取货物等级详情")
def get_goods_tier(tier_id: int, db: Session = Depends(get_db)):
    """若不存在则返回 404。"""
    tier = db.query(GoodsTier).filter(GoodsTier.id == tier_id).first()
    if not tier:
        raise HTTPException(status_code=404, detail="货物等级不存在")
    return tier


# ---------- 创建：新增货物等级 ----------
@router.post("", response_model=GoodsTierResponse, status_code=201, summary="新增货物等级")
def create_goods_tier(payload: GoodsTierCreate, db: Session = Depends(get_db)):
    """weight_kg 只能填 5/10/15/20/25，且不能与已有等级重复。请求体见 Example Value。"""
    _validate_weight_kg(payload.weight_kg)
    existing = db.query(GoodsTier).filter(GoodsTier.weight_kg == payload.weight_kg).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"已存在 {payload.weight_kg}kg 等级")
    tier = GoodsTier(
        weight_kg=payload.weight_kg,
        name=payload.name,
        code=payload.code or "",
        unit_price=payload.unit_price,
        remark=payload.remark or "",
    )
    db.add(tier)
    db.commit()
    db.refresh(tier)
    return tier


# ---------- 更新：根据 id 更新货物等级 ----------
@router.patch("/{tier_id}", response_model=GoodsTierResponse, summary="根据 id 更新货物等级")
def update_goods_tier(tier_id: int, payload: GoodsTierUpdate, db: Session = Depends(get_db)):
    """若修改 weight_kg 仍须为 5/10/15/20/25 且不与其它记录重复。"""
    tier = db.query(GoodsTier).filter(GoodsTier.id == tier_id).first()
    if not tier:
        raise HTTPException(status_code=404, detail="货物等级不存在")
    if payload.weight_kg is not None:
        _validate_weight_kg(payload.weight_kg)
        if payload.weight_kg != tier.weight_kg:
            existing = db.query(GoodsTier).filter(GoodsTier.weight_kg == payload.weight_kg).first()
            if existing:
                raise HTTPException(status_code=400, detail=f"已存在 {payload.weight_kg}kg 等级")
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(tier, key, value)
    db.commit()
    db.refresh(tier)
    return tier


# ---------- 删除：根据 id 删除货物等级 ----------
@router.delete("/{tier_id}", status_code=204, summary="根据 id 删除货物等级")
def delete_goods_tier(tier_id: int, db: Session = Depends(get_db)):
    """若不存在则返回 404；成功时无响应体。"""
    tier = db.query(GoodsTier).filter(GoodsTier.id == tier_id).first()
    if not tier:
        raise HTTPException(status_code=404, detail="货物等级不存在")
    db.delete(tier)
    db.commit()
    return None
