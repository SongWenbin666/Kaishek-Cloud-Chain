# -*- coding: utf-8 -*-
"""
网点相关的 Pydantic 模型
用于 API 请求体校验与响应序列化。
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


# ---------- 创建网点：请求体 ----------
class OutletCreate(BaseModel):
    """创建网点时客户端提交的字段。"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "凯申物流-北京朝阳站",
                "code": "KS-BJ-01",
                "address": "北京市朝阳区某某路1号",
                "contact": "010-88880001",
                "remark": "华北区",
            }
        }
    )
    name: str = Field(..., min_length=1, max_length=128, description="网点名称（必填）")
    code: str = Field(..., min_length=1, max_length=32, description="网点编码，唯一，如 KS-BJ-01")
    address: str = Field(default="", max_length=256, description="地址")
    contact: str = Field(default="", max_length=64, description="联系电话")
    remark: str = Field(default="", description="备注")


# ---------- 更新网点：请求体（全部可选） ----------
class OutletUpdate(BaseModel):
    """更新网点时客户端可提交的字段，均为可选；只填要改的项。"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "凯申物流-北京朝阳站（已更名）",
                "address": "北京市朝阳区新地址100号",
            }
        }
    )
    name: Optional[str] = Field(None, min_length=1, max_length=128, description="网点名称")
    code: Optional[str] = Field(None, min_length=1, max_length=32, description="网点编码")
    address: Optional[str] = Field(None, max_length=256, description="地址")
    contact: Optional[str] = Field(None, max_length=64, description="联系电话")
    remark: Optional[str] = Field(None, description="备注")


# ---------- 响应：返回给前端的网点信息 ----------
class OutletResponse(BaseModel):
    """API 返回的网点信息，包含数据库生成字段。"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    address: str
    contact: str
    remark: str
    created_at: datetime
    updated_at: datetime
