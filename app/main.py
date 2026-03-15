# -*- coding: utf-8 -*-
"""
Kaishek 凯申物流 - FastAPI 应用入口
阶段一：基础数据与配置（网点、货物等级）
"""
from fastapi import FastAPI
from app.routers import outlets, goods_tiers

app = FastAPI(
    title="Kaishek 凯申物流",
    description="网点与货物等级管理 API（阶段一）",
    version="0.1.0",
)

# 注册路由：网点、货物等级
app.include_router(outlets.router)
app.include_router(goods_tiers.router)


@app.get("/")
def root():
    """根路径：简单欢迎与文档链接。"""
    return {
        "message": "Kaishek 凯申物流 API",
        "docs": "/docs",
        "openapi": "/openapi.json",
    }
