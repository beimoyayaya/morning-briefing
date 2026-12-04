# 工作日专属早报 · Morning Briefing Web

一个零构建依赖、移动端友好的静态早报网页端，支持直接部署到 **GitHub Pages**、**Vercel** 或 **Cloudflare Pages**，手机与电脑随时访问，并支持添加到手机主屏幕（PWA）。

## 功能亮点
- **三领域分类筛选**：AI 与前沿科技、硬科技/电子与学术前沿、商业与财经
- **往期日期切换**：在 `data/briefings.json` 中追加新一期即可自动出现在日期下拉菜单
- **本地阅读体验**：实时关键词搜索、收藏夹、已读进度记录、深浅色主题切换（`localStorage` 持久化）
- **零构建开箱即用**：纯 HTML / CSS / JS，无打包步骤，任意静态托管平台秒级上线

## 快速部署到公网

### 方式 1：GitHub Pages（免费、最简单）
1. 在 GitHub 新建一个仓库（例如 `morning-briefing`）。
2. 将本目录（`morning-briefing-web/`）下的所有文件推送到仓库根目录：
   ```bash
   cd morning-briefing-web
   git init
   git add .
   git commit -m "Initial morning briefing site"
   git branch -M main
   git remote add origin https://github.com/<你的用户名>/morning-briefing.git
   git push -u origin main
   ```
3. 打开仓库的 **Settings → Pages**，在 **Build and deployment** 中选择 `Deploy from a branch`，分支选 `main`、目录选 `/ (root)`，保存后 1 分钟即可通过 `https://<你的用户名>.github.io/morning-briefing/` 访问。

### 方式 2：Vercel / Cloudflare Pages
- 将本目录推送到 GitHub 仓库后，在 **Vercel** 或 **Cloudflare Pages** 中导入该仓库：
  - **Framework Preset**：选择 `Other` / `None`
  - **Build Command**：留空
  - **Output Directory**：`.`（根目录）
- 点击 Deploy 即可获得公网 HTTPS 链接，之后每次更新 `data/briefings.json` 并 `git push` 都会自动重新发布。

## 如何更新每日早报内容
只需在 `data/briefings.json` 的 `"issues"` 数组**最前面**插入新一期对象即可：
```json
{
  "date": "2026-12-07",
  "weekday": "星期一",
  "readMinutes": 3,
  "headline": "今日一句话总览",
  "items": [
    {
      "id": "2026-12-07-01",
      "category": "ai",
      "title": "新闻标题",
      "summary": "2–3 句核心摘要",
      "whyItMatters": "为什么值得看",
      "source": "来源媒体",
      "url": "https://example.com"
    }
  ]
}
```
> 可选进阶：如果你希望 Antigravity 的 `工作日专属早报` 定时任务每天早上自动把新闻写入 `data/briefings.json` 并推送到 GitHub，告诉我你的仓库地址或本地路径，我可以帮你一键联动。
