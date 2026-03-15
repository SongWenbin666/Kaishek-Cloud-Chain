# -*- coding: utf-8 -*-
"""
应用配置模块
从环境变量读取配置，优先使用 .env 文件。
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置项，与 .env 中的变量对应。"""

    # 数据库连接 URL，格式：mysql+pymysql://用户:密码@主机:端口/数据库名
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/kaishek_logistics"

    # 是否开启调试（影响日志等）
    APP_DEBUG: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """获取单例配置，避免重复读环境变量。"""
    return Settings()
