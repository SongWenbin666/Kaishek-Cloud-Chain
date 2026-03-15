# -*- coding: utf-8 -*-
"""
项目根目录入口：使用 uvicorn 启动 app.main 中的 FastAPI 应用。
命令行运行：python main.py 或 uvicorn app.main:app --reload
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
