# -*- coding: utf-8 -*-
"""
数据库连接测试脚本
用于检查 .env 中的 DATABASE_URL 是否配置正确、能否成功连接 MySQL。

使用前请先安装依赖：pip install -r requirements.txt
在项目根目录执行：python -m scripts.test_db_connection
"""
import sys
from pathlib import Path

# 将项目根目录加入 path，保证能 import app
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))


def main():
    # 不显示数据库密码，只显示 host/database 用于确认
    from app.config import get_settings
    from sqlalchemy import text

    settings = get_settings()
    url = settings.DATABASE_URL

    # 从 URL 中解析出主机和数据库名（用于友好提示，不打印密码）
    try:
        # 格式: mysql+pymysql://user:pass@host:port/dbname
        part = url.split("@")[-1] if "@" in url else url
        host_db = part.split("/")[-1].split("?")[0]  # 取数据库名
        host = part.split("/")[0]  # host:port
    except Exception:
        host_db = "(无法解析)"
        host = "(无法解析)"

    print("正在使用 .env 中的 DATABASE_URL 连接 MySQL ...")
    print(f"  主机/端口: {host}")
    print(f"  数据库: {host_db}")
    print()

    try:
        from app.database import engine
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("连接成功：数据库连接正常。")
        return 0
    except Exception as e:
        err_msg = str(e)
        err_code = None
        # 尝试解析 pymysql 错误码（如 (1045, "Access denied...")）
        if "1045" in err_msg or "Access denied" in err_msg:
            err_code = 1045
        print("连接失败：")
        print(f"  {type(e).__name__}: {e}")
        print()
        if err_code == 1045:
            print("【1045 访问被拒绝】通常是 用户名 或 密码 错误，请重点检查：")
            print("  1. .env 中 DATABASE_URL 的 用户名、密码 是否与 MySQL 一致")
            print("  2. 密码若含特殊字符（如 @ # % &），需用 URL 编码，例如 @ → %40")
            print("  3. 整条 DATABASE_URL 不要用引号包住密码，例如：")
            print("     正确: mysql+pymysql://root:你的密码@localhost:3306/数据库名")
            print("     错误: mysql+pymysql://root:\"密码\"@localhost:3306/数据库名  （会多出引号）")
            print("  4. 在命令行用 mysql -u root -p 登录一次，确认密码正确")
        else:
            print("请检查：")
            print("  1. .env 文件是否存在，且 DATABASE_URL 已填写正确")
            print("  2. MySQL 服务是否已启动")
            print("  3. 用户名、密码、主机、端口、数据库名是否正确")
            print("  4. 是否已在 MySQL 中创建该数据库")
        return 1


if __name__ == "__main__":
    sys.exit(main())
