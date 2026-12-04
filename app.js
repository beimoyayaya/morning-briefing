(() => {
  const STORAGE_KEYS = {
    theme: "mb_theme_v1",
    bookmarks: "mb_bookmarks_v1",
    read: "mb_read_v1",
  };

  // Graceful fallback when opened directly via file:// without a local HTTP server
  const FALLBACK_DATA = {
    siteTitle: "工作日专属早报",
    subtitle: "AI 与前沿科技 · 硬科技与学术 · 商业与财经",
    schedule: "周一至周五 08:00 (UTC+8) 自动精选",
    categories: [
      { id: "ai", label: "AI 与前沿科技", shortLabel: "AI 科技", color: "#6366f1" },
      { id: "hardware", label: "硬科技、电子与学术前沿", shortLabel: "硬科技 / 学术", color: "#0ea5e9" },
      { id: "finance", label: "商业与财经", shortLabel: "商业财经", color: "#d97706" },
    ],
    issues: [
      {
        date: "2026-12-04",
        weekday: "星期五",
        readMinutes: 3,
        headline: "MiniMax 发布 2.74 万亿参数 M4；OpenAI 营收引发科技股回调；无 DSP 光互联加速",
        items: [
          {
            id: "2026-12-04-01",
            category: "ai",
            title: "MiniMax 发布 2.74 万亿参数旗舰模型 MiniMax M4",
            summary:
              "12 月 3 日晚，MiniMax 正式推出新一代旗舰大模型 MiniMax M4。该模型采用稀疏架构，总参数量达 2.74 万亿、单 Token 激活 660 亿，支持百万级 Token 上下文窗口，并在多项海内外基准测评中表现突出。",
            whyItMatters:
              "国产超大参数 MoE 模型在长上下文与推理性价比上继续向全球第一梯队靠拢，后续可关注其 API 定价及在复杂 Agent 任务中的实测表现。",
            source: "财新网",
            url: "https://www.caixin.com/",
          },
          {
            id: "2026-12-04-02",
            category: "ai",
            title: "《Nature Machine Intelligence》揭示多模型闭环对话的「语义坍缩」风险",
            summary:
              "12 月初发表在 Nature Machine Intelligence 的一项研究表明，当多个大语言模型在封闭循环中持续互相交流（如自主辩论、多轮自博弈）时，虽然输出词汇量不断扩大，但核心语义却会迅速收缩并趋同，出现「语义坍缩（Semantic Collapse）」。",
            whyItMatters:
              "对正在搭建多 Agent 协作系统的开发者是重要警示——缺乏外部事实锚点或人工校验的纯闭环 Agent 迭代，未必能“越聊越聪明”。",
            source: "Nature Machine Intelligence / ExplainX",
            url: "https://www.nature.com/natmachintell/",
          },
          {
            id: "2026-12-04-03",
            category: "hardware",
            title: "日本芯片代工厂 Rapidus 推迟超高性能 2nm AI 芯片量产计划",
            summary:
              "据最新供应链消息，日本先进晶圆代工企业 Rapidus 将调整其尖端工艺量产节奏：计划先于 2027 年下半年量产基础款 2nm 芯片，而面向超高性能 AI 芯片的高端版本量产时间将延后至 2028 财年或更晚。",
            whyItMatters:
              "再次印证了 2nm 级先进制程在良率爬坡与复杂封装上的高壁垒，短期内高端 AI 芯片代工格局仍难以被新进入者撼动。",
            source: "行业供应链报道",
            url: "https://www.semiconductor-today.com/",
          },
          {
            id: "2026-12-04-04",
            category: "hardware",
            title: "IEEE ISICAS 2026 聚焦软硬协同信号处理，数据中心光互联加速探索无 DSP 的 LPO 架构",
            summary:
              "2026 IEEE 集成电路与系统国际研讨会（ISICAS，12 月 4–6 日）聚焦软硬协同信号处理方案；与此同时，IEEE 通信学会技术趋势分析指出，为应对 AI 集群高能耗压力，线性驱动可插拔光模块（LPO）通过移除模块内的高功耗 DSP 芯片并依托交换机 ASIC 侧线性模拟信号处理，可将模块功耗降低 50% 以上。",
            whyItMatters:
              "从信号处理视角看，这是典型“系统级链路预算重构”替代单点数字补偿的工程范例，对高速互连与低功耗硬件设计颇具启发。",
            source: "IEEE CAS / IEEE ComSoc",
            url: "https://www.comsoc.org/",
          },
          {
            id: "2026-12-04-05",
            category: "finance",
            title: "OpenAI 年化营收不及内部目标，引发全球科技与芯片股回调",
            summary:
              "据《华尔街日报》等多家媒体披露，截至 11 月底，OpenAI 的年化营收停滞在约 500 亿美元，较其内部目标低近 20%。消息引发市场对 AI 巨头资本开支可持续性的担忧，12 月 4 日美股及日、韩、台等亚洲主要科技与芯片板块普遍承压回调。",
            whyItMatters:
              "资本市场对 AI 的审视正从“算力军备竞赛”彻底转向“商业化变现效率”，这可能直接影响明年科技巨头的 CapEx 节奏。",
            source: "Investing.com / The Guardian",
            url: "https://www.investing.com/",
          },
          {
            id: "2026-12-04-06",
            category: "finance",
            title: "戴尔、联想、超微等头部 AI 服务器厂商要求合同提价 25%–45%",
            summary:
              "受高带宽存储芯片与 GPU 供应趋紧叠加旺盛算力需求影响，戴尔、联想、超微电脑（Supermicro）等主要 AI 服务器制造商近期向客户提出在原合同基础上上调价格 25% 至 45%。",
            whyItMatters:
              "上游核心元器件的紧缺正在向整机和下游企业级买家强势传导，短期内将推高企业自建算力集群的 TCO（总拥有成本）。",
            source: "中国新闻网",
            url: "https://www.chinanews.com.cn/",
          },
        ],
      },
    ],
  };

  const state = {
    data: null,
    selectedIssueIndex: 0,
    activeCategory: "all",
    searchQuery: "",
    onlyBookmarks: false,
    bookmarks: new Set(loadJson(STORAGE_KEYS.bookmarks, [])),
    readIds: new Set(loadJson(STORAGE_KEYS.read, [])),
  };

  const els = {
    siteTitle: document.getElementById("site-title"),
    siteSubtitle: document.getElementById("site-subtitle"),
    scheduleText: document.getElementById("schedule-text"),
    issueSelect: document.getElementById("issue-select"),
    issueWeekday: document.getElementById("issue-weekday"),
    issueReadTime: document.getElementById("issue-read-time"),
    issueHeadline: document.getElementById("issue-headline"),
    readProgress: document.getElementById("read-progress"),
    categoryTabs: document.getElementById("category-tabs"),
    searchInput: document.getElementById("search-input"),
    newsFeed: document.getElementById("news-feed"),
    emptyState: document.getElementById("empty-state"),
    resetFiltersBtn: document.getElementById("reset-filters-btn"),
    bookmarkFilterBtn: document.getElementById("bookmark-filter-btn"),
    bookmarkCount: document.getElementById("bookmark-count"),
    themeToggleBtn: document.getElementById("theme-toggle-btn"),
    themeIconSun: document.getElementById("theme-icon-sun"),
    themeIconMoon: document.getElementById("theme-icon-moon"),
    markAllReadBtn: document.getElementById("mark-all-read-btn"),
  };

  function loadJson(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  }

  function saveSet(key, set) {
    try {
      localStorage.setItem(key, JSON.stringify([...set]));
    } catch {
      // ignore quota / privacy mode errors
    }
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function initTheme() {
    const saved = localStorage.getItem(STORAGE_KEYS.theme);
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    const theme = saved || (prefersDark ? "dark" : "light");
    applyTheme(theme);
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    const isDark = theme === "dark";
    els.themeIconSun.classList.toggle("hidden", !isDark);
    els.themeIconMoon.classList.toggle("hidden", isDark);
    try {
      localStorage.setItem(STORAGE_KEYS.theme, theme);
    } catch {
      // ignore
    }
  }

  async function loadBriefings() {
    try {
      const res = await fetch("./data/briefings.json", { cache: "no-cache" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch {
      return FALLBACK_DATA;
    }
  }

  function getCategoryMap() {
    const map = {};
    for (const cat of state.data.categories) {
      map[cat.id] = cat;
    }
    return map;
  }

  function getCurrentIssue() {
    return state.data.issues[state.selectedIssueIndex] || state.data.issues[0];
  }

  function renderHeader() {
    els.siteTitle.textContent = state.data.siteTitle;
    els.siteSubtitle.textContent = state.data.subtitle;
    els.scheduleText.textContent = `${state.data.schedule} · 仅限过去 24 小时高价值动态`;

    els.issueSelect.innerHTML = state.data.issues
      .map((issue, idx) => `<option value="${idx}">${escapeHtml(issue.date)}</option>`)
      .join("");
    els.issueSelect.value = String(state.selectedIssueIndex);

    updateIssueBanner();
  }

  function updateIssueBanner() {
    const issue = getCurrentIssue();
    els.issueWeekday.textContent = issue.weekday || "";
    els.issueReadTime.textContent = `约 ${issue.readMinutes || 3} 分钟读完`;
    els.issueHeadline.textContent = issue.headline || "";

    const total = issue.items.length;
    const readCount = issue.items.filter((item) => state.readIds.has(item.id)).length;
    els.readProgress.textContent = `已读 ${readCount} / ${total}`;
    els.bookmarkCount.textContent = String(state.bookmarks.size);
  }

  function renderCategoryTabs() {
    const issue = getCurrentIssue();
    const counts = { all: issue.items.length };
    for (const item of issue.items) {
      counts[item.category] = (counts[item.category] || 0) + 1;
    }

    const tabs = [
      { id: "all", label: `全部 (${counts.all || 0})`, color: null },
      ...state.data.categories.map((cat) => ({
        id: cat.id,
        label: `${cat.shortLabel} (${counts[cat.id] || 0})`,
        color: cat.color,
      })),
    ];

    els.categoryTabs.innerHTML = tabs
      .map((tab) => {
        const activeClass = state.activeCategory === tab.id ? " active" : "";
        const dot = tab.color
          ? `<span class="tab-dot" style="background:${escapeHtml(tab.color)}"></span>`
          : "";
        return `<button class="tab-btn${activeClass}" type="button" role="tab" aria-selected="${
          state.activeCategory === tab.id
        }" data-category="${escapeHtml(tab.id)}">${dot}${escapeHtml(tab.label)}</button>`;
      })
      .join("");
  }

  function getFilteredItems() {
    const issue = getCurrentIssue();
    const q = state.searchQuery.trim().toLowerCase();

    return issue.items.filter((item) => {
      if (state.activeCategory !== "all" && item.category !== state.activeCategory) {
        return false;
      }
      if (state.onlyBookmarks && !state.bookmarks.has(item.id)) {
        return false;
      }
      if (q) {
        const haystack = `${item.title} ${item.summary} ${item.whyItMatters} ${item.source}`.toLowerCase();
        if (!haystack.includes(q)) return false;
      }
      return true;
    });
  }

  function renderFeed() {
    const items = getFilteredItems();
    const catMap = getCategoryMap();

    els.emptyState.classList.toggle("hidden", items.length > 0);

    els.newsFeed.innerHTML = items
      .map((item) => {
        const cat = catMap[item.category] || { shortLabel: item.category, color: "#6366f1" };
        const isBookmarked = state.bookmarks.has(item.id);
        const isRead = state.readIds.has(item.id);

        return `
          <article class="news-card${isRead ? " is-read" : ""}" data-id="${escapeHtml(item.id)}">
            <div class="card-header">
              <div class="card-tags">
                <span class="category-badge">
                  <span class="tab-dot" style="background:${escapeHtml(cat.color)}"></span>
                  ${escapeHtml(cat.shortLabel)}
                </span>
                <span class="source-tag">${escapeHtml(item.source)}</span>
              </div>
              <div class="card-actions">
                <button
                  class="card-action-btn${isRead ? " read-active" : ""}"
                  type="button"
                  data-action="toggle-read"
                  data-id="${escapeHtml(item.id)}"
                  title="${isRead ? "标为未读" : "标为已读"}"
                  aria-label="${isRead ? "标为未读" : "标为已读"}"
                >
                  <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>
                </button>
                <button
                  class="card-action-btn${isBookmarked ? " active" : ""}"
                  type="button"
                  data-action="toggle-bookmark"
                  data-id="${escapeHtml(item.id)}"
                  title="${isBookmarked ? "取消收藏" : "收藏条目"}"
                  aria-label="${isBookmarked ? "取消收藏" : "收藏条目"}"
                >
                  <svg width="17" height="17" viewBox="0 0 24 24" fill="${
                    isBookmarked ? "currentColor" : "none"
                  }" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z"/></svg>
                </button>
              </div>
            </div>

            <h2 class="card-title">${escapeHtml(item.title)}</h2>
            <p class="card-summary">${escapeHtml(item.summary)}</p>

            <div class="insight-box" style="border-left-color:${escapeHtml(cat.color)}">
              <span class="insight-label">为什么值得看：</span>${escapeHtml(item.whyItMatters)}
            </div>

            <div class="card-footer">
              <a
                class="read-link"
                href="${escapeHtml(item.url)}"
                target="_blank"
                rel="noopener noreferrer"
                data-action="open-link"
                data-id="${escapeHtml(item.id)}"
              >
                阅读原文 <span aria-hidden="true">↗</span>
              </a>
              <span class="status-label">${isRead ? "已读" : "未读"}</span>
            </div>
          </article>
        `;
      })
      .join("");
  }

  function bindEvents() {
    els.themeToggleBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme");
      applyTheme(current === "dark" ? "light" : "dark");
    });

    els.issueSelect.addEventListener("change", (e) => {
      state.selectedIssueIndex = Number(e.target.value) || 0;
      state.activeCategory = "all";
      updateIssueBanner();
      renderCategoryTabs();
      renderFeed();
    });

    els.categoryTabs.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-category]");
      if (!btn) return;
      state.activeCategory = btn.dataset.category;
      renderCategoryTabs();
      renderFeed();
    });

    els.searchInput.addEventListener("input", (e) => {
      state.searchQuery = e.target.value;
      renderFeed();
    });

    els.bookmarkFilterBtn.addEventListener("click", () => {
      state.onlyBookmarks = !state.onlyBookmarks;
      els.bookmarkFilterBtn.setAttribute("aria-pressed", String(state.onlyBookmarks));
      renderFeed();
    });

    els.resetFiltersBtn.addEventListener("click", () => {
      state.activeCategory = "all";
      state.searchQuery = "";
      state.onlyBookmarks = false;
      els.searchInput.value = "";
      els.bookmarkFilterBtn.setAttribute("aria-pressed", "false");
      renderCategoryTabs();
      renderFeed();
    });

    els.markAllReadBtn.addEventListener("click", () => {
      const issue = getCurrentIssue();
      for (const item of issue.items) {
        state.readIds.add(item.id);
      }
      saveSet(STORAGE_KEYS.read, state.readIds);
      updateIssueBanner();
      renderFeed();
    });

    els.newsFeed.addEventListener("click", (e) => {
      const actionEl = e.target.closest("[data-action]");
      if (!actionEl) return;
      const { action, id } = actionEl.dataset;

      if (action === "toggle-bookmark") {
        if (state.bookmarks.has(id)) {
          state.bookmarks.delete(id);
        } else {
          state.bookmarks.add(id);
        }
        saveSet(STORAGE_KEYS.bookmarks, state.bookmarks);
        updateIssueBanner();
        renderFeed();
      } else if (action === "toggle-read") {
        if (state.readIds.has(id)) {
          state.readIds.delete(id);
        } else {
          state.readIds.add(id);
        }
        saveSet(STORAGE_KEYS.read, state.readIds);
        updateIssueBanner();
        renderFeed();
      } else if (action === "open-link") {
        state.readIds.add(id);
        saveSet(STORAGE_KEYS.read, state.readIds);
        updateIssueBanner();
        renderFeed();
      }
    });
  }

  async function init() {
    initTheme();
    state.data = await loadBriefings();
    renderHeader();
    renderCategoryTabs();
    renderFeed();
    bindEvents();
  }

  init();
})();
