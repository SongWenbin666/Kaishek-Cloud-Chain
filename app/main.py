# -*- coding: utf-8 -*-
"""
Kaishek 凯申物流 - FastAPI 应用入口
阶段一：基础数据与配置（网点、货物等级）
"""
from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from app.routers import outlets, goods_tiers, inventory

app = FastAPI(
    title="Kaishek 凯申物流",
    description="""
## 接口说明（中文）

- **网点**：物流站点的新增、修改、删除、查询；编码需唯一。
- **货物等级**：5 档重量（5/10/15/20/25 kg）及单价维护。
- **库存**：按网点与货物等级查询、入库、出库；出库时不可超过当前库存。

请求体请参考下方各接口中的 **Example Value** 示例填写，避免格式错误。
    """.strip(),
    version="0.1.0",
    docs_url=None,
    redoc_url=None,
)

# 自定义 /docs：使用 unpkg CDN，并限制默认展开以简化页面
@app.get("/docs", include_in_schema=False)
async def swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        swagger_js_url="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui-bundle.js",
        swagger_css_url="https://unpkg.com/swagger-ui-dist@5.9.0/swagger-ui.css",
        swagger_ui_parameters={
            "docExpansion": "list",           # 默认只展开接口列表，不展开每项详情
            "defaultModelsExpandDepth": 0,     # 不展开下方 Model 结构，减少干扰
            "displayRequestDuration": True,   # 显示请求耗时
        },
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


# 注册路由：网点、货物等级、库存
app.include_router(outlets.router)
app.include_router(goods_tiers.router)
app.include_router(inventory.router)


@app.get("/")
def root():
    """根路径：简单欢迎与文档链接。"""
    return {
        "message": "Kaishek 凯申物流 API",
        "docs": "/docs",
        "openapi": "/openapi.json",
    }
