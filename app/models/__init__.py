# -*- coding: utf-8 -*-
# 导出所有模型，便于 from app.models import Outlet, GoodsTier 等
from app.models.outlet import Outlet
from app.models.goods_tier import GoodsTier

__all__ = ["Outlet", "GoodsTier"]
