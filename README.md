# 每日专属早报 · Morning Briefing Web

一个零构建依赖、移动端友好的静态早报网页端，部署在 GitHub Pages，并通过 **GitHub Actions + Gemini API** 实现**云端每天早上 08:00 自动更新**（即使电脑关机也会自动抓取、精选并发布）。

在线地址：https://beimoyayaya.github.io/morning-briefing/

## 功能亮点
- **三领域分类筛选**：AI 与前沿科技、硬科技/电子与学术前沿、商业与财经
- **云端全自动每日更新**：每天早上 08:00（UTC+8）由 GitHub Actions 自动拉取 15 个中英文高价值 RSS 源，经 Gemini API 去噪精选 6 条并自动重新部署网站
- **往期日期切换**：保留最近 60 期归档，右上角支持收藏、已读进度与深浅色主题切换
- **PWA 支持**：在手机浏览器中选择「添加到主屏幕」，即可像原生 App 一样阅读

## 启用云端每天自动更新（一次性配置，约 2 分钟）

### 第 1 步：获取免费的 Gemini API Key
1. 打开 [Google AI Studio](https://aistudio.google.com/apikey) 并登录 Google 账号。
2. 点击 **Create API key**，复制生成的密钥。

### 第 2 步：把 Key 填入 GitHub Secrets
1. 打开仓库设置：https://github.com/beimoyayaya/morning-briefing/settings/secrets/actions
2. 点击 **New repository secret**：
   - **Name**：`GEMINI_API_KEY`
   - **Secret**：粘贴刚才复制的 API Key
3. 点击 **Add secret** 保存。

*(可选：如果你以后想改用 DeepSeek 或其他 OpenAI 兼容接口，只需改配 `OPENAI_API_KEY`，并在 Variables 中设置 `OPENAI_BASE_URL` 和 `OPENAI_MODEL` 即可。)*

### 第 3 步：切换 GitHub Pages 来源为 GitHub Actions
1. 打开：https://github.com/beimoyayaya/morning-briefing/settings/pages
2. 在 **Build and deployment → Source** 下拉菜单中，将 `Deploy from a branch` 改为 **`GitHub Actions`**。

### 第 4 步：立即手动测试一次
1. 打开仓库的 **Actions** 标签页：https://github.com/beimoyayaya/morning-briefing/actions
2. 点击左侧 **Daily Morning Briefing Update & Deploy** → 右侧点击 **Run workflow**。
3. 等待约 30 秒运行变绿，刷新 https://beimoyayaya.github.io/morning-briefing/ 即可看到自动生成的最新一期早报！此后每天早上 08:00 左右都会全自动更新。
