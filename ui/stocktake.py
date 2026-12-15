"""库存盘点（B 负责）。"""

from __future__ import annotations

from ui.placeholder import PlaceholderFrame


class StocktakeFrame(PlaceholderFrame):
    title = "库存盘点"
    owner = "B"
    description = "录入实盘数量，自动计算差异并更新当前库存。"
    todo = (
        "选择物料、录入实盘数量，调用 services.inventory.stocktake()。"
        "保存盘点记录后刷新库存和盘盈盘亏结果。"
    )
