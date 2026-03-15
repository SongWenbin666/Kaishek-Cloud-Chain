# -*- coding: utf-8 -*-
"""
库存流水模型（inventory_log 表）
记录每次入库/出库等变动，便于对账与审计。
"""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class InventoryLog(Base):
    """
    库存流水表：每次库存变动一条记录。
    字段说明：
    - id: 主键
    - outlet_id: 网点 id
    - goods_tier_id: 货物等级 id
    - change_type: 变动类型，如 stock_in / stock_out（后续可扩展 transfer_in, sale 等）
    - quantity_delta: 数量变化（正为入库，负为出库）
    - quantity_after: 变动后该网点该等级的总数量
    - ref_type: 关联业务类型（如 manual, transport, sale），可选
    - ref_id: 关联业务 id，可选
    - remark: 备注
    - created_at: 发生时间
    """
    __tablename__ = "inventory_log"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="主键")
    outlet_id = Column(Integer, ForeignKey("outlets.id", ondelete="CASCADE"), nullable=False, index=True, comment="网点 id")
    goods_tier_id = Column(Integer, ForeignKey("goods_tiers.id", ondelete="CASCADE"), nullable=False, index=True, comment="货物等级 id")
    change_type = Column(String(32), nullable=False, comment="变动类型: stock_in, stock_out 等")
    quantity_delta = Column(Integer, nullable=False, comment="数量变化，正入库负出库")
    quantity_after = Column(Integer, nullable=False, comment="变动后库存数量")
    ref_type = Column(String(32), default="", comment="关联业务类型，如 manual")
    ref_id = Column(Integer, default=None, comment="关联业务 id，可选")
    remark = Column(Text, default="", comment="备注")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="发生时间")
