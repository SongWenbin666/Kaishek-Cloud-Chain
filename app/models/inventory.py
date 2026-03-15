# -*- coding: utf-8 -*-
"""
库存模型（inventory 表）
记录每个网点、每种货物等级的当前库存数量，供运输与销售扣减/增加。
"""
from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Inventory(Base):
    """
    库存表：网点 + 货物等级 -> 数量。
    唯一约束 (outlet_id, goods_tier_id)，同一网点同一等级仅一条记录，数量可增减。
    字段说明：
    - id: 主键
    - outlet_id: 网点 id，外键 -> outlets.id
    - goods_tier_id: 货物等级 id，外键 -> goods_tiers.id
    - quantity: 当前数量（件/箱等，非负）
    - updated_at: 最后更新时间
    """
    __tablename__ = "inventory"
    __table_args__ = (UniqueConstraint("outlet_id", "goods_tier_id", name="uq_inventory_outlet_tier"),)

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="主键")
    outlet_id = Column(Integer, ForeignKey("outlets.id", ondelete="CASCADE"), nullable=False, index=True, comment="网点 id")
    goods_tier_id = Column(Integer, ForeignKey("goods_tiers.id", ondelete="CASCADE"), nullable=False, index=True, comment="货物等级 id")
    quantity = Column(Integer, nullable=False, default=0, comment="当前数量，非负")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="最后更新时间")
