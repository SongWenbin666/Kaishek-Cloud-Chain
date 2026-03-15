# -*- coding: utf-8 -*-
# 导出所有模型，便于 from app.models import Outlet, GoodsTier, Inventory, InventoryLog 等
from app.models.outlet import Outlet
from app.models.goods_tier import GoodsTier
from app.models.inventory import Inventory
from app.models.inventory_log import InventoryLog

__all__ = ["Outlet", "GoodsTier", "Inventory", "InventoryLog"]
