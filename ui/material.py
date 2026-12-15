"""物料管理（A 负责）。"""

from __future__ import annotations

from ui.placeholder import PlaceholderFrame


class MaterialFrame(PlaceholderFrame):
    title = "物料管理"
    owner = "A"
    description = "维护物料编号、名称、规格、供货单位、最大库存和最小库存。"
    todo = (
        "使用 ttk.Treeview 展示物料列表，增加新增/编辑表单。"
        "最大库存、最小库存必须校验；当前库存不能在此页面直接修改。"
    )
