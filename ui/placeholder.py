"""待实现页面的统一占位框架。后续由对应负责人替换具体内容。"""

from __future__ import annotations

from tkinter import ttk


class PlaceholderFrame(ttk.Frame):
    title = "模块"
    owner = ""
    description = ""
    todo = ""

    def __init__(self, master, user: dict | None = None) -> None:
        super().__init__(master, padding=18)
        self.user = user or {}

        ttk.Label(
            self,
            text=f"{self.title}（{self.owner} 负责）",
            font=("Microsoft YaHei", 15, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            self,
            text=self.description,
            foreground="#555555",
            wraplength=820,
        ).pack(anchor="w", pady=(6, 14))

        box = ttk.LabelFrame(self, text="待实现", padding=14)
        box.pack(fill="both", expand=True)
        ttk.Label(
            box,
            text=self.todo,
            foreground="#444444",
            wraplength=780,
            justify="left",
        ).pack(anchor="nw")

    def refresh(self) -> None:
        """切换选项卡时由主窗口调用；占位页无需刷新数据。"""
        return None
