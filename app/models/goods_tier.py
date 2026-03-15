# -*- coding: utf-8 -*-
"""
货物等级模型（goods_tiers 表）
货物按重量分为 5 档：5kg、10kg、15kg、20kg、25kg，同等级同价。
"""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class GoodsTier(Base):
    """
    货物等级表：定义重量档位及单价。
    字段说明：
    - id: 主键
    - weight_kg: 重量（公斤），取值为 5/10/15/20/25 之一，唯一
    - name: 等级名称（如 "5kg档"）
    - code: 等级编码（如 "T5"），可选，便于引用
    - unit_price: 单价（元），同等级货物统一价格
    - remark: 备注
    - created_at / updated_at: 创建、更新时间
    """

    __tablename__ = "goods_tiers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="主键")
    weight_kg = Column(Integer, unique=True, nullable=False, index=True, comment="重量(kg)，取值 5/10/15/20/25")
    name = Column(String(64), nullable=False, comment="等级名称，如 5kg档")
    code = Column(String(16), default="", comment="等级编码，如 T5")
    unit_price = Column(Numeric(12, 2), nullable=False, default=0, comment="单价(元)，同等级统一价格")
    remark = Column(Text, default="", comment="备注")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
