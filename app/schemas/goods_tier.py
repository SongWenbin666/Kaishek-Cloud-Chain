# -*- coding: utf-8 -*-
"""
货物等级相关的 Pydantic 模型
用于 API 请求体校验与响应序列化。
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


# ---------- 创建货物等级：请求体 ----------
class GoodsTierCreate(BaseModel):
    """创建货物等级时客户端提交的字段。"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "weight_kg": 5,
                "name": "5kg档",
                "code": "T5",
                "unit_price": "10.00",
                "remark": "轻量档",
            }
        }
    )
    weight_kg: int = Field(..., description="重量(kg)，只能填 5 / 10 / 15 / 20 / 25 之一")
    name: str = Field(..., min_length=1, max_length=64, description="等级名称，如 5kg档")
    code: str = Field(default="", max_length=16, description="等级编码，如 T5")
    unit_price: Decimal = Field(..., ge=0, description="单价(元)，数字或字符串如 10.00")
    remark: str = Field(default="", description="备注")


# ---------- 更新货物等级：请求体（全部可选） ----------
class GoodsTierUpdate(BaseModel):
    """更新货物等级时客户端可提交的字段，均为可选；只填要改的项。"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "unit_price": "22.50",
                "remark": "已调价",
            }
        }
    )
    weight_kg: Optional[int] = Field(None, description="重量(kg)，仅限 5/10/15/20/25")
    name: Optional[str] = Field(None, min_length=1, max_length=64, description="等级名称")
    code: Optional[str] = Field(None, max_length=16, description="等级编码")
    unit_price: Optional[Decimal] = Field(None, ge=0, description="单价(元)")
    remark: Optional[str] = Field(None, description="备注")


# ---------- 响应：返回给前端的货物等级信息 ----------
class GoodsTierResponse(BaseModel):
    """API 返回的货物等级信息。"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    weight_kg: int
    name: str
    code: str
    unit_price: Decimal
    remark: str
    created_at: datetime
    updated_at: datetime
