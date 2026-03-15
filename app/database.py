# -*- coding: utf-8 -*-
"""
数据库连接与会话管理
使用 SQLAlchemy 2.x 风格，同步方式连接 MySQL。
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import get_settings

# 读取配置中的数据库 URL
_settings = get_settings()
engine = create_engine(
    _settings.DATABASE_URL,
    pool_pre_ping=True,  # 连接前先 ping，避免使用已断开的连接
    pool_recycle=3600,   # 连接回收时间（秒）
    echo=_settings.APP_DEBUG,  # 调试时打印 SQL
)

# 会话工厂：每个请求使用一个 session，用完后关闭
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 所有模型的基类，表结构继承此类
Base = declarative_base()


def get_db():
    """
    依赖注入用：在 FastAPI 路由中通过 Depends(get_db) 获取数据库会话。
    使用 yield 确保请求结束后自动关闭 session。
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
