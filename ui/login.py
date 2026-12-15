"""登录窗口（B 负责）。"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from services.auth import authenticate


class LoginWindow:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("库存管理系统 - 登录")
        self.root.resizable(False, False)
        self.user: dict | None = None

        container = ttk.Frame(self.root, padding=28)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text="库存管理系统",
            font=("Microsoft YaHei", 18, "bold"),
        ).grid(row=0, column=0, columnspan=2, pady=(0, 4))

        ttk.Label(
            container,
            text="数据库系统原理及应用课程设计",
            foreground="#666666",
        ).grid(row=1, column=0, columnspan=2, pady=(0, 18))

        ttk.Label(container, text="用户名").grid(row=2, column=0, sticky="w", pady=6)
        self.username_var = tk.StringVar()
        self.username_entry = ttk.Entry(container, textvariable=self.username_var, width=26)
        self.username_entry.grid(row=2, column=1, pady=6)

        ttk.Label(container, text="密码").grid(row=3, column=0, sticky="w", pady=6)
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(
            container, textvariable=self.password_var, show="*", width=26
        )
        self.password_entry.grid(row=3, column=1, pady=6)

        self.login_button = ttk.Button(
            container, text="登录", command=self._on_login
        )
        self.login_button.grid(row=4, column=0, columnspan=2, pady=(16, 0), sticky="ew")

        self.root.bind("<Return>", lambda _event: self._on_login())
        self._center(430, 280)
        self.username_entry.focus_set()

    def _center(self, width: int, height: int) -> None:
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _on_login(self) -> None:
        username = self.username_var.get().strip()
        password = self.password_var.get()
        if not username or not password:
            messagebox.showwarning("提示", "请输入用户名和密码")
            return

        try:
            user = authenticate(username, password)
        except Exception as exc:
            messagebox.showerror(
                "数据库连接失败",
                f"无法连接数据库，请检查 MySQL 是否运行、.env 配置是否正确。\n\n{exc}",
            )
            return

        if not user:
            messagebox.showerror("登录失败", "用户名或密码错误")
            self.password_var.set("")
            self.password_entry.focus_set()
            return

        self.user = user
        self.root.destroy()

    def run(self) -> dict | None:
        self.root.mainloop()
        return self.user
