"""库存管理系统入口。运行：python main.py"""

from __future__ import annotations

from ui.login import LoginWindow
from ui.main_window import MainWindow


def main() -> None:
    login = LoginWindow()
    user = login.run()
    if user:
        MainWindow(user).run()


if __name__ == "__main__":
    main()
