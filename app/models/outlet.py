# -*- coding: utf-8 -*-
"""
网点模型（outlets 表）
表示物流站点，可参与运输与销售。
"""
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class Outlet(Base):
    """
    网点表：凯申物流的各个站点。
    字段说明：
    - id: 主键
    - name: 网点名称
    - code: 网点编码（唯一，便于接口与报表引用）
    - address: 地址
    - contact: 联系电话（可选）
    - remark: 备注
    - created_at / updated_at: 创建、更新时间
    """

    __tablename__ = "outlets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, comment="主键")
    name = Column(String(128), nullable=False, comment="网点名称")
    code = Column(String(32), unique=True, nullable=False, index=True, comment="网点编码，唯一")
    address = Column(String(256), default="", comment="地址")
    contact = Column(String(64), default="", comment="联系电话")
    remark = Column(Text, default="", comment="备注")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
