# -*- coding: utf-8 -*-
"""
网点 API 路由（/outlets）
提供网点的增删改查。
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Outlet
from app.schemas.outlet import OutletCreate, OutletUpdate, OutletResponse

router = APIRouter(prefix="/outlets", tags=["网点"])


# ---------- 列表：获取所有网点 ----------
@router.get("", response_model=list[OutletResponse])
def list_outlets(db: Session = Depends(get_db)):
    """
    获取网点列表。
    返回所有网点，按 id 升序。
    """
    outlets = db.query(Outlet).order_by(Outlet.id).all()
    return outlets


# ---------- 详情：根据 id 获取单个网点 ----------
@router.get("/{outlet_id}", response_model=OutletResponse)
def get_outlet(outlet_id: int, db: Session = Depends(get_db)):
    """
    根据 id 获取网点详情。
    若不存在则返回 404。
    """
    outlet = db.query(Outlet).filter(Outlet.id == outlet_id).first()
    if not outlet:
        raise HTTPException(status_code=404, detail="网点不存在")
    return outlet


# ---------- 创建：新增网点 ----------
@router.post("", response_model=OutletResponse, status_code=201)
def create_outlet(payload: OutletCreate, db: Session = Depends(get_db)):
    """
    新增网点。
    若 code 已存在则返回 400。
    """
    # 检查编码是否已存在
    existing = db.query(Outlet).filter(Outlet.code == payload.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="网点编码已存在")
    # 构造 ORM 对象并写入库
    outlet = Outlet(
        name=payload.name,
        code=payload.code,
        address=payload.address or "",
        contact=payload.contact or "",
        remark=payload.remark or "",
    )
    db.add(outlet)
    db.commit()
    db.refresh(outlet)
    return outlet


# ---------- 更新：根据 id 更新网点 ----------
@router.patch("/{outlet_id}", response_model=OutletResponse)
def update_outlet(outlet_id: int, payload: OutletUpdate, db: Session = Depends(get_db)):
    """
    根据 id 更新网点。
    只更新 payload 中提供的字段；若 code 修改后与其它网点冲突则返回 400。
    """
    outlet = db.query(Outlet).filter(Outlet.id == outlet_id).first()
    if not outlet:
        raise HTTPException(status_code=404, detail="网点不存在")
    # 若提交了 code，检查是否与其它网点重复（排除自己）
    if payload.code is not None and payload.code != outlet.code:
        existing = db.query(Outlet).filter(Outlet.code == payload.code).first()
        if existing:
            raise HTTPException(status_code=400, detail="网点编码已存在")
    # 只更新非 None 字段
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(outlet, key, value)
    db.commit()
    db.refresh(outlet)
    return outlet


# ---------- 删除：根据 id 删除网点 ----------
@router.delete("/{outlet_id}", status_code=204)
def delete_outlet(outlet_id: int, db: Session = Depends(get_db)):
    """
    根据 id 删除网点。
    若不存在则返回 404；删除后无响应体。
    """
    outlet = db.query(Outlet).filter(Outlet.id == outlet_id).first()
    if not outlet:
        raise HTTPException(status_code=404, detail="网点不存在")
    db.delete(outlet)
    db.commit()
    return None
