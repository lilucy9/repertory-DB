"""入库管理（A 负责）。"""

from __future__ import annotations

from ui.placeholder import PlaceholderFrame


class InboundFrame(PlaceholderFrame):
    title = "入库管理"
    owner = "A"
    description = "选择物料，填写入库数量和日期；库存增加并保存入库记录。"
    todo = (
        "调用 services.inventory.stock_in()，入库后不能超过最大库存。"
        "成功后刷新物料库存和入库流水，失败用 messagebox 提示。"
    )
