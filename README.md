# Mimi AI — 会成长的 AI 情绪宠物

一个可实际运行的 Streamlit MVP：支持领养、AI 聊天、七种情绪、长期记忆、喂食/摸摸/玩耍/陪伴、五级成长和 JSON 持久化。

## 1. 运行环境

- Windows / macOS / Linux
- Python 3.10 或 3.11
- DeepSeek API Key（可选；不配置时以本地演示模式运行）

## 2. 安装

PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS / Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

如需真实 AI，把 `.env` 中的 `DEEPSEEK_API_KEY` 填为自己的 Key。`.env` 已被 Git 忽略，切勿提交或在前端展示。

## 3. 启动

```powershell
streamlit run app.py
```

浏览器打开终端显示的地址，默认是 <http://localhost:8501>。首次进入先输入名字、选择性格并领养。

## 4. 测试

项目测试使用 pytest；开发环境先安装测试依赖，再执行：

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

测试覆盖等级边界、数值上限、低精力玩耍、情绪识别、长期记忆提取/去重/召回、JSON 保存/恢复、DeepSeek 结构化成功与异常降级，以及完整的领养—互动—聊天—查看记忆 UI 流程。

## 5. 现场演示流程（约 3 分钟）

1. 打开首页，输入名字并选择“活泼型”，点击“领养我的 AI 宠物”。
2. 指出左侧等级和三项属性；连续点击“摸摸”“喂食”“玩耍”，展示属性、经验和表情真实变化。
3. 发送：“今天实验终于成功了，Dice 达到了 0.55！”展示兴奋/开心表情与 DeepSeek 个性化回复。
4. 发送：“我最近正在准备一个 AI 比赛。”让系统形成长期记忆。
5. 再发送：“比赛让我有点累。”展示基于相关记忆的连续对话。
6. 打开“记忆”页，查看并删除刚才的结构化记忆；说明普通闲聊不会全部永久保存。
7. 打开“成长”页，展示当前经验、五级形态和下一等级解锁项。
8. 可临时断网再聊天，展示明确的 API 失败提示和本地降级，证明游戏不会因模型故障中断。

## 6. 数据与重置

- 运行数据：`data/mimi_state.json`（首次保存时自动创建，已被 Git 忽略）。
- 短期上下文：最近 20 条消息；传给 DeepSeek 的是最近 8 条。
- 长期记忆：最多 50 条，仅保存显式事实。
- “记忆”页可以逐条删除，也可以确认后清空全部记忆与近期对话。

## 7. 已完成与预留

已完成并实际测试：领养首页、响应式三栏主界面、七情绪表情切换、真实 DeepSeek 结构化调用、透明本地降级、多轮短期上下文、长期记忆提取/召回/删除/重置、四种互动、确定性属性与五级成长、JSON 保存恢复。

已搭好规则但美术仍为 MVP：等级会解锁五种形态名称，当前共用同一角色造型的七种情绪 SVG；后续可补五套独立进化立绘。

仅预留：账号登录与多用户数据隔离、SQLite/云数据库、成长成就详情、音效、更复杂动画、社交与多人互动。这些不影响情绪、记忆、成长三个核心系统。

更详细的取舍与依赖顺序见 [ARCHITECTURE.md](ARCHITECTURE.md)。

## 8. 发布到 GitHub 与 Streamlit Community Cloud

GitHub Pages 只能托管静态页面，不能运行本项目的 Python 后端。推荐将源码放在公开 GitHub 仓库，再由 Streamlit Community Cloud 从该仓库部署：

1. 将本项目推送到 GitHub，确保默认分支为 `main`。
2. 打开 <https://share.streamlit.io/>，使用 GitHub 登录并选择该仓库。
3. Main file path 填写 `app.py`，点击 Deploy。
4. 在应用的 Settings → Secrets 中配置（不要提交 `secrets.toml`）：

```toml
DEEPSEEK_API_KEY = "替换为新 Key"
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"
MIMI_STORAGE_MODE = "session"
```

`MIMI_STORAGE_MODE = "session"` 会为每个在线访客隔离宠物数据，防止公开网站上的不同用户互相覆盖状态。其代价是浏览器会话结束后数据不再保留；正式多用户持久化应升级为带用户身份的数据库。

