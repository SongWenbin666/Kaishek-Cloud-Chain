# -*- coding: utf-8 -*-
"""
库存相关的 Pydantic 模型
用于 API 请求体校验与响应序列化。
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


# ---------- 响应：单条库存 ----------
class InventoryResponse(BaseModel):
    """API 返回的库存记录（含 id、网点/等级 id、数量、更新时间）。"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    outlet_id: int
    goods_tier_id: int
    quantity: int
    updated_at: datetime


# ---------- 入库请求体 ----------
class StockInRequest(BaseModel):
    """入库：增加某网点某货物等级的数量。"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "outlet_id": 1,
                "goods_tier_id": 1,
                "quantity": 50,
                "remark": "手动入库",
            }
        }
    )
    outlet_id: int = Field(..., description="网点 id（可从「获取网点列表」接口查到）")
    goods_tier_id: int = Field(..., description="货物等级 id（可从「获取货物等级列表」查到，1~5 对应 5kg~25kg）")
    quantity: int = Field(..., gt=0, description="入库数量，必须大于 0")
    remark: str = Field(default="", description="备注，如「手动入库」")


# ---------- 出库请求体 ----------
class StockOutRequest(BaseModel):
    """出库：减少某网点某货物等级的数量；数量不得超过当前库存。"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "outlet_id": 1,
                "goods_tier_id": 1,
                "quantity": 10,
                "remark": "手动出库",
            }
        }
    )
    outlet_id: int = Field(..., description="网点 id")
    goods_tier_id: int = Field(..., description="货物等级 id")
    quantity: int = Field(..., gt=0, description="出库数量，须 ≤ 当前库存，否则报错")
    remark: str = Field(default="", description="备注，如「手动出库」")
