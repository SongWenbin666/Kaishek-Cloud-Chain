# -*- coding: utf-8 -*-
"""
初始化数据库脚本：创建所有表（outlets、goods_tiers 等）。
在项目根目录执行：python -m scripts.init_db
注意：需先创建 MySQL 数据库（如 kaishek_logistics），并配置好 .env 中的 DATABASE_URL。
"""
import sys
from pathlib import Path

# 将项目根目录加入 path，保证能 import app
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))

from app.database import engine, Base
from app.models import Outlet, GoodsTier, Inventory, InventoryLog  # 导入模型以注册表


def main():
    """根据当前模型创建所有表；若表已存在则不会重复创建。"""
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成：outlets, goods_tiers, inventory, inventory_log")


if __name__ == "__main__":
    main()
