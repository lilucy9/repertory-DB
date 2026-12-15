# 库存管理系统

数据库系统原理及应用课程设计（2 人小组，2 天冲刺）。

技术栈：**Python 3.10+ / Tkinter(ttk) / MySQL 8 / PyMySQL / python-dotenv**。

当前仓库提供可直接继续开发的项目骨架：

- 5 张核心表、视图、索引和初始化数据；
- MySQL 连接和 `.env` 配置方式；
- 密码哈希、登录认证、登录窗口；
- 主窗口 + 5 个选项卡框架；
- 库存入库、出库、盘点的事务服务；
- 物料查询、出入库流水查询、月度报表查询函数；
- 分工文档和 GitHub 协作说明。

> 目前 5 个业务选项卡是占位页面，具体界面由 A、B 按分工实现。数据库结构与库存业务服务已经可以先跑起来。

## 技术约定

| 项目 | 约定 |
|---|---|
| 界面 | Python 标准库 `tkinter` / `ttk`，不引入 Web 或额外 GUI 框架 |
| 数据库 | MySQL 8，字符集 `utf8mb4` |
| 数据库访问 | PyMySQL 直接写 SQL，不使用 ORM |
| 配置 | `.env` 保存本机数据库密码，不提交到 Git |
| 密码 | PBKDF2-HMAC-SHA256 哈希，不存明文 |
| 协作 | GitHub + 分支 + Pull Request |
| 不做的内容 | 多仓库、角色权限矩阵、审批流、图表大屏、移动端 |

## 目录结构

```text
repertory-DB/
├── main.py                     # 程序入口：登录 → 主窗口
├── config.py                   # 读取 .env 中的数据库配置
├── database.py                 # MySQL 连接与基础查询函数
├── security.py                 # PBKDF2 密码哈希与校验
├── requirements.txt
├── .env.example
├── services/
│   ├── auth.py                 # 登录认证
│   └── inventory.py            # 库存业务服务（核心）
├── ui/
│   ├── login.py                # 登录窗口
│   ├── main_window.py          # 主窗口与 5 个选项卡
│   ├── placeholder.py          # 占位页基类
│   ├── material.py             # 物料管理（A）
│   ├── inbound.py              # 入库管理（A）
│   ├── outbound.py             # 出库管理（B）
│   ├── stocktake.py            # 库存盘点（B）
│   └── report.py               # 库存查询/月报（A）
├── sql/
│   ├── schema.sql              # 建库、建表、索引、视图
│   └── seed.sql                # 默认管理员和 8 条示例物料
├── docs/
│   ├── 任务分工.md
│   ├── GitHub协作指南.md
│   ├── 数据库设计.md
│   └── 分工与提交清单_Tkinter版.docx
└── .github/
    └── PULL_REQUEST_TEMPLATE.md
```

## 快速开始

### 1. 克隆仓库

```powershell
git clone https://github.com/lilucy9/repertory-DB.git
cd repertory-DB
```

不会命令行也可以使用 GitHub Desktop。

### 2. 创建虚拟环境并安装依赖

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

如果 PowerShell 不允许激活脚本，可以先执行：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

### 3. 初始化 MySQL

先确认 MySQL 服务正在运行，并在 MySQL 客户端执行（路径换成自己电脑上的仓库路径）：

```sql
SOURCE C:/Users/你的用户名/Desktop/repertory-DB/sql/schema.sql;
SOURCE C:/Users/你的用户名/Desktop/repertory-DB/sql/seed.sql;
```

也可以用 DBeaver 打开 `sql/schema.sql` 和 `sql/seed.sql` 依次执行。

默认管理员账号仅用于本地演示：

```text
用户名：admin
密码：admin123
```

### 4. 配置数据库连接

在项目根目录复制一份 `.env`，填写自己电脑的 MySQL 账号密码：

```powershell
Copy-Item .env.example .env
```

`.env` 内容示例：

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=你的MySQL密码
DB_NAME=inventory_db
```

**不要把 `.env` 提交到 GitHub。**

### 5. 运行

```powershell
python main.py
```

看到登录窗口后，用 `admin / admin123` 登录，进入主窗口的 5 个选项卡。

## 数据库与业务规则

- 数据库：`inventory_db`；
- 表：`users`、`material`、`inbound_record`、`outbound_record`、`stocktake_record`；
- 库存余额保存在 `material.current_qty`；
- 入库后库存不能超过 `max_qty`；
- 出库后库存不能小于 0；
- `current_qty <= min_qty` 提示“需订货”；
- `current_qty >= max_qty` 提示“库存过高”，且不允许继续入库；
- 所有库存变化都写入对应流水，不能只改余额；
- 盘点会生成 `diff_qty`，并调整 `current_qty`。

**库存数量只能通过 `services/inventory.py` 中的 `stock_in`、`stock_out`、`stocktake` 修改。** 其他模块不要直接执行 `UPDATE material.current_qty`。

## 当前代码状态

| 文件 | 负责人 | 状态 |
|---|---|---|
| `sql/`、`services/inventory.py` | A | 已提供可用底层 |
| `ui/material.py`、`ui/inbound.py`、`ui/report.py` | A | 待实现界面 |
| `main.py`、`ui/login.py`、`ui/main_window.py`、`ui/outbound.py`、`ui/stocktake.py` | B | 登录和主窗口已提供，业务界面待实现 |
| 测试用例与测试记录 | B | 待完成 |

分工和时限以 [docs/任务分工.md](docs/任务分工.md) 及 Word 清单为准。

## Git 协作

- `main`：可作为演示的稳定版本；
- 每人从 `main` 创建自己的分支，例如 `a-db`、`b-ui`；
- 不要直接修改 `main`，通过 Pull Request 合并；
- 每人只改自己负责的文件，公共入口或公共文件由对应负责人修改；
- 提交前先自测；不要把 `.venv/`、`.env`、`__pycache__/` 提交；
- 详细步骤见 [docs/GitHub协作指南.md](docs/GitHub协作指南.md)。

## 已知限制

为在两天内完成可演示系统，以下内容不做，报告中的“系统局限”需如实说明：

- 单仓库；
- 仅 1 个管理员账号，不做完整角色权限矩阵；
- 备份使用 `mysqldump` 脚本，不做界面按钮；
- 打印通过导出 CSV/HTML 后用系统打印；
- 不做采购/销售审批流和复杂统计图表。
