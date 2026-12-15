"""库存查询与月报（A 负责）。"""

from __future__ import annotations

from ui.placeholder import PlaceholderFrame


class ReportFrame(PlaceholderFrame):
    title = "库存查询/月报"
    owner = "A"
    description = "按物料、供货单位、月份查询库存及本月入库/出库/结存情况。"
    todo = (
        "调用 services.inventory.monthly_report() 展示月报，"
        "用 Treeview 显示结果；低库存/库存过高给出明显提示；"
        "支持导出 CSV 后用系统打印。"
    )
