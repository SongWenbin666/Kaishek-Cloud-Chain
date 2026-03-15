# -*- coding: utf-8 -*-
"""
Kaishek 凯申物流 - FastAPI 应用入口
阶段一：基础数据与配置（网点、货物等级）
"""
from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from app.routers import outlets, goods_tiers

app = FastAPI(
    title="Kaishek 凯申物流",
    description="网点与货物等级管理 API（阶段一）",
    version="0.1.0",
    # 关闭默认从 jsdelivr CDN 加载文档（避免被浏览器跟踪防护拦截导致 /docs 空白）
    docs_url=None,
    redoc_url=None,
)

# 自定义 /docs：使用 unpkg CDN 加载 Swagger UI，多数环境下不会被跟踪防护拦截
@app.get("/docs", include_in_schema=False)
async def swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        swagger_js_url="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui-bundle.js",
        swagger_css_url="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui.css",
    )


# 自定义 /redoc：同样使用 unpkg，避免 ReDoc 空白
@app.get("/redoc", include_in_schema=False)
async def redoc_html():
    return get_redoc_html(
        openapi_url=app.openapi_url,
        title=app.title + " - ReDoc",
        redoc_js_url="https://unpkg.com/redoc@2.1.3/bundles/redoc.standalone.js",
        redoc_favicon_url="",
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
