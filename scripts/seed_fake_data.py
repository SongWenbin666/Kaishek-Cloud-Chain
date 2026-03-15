# -*- coding: utf-8 -*-
"""
假数据填充脚本：向已建好的表中插入可测试用的基础数据。
数据设计满足业务逻辑与关联性，便于联调与测试。

使用前请先执行：python -m scripts.init_db
在项目根目录执行：python -m scripts.seed_fake_data
可选参数：--force 清空现有基础数据后重新插入（慎用）
"""
import sys
import argparse
from pathlib import Path
from decimal import Decimal

# 将项目根目录加入 path，保证能 import app
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))


# ---------------------------------------------------------------------------
# 假数据定义（逻辑一致、有关联性、便于测试）
# ---------------------------------------------------------------------------
#
# 关联与约束说明：
# 1. 货物等级：严格 5 档 5/10/15/20/25 kg，编码 T5～T25，单价递增，与业务「同等级同价」一致。
# 2. 网点：编码规则 KS-城市缩写-01，覆盖华北/华东/华南/西南，便于后续做「A 站发往 B 站」等测试。
# 3. 阶段二库存：用 (outlet_id, goods_tier_id) 关联网点与货物等级；下方 INVENTORY_FAKE 为初始库存。
#

# 货物等级：5 档重量对应名称、编码、单价（元）
# 单价随重量递增，便于后续运输/销售计算校验
GOODS_TIERS_FAKE = [
    {"weight_kg": 5, "name": "5kg档", "code": "T5", "unit_price": Decimal("10.00"), "remark": "轻量档"},
    {"weight_kg": 10, "name": "10kg档", "code": "T10", "unit_price": Decimal("22.00"), "remark": "小件档"},
    {"weight_kg": 15, "name": "15kg档", "code": "T15", "unit_price": Decimal("35.00"), "remark": "中件档"},
    {"weight_kg": 20, "name": "20kg档", "code": "T20", "unit_price": Decimal("48.00"), "remark": "大件档"},
    {"weight_kg": 25, "name": "25kg档", "code": "T25", "unit_price": Decimal("60.00"), "remark": "重件档"},
]

# 网点：模拟凯申物流多区域网点，编码规则 KS-区域缩写-序号，便于后续运输/销售测试
OUTLETS_FAKE = [
    {"name": "凯申物流-北京朝阳站", "code": "KS-BJ-01", "address": "北京市朝阳区某某路1号", "contact": "010-88880001", "remark": "华北区"},
    {"name": "凯申物流-上海浦东站", "code": "KS-SH-01", "address": "上海市浦东新区某某大道100号", "contact": "021-68881234", "remark": "华东区"},
    {"name": "凯申物流-广州天河站", "code": "KS-GZ-01", "address": "广东省广州市天河区某某街88号", "contact": "020-38885678", "remark": "华南区"},
    {"name": "凯申物流-深圳南山站", "code": "KS-SZ-01", "address": "广东省深圳市南山区科技园路66号", "contact": "0755-26667890", "remark": "华南区"},
    {"name": "凯申物流-杭州西湖站", "code": "KS-HZ-01", "address": "浙江省杭州市西湖区文三路200号", "contact": "0571-88990123", "remark": "华东区"},
    {"name": "凯申物流-成都武侯站", "code": "KS-CD-01", "address": "四川省成都市武侯区某某大道300号", "contact": "028-85551234", "remark": "西南区"},
]

# 初始库存（阶段二）：(outlet_id, goods_tier_id, quantity)，需在网点与货物等级插入后执行，id 与 seed 顺序一致
# 北京(1)、上海(2) 各若干等级有货，便于测试出库与按网点查询
INVENTORY_FAKE = [
    {"outlet_id": 1, "goods_tier_id": 1, "quantity": 100},
    {"outlet_id": 1, "goods_tier_id": 2, "quantity": 50},
    {"outlet_id": 1, "goods_tier_id": 3, "quantity": 30},
    {"outlet_id": 2, "goods_tier_id": 1, "quantity": 80},
    {"outlet_id": 2, "goods_tier_id": 2, "quantity": 40},
    {"outlet_id": 2, "goods_tier_id": 4, "quantity": 20},
    {"outlet_id": 3, "goods_tier_id": 1, "quantity": 60},
]


