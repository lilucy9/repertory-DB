# GitHub 协作指南

本仓库：<https://github.com/lilucy9/repertory-DB>

目标：两个人用同一个仓库，A 负责数据库和物料/入库/查询，B 负责登录、主窗口和出库/盘点。**不要互相覆盖代码，不要把密码提交到仓库。**

## 一、A：把朋友加入仓库

1. 打开仓库页面，点 **Settings**。
2. 在左侧找到 **Collaborators**（有些界面叫 **Collaborators and teams** / **Access**）。
3. 点 **Add people**。
4. 输入朋友的 **GitHub 用户名**（不是昵称，也不是邮箱显示名），选中后发送邀请。
5. 权限选 **Write** 即可，不需要 Admin。
6. 朋友会收到 GitHub 通知或邮件，需要点 **Accept invitation**。

注意：

- 朋友必须先有 GitHub 账号；
- 不是点 **Fork**，而是被加为 **Collaborator**，否则他不能直接向这个仓库推送代码；
- 邀请一般 7 天内有效；
- 如果他打开仓库看到 404，先确认邀请是否已接受、登录的是不是被邀请的账号；
- 仓库目前是 Public，不要上传密码、`.env`、身份证等私人信息。

## 二、B：第一次把仓库下载到电脑

### 方式一：GitHub Desktop（推荐，不用记命令）

1. 打开 GitHub Desktop，登录自己的 GitHub 账号。
2. 点 **File → Clone repository**。
3. 选择 `lilucy9/repertory-DB`，选择本地保存位置，点 **Clone**。
4. 用 VS Code 或其他编辑器打开这个文件夹。
5. 第一次提交前，在 GitHub Desktop 的 **File → Options → Git** 里确认用户名和邮箱已设置。

### 方式二：命令行

```powershell
git clone https://github.com/lilucy9/repertory-DB.git
cd repertory-DB
git config user.name "你的名字"
git config user.email "你的邮箱"
```

## 三、开始开发前：建自己的分支

不要直接在 `main` 上写代码。每个人从 `main` 建一个分支：

- A：`a-db`
- B：`b-ui`

GitHub Desktop：

1. 确认当前分支是 `main`；
2. 点 **Current branch → New branch**；
3. 输入 `b-ui`，点 **Create branch**。

命令行：

```powershell
git switch main
git pull
git switch -c b-ui
```

## 四、改完代码后：提交并推送

### GitHub Desktop

1. 左栏会显示改动文件；
2. 在 **Summary** 里写一句话说明；
3. 点 **Commit to b-ui**；
4. 点 **Push origin**。

### 命令行

```powershell
git add .
git commit -m "feat: 完成出库管理界面"
git push -u origin b-ui
```

提交信息建议：

| 类型 | 例子 |
|---|---|
| 新功能 | `feat: 完成物料管理界面` |
| 修复 | `fix: 修复入库超过最大库存未拦截` |
| 文档 | `docs: 更新运行说明` |
| 测试 | `test: 增加出库边界用例` |

## 五、把改动合并到 main

采用 **Pull Request（PR）**，不要直接往 `main` 推。

1. 推送分支后，打开仓库页面；
2. 页面通常会提示 **Compare & pull request**，点它；
3. 标题写清楚做了什么，例如 `完成出库与盘点页面`；
4. 点 **Create pull request**；
5. 另一个人看 **Files changed**，确认没有把 `.env`、密码、无关文件带进来；
6. 点 **Merge pull request**，再点 **Confirm merge**；
7. 合并后，回到本地切到 `main` 并拉取最新代码。

命令行更新 main：

```powershell
git switch main
git pull
```

GitHub Desktop：切到 `main`，点 **Fetch origin**，再点 **Pull origin**。

## 六、每天的建议节奏

- **开始干活前**：先切到 `main` 并拉取，再从最新的 `main` 切出自己的分支；
- **做了小功能就提交**，不要攒一天；
- **D1 18:00**：第一次互相合并；
- **D2 12:00**：第二次合并并冻结功能；
- 之后只测试、修 Bug、写报告，不再加功能。

## 七、这四件事不要做

1. 不要把 `.env`、MySQL 密码、`.venv/` 提交到 GitHub。
2. 不要在 `main` 分支上直接开发。
3. 不要擅自修改对方负责的文件或公共文件，尤其是 `main.py`、`ui/main_window.py`、`services/inventory.py`。
4. 不要使用 `git push --force`。遇到冲突先停下来问另一个人，不要硬覆盖。

## 八、最容易踩的坑

- **登录后看不到仓库**：先接受 Collaborator 邀请，再刷新页面。
- **push 被拒绝（rejected）**：先把最新 `main` 合并到当前分支，再 push。命令行做法是：`git switch main` → `git pull` → `git switch b-ui` → `git merge main` → `git push`。
- **合并冲突**：不要随便点“覆盖”。先打开冲突文件，确认保留哪部分，再提交。
- **`.env` 没配**：程序会报数据库连接失败，先检查 MySQL 服务是否启动、`.env` 的账号密码是否填写正确。
- **数据库重复初始化**：`schema.sql` 使用 `IF NOT EXISTS`，`seed.sql` 使用 `INSERT IGNORE`，重复执行不会覆盖已有数据；要彻底重来，先备份或手动删除 `inventory_db` 再执行。

## 九、推荐配合方式

- 日常沟通：微信群；
- 代码：GitHub Desktop + VS Code；
- 问题和需求：直接看 [任务分工.md](任务分工.md) 和 Word 清单；
- 卡住时：用 VS Code Live Share 或腾讯会议共享屏幕，一起看，不要只发截图猜问题。
