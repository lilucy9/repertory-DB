"""出库管理（B 负责）。"""

from __future__ import annotations

from ui.placeholder import PlaceholderFrame


class OutboundFrame(PlaceholderFrame):
    title = "出库管理"
    owner = "B"
    description = "选择物料，填写出库数量和日期；库存减少并保存出库记录。"
    todo = (
        "调用 services.inventory.stock_out()，库存不足时拦截并提示。"
        "成功后刷新物料库存和出库流水。"
    )