def seed_goods_tiers(session, force: bool = False):
    """
    填充货物等级表。
    若 force=True 则先删除已有数据再插入；否则若已有任意一条则跳过整表。
    """
    from app.models import GoodsTier

    if not force and session.query(GoodsTier).first() is not None:
        print("  [跳过] goods_tiers 表已有数据，未插入")
        return 0
    if force:
        session.query(GoodsTier).delete()

    for row in GOODS_TIERS_FAKE:
        session.add(GoodsTier(**row))
    session.commit()
    print(f"  [OK] goods_tiers 已插入 {len(GOODS_TIERS_FAKE)} 条（5/10/15/20/25kg 五档）")
    return len(GOODS_TIERS_FAKE)


def seed_outlets(session, force: bool = False):
    """
    填充网点表。
    若 force=True 则先删除已有数据再插入；否则若已有任意一条则跳过整表。
    """
    from app.models import Outlet

    if not force and session.query(Outlet).first() is not None:
        print("  [跳过] outlets 表已有数据，未插入")
        return 0
    if force:
        session.query(Outlet).delete()

    for row in OUTLETS_FAKE:
        session.add(Outlet(**row))
    session.commit()
    print(f"  [OK] outlets 已插入 {len(OUTLETS_FAKE)} 条（6 个区域网点）")
    return len(OUTLETS_FAKE)


def seed_inventory(session, force: bool = False):
    """
    填充库存表（依赖网点、货物等级已存在）。
    若 force=True 则先清空 inventory_log、inventory 再插入；否则若已有库存则跳过。
    """
    from app.models import Inventory, InventoryLog

    if force:
        session.query(InventoryLog).delete()
        session.query(Inventory).delete()
        session.commit()
    elif session.query(Inventory).first() is not None:
        print("  [跳过] inventory 表已有数据，未插入")
        return 0

    for row in INVENTORY_FAKE:
        inv = Inventory(outlet_id=row["outlet_id"], goods_tier_id=row["goods_tier_id"], quantity=row["quantity"])
        session.add(inv)
        session.flush()
        log = InventoryLog(
            outlet_id=row["outlet_id"],
            goods_tier_id=row["goods_tier_id"],
            change_type="stock_in",
            quantity_delta=row["quantity"],
            quantity_after=row["quantity"],
            ref_type="seed",
            remark="初始入库（假数据）",
        )
        session.add(log)
    session.commit()
    print(f"  [OK] inventory 已插入 {len(INVENTORY_FAKE)} 条（含流水记录）")
    return len(INVENTORY_FAKE)


def main():
    parser = argparse.ArgumentParser(description="填充凯申物流测试用假数据（网点、货物等级、库存）")
    parser.add_argument("--force", action="store_true", help="清空 outlets、goods_tiers、inventory 后重新插入")
    args = parser.parse_args()

    from app.database import SessionLocal
    from app.models import Outlet, GoodsTier, Inventory, InventoryLog  # 确保表已注册

    db = SessionLocal()
    try:
        print("开始填充假数据...")
        # --force 时先清空库存与流水（外键依赖网点、货物等级），再清空并重插后两者
        if args.force:
            db.query(InventoryLog).delete()
            db.query(Inventory).delete()
            db.commit()
        seed_goods_tiers(db, force=args.force)
        seed_outlets(db, force=args.force)
        seed_inventory(db, force=args.force)
        print("假数据填充完成。")
    except Exception as e:
        db.rollback()
        print(f"填充失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
