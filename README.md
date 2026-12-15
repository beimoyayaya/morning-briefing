# 每日专属早报 · Morning Briefing Web

一个零构建依赖、移动端友好的静态早报网页端，同时部署在 **Cloudflare Workers** 与 **GitHub Pages**，并通过 **Cloudflare Cron Trigger → GitHub Actions → Gemini API** 实现**每天早上 07:50 准点全自动更新**（彻底绕开 GitHub 内置 cron 延迟或丢单问题，关电脑也能准时更新）。

- Cloudflare 访问地址：https://morning-briefing.beimoya8772.workers.dev
- GitHub Pages 备用地址：https://beimoyayaya.github.io/morning-briefing/

## 架构说明
1. **准点调度（Cloudflare Workers Cron Trigger）**：每天北京时间 **07:50**（`50 23 * * *`）主触发、**08:20**（`20 0 * * *`）兜底补跑，调用 GitHub `workflow_dispatch` API 并携带 `skip_if_exists=true`。
2. **新闻抓取与精选（GitHub Actions + Gemini API）**：秒级启动，并行拉取中英文三领域 RSS 源，经 Gemini 去噪精选 6 条并写入 `data/briefings.json`；若当天早报已存在则 0.1 秒跳过，不浪费额度。
3. **双端自动发布**：提交到 `main` 分支后，GitHub Pages 与 Cloudflare Workers 自动同步重新部署。

## 一次性密钥配置

### 1. GitHub 仓库 Secret（生成早报用）
在 https://github.com/beimoyayaya/morning-briefing/settings/secrets/actions → **Repository secrets** 中配置：
- `GEMINI_API_KEY`：来自 [Google AI Studio](https://aistudio.google.com/apikey) 的免费 API Key。

### 2. Cloudflare Worker Secret（每天准点触发用）
1. 在 GitHub 生成 Fine-grained Token：https://github.com/settings/personal-access-tokens/new
   - **Repository access**：选 `Only select repositories` → 选中 `morning-briefing`
   - **Permissions → Repository permissions → Actions**：设为 **Read and write**
   - 点击 **Generate token** 并复制。
2. 在 Cloudflare Dashboard → **Workers & Pages → `morning-briefing` → Settings → Variables and Secrets → Add**：
   - **Type**：选择 **Secret**
   - **Variable name**：`GITHUB_DISPATCH_TOKEN`
   - **Value**：粘贴刚才复制的 GitHub Token，保存部署即可。
