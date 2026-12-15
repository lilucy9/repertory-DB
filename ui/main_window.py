"""主窗口：登录成功后展示 5 个选项卡（B 负责）。"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from ui.inbound import InboundFrame
from ui.material import MaterialFrame
from ui.outbound import OutboundFrame
from ui.report import ReportFrame
from ui.stocktake import StocktakeFrame


class MainWindow:
    def __init__(self, user: dict) -> None:
        self.user = user
        self.root = tk.Tk()
        self.root.title("库存管理系统")
        self.root.minsize(1000, 680)

        top = ttk.Frame(self.root, padding=(16, 12, 16, 8))
        top.pack(fill="x")
        ttk.Label(
            top,
            text="库存管理系统",
            font=("Microsoft YaHei", 17, "bold"),
        ).pack(side="left")

        display_name = user.get("display_name") or user.get("username") or "用户"
        ttk.Label(
            top,
            text=f"当前用户：{display_name}",
            foreground="#555555",
        ).pack(side="right")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        frame_classes = [
            ("物料管理", MaterialFrame),
            ("入库管理", InboundFrame),
            ("出库管理", OutboundFrame),
            ("库存盘点", StocktakeFrame),
            ("库存查询/月报", ReportFrame),
        ]
        for title, frame_class in frame_classes:
            self.notebook.add(frame_class(self.notebook, self.user), text=title)

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self._center(1180, 760)

    def _center(self, width: int, height: int) -> None:
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _on_tab_changed(self, _event: tk.Event) -> None:
        selected = self.notebook.select()
        if not selected:
            return
        page = self.notebook.nametowidget(selected)
        if hasattr(page, "refresh"):
            page.refresh()

    def run(self) -> None:
        self.root.mainloop()
