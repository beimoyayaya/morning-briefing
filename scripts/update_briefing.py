#!/usr/bin/env python3
"""
Daily Morning Briefing updater for GitHub Actions.
Fetches recent Chinese & English RSS feeds across 3 domains (AI, Hardware/Academic, Finance),
calls Gemini API (or optional OpenAI-compatible API) to curate 5-6 high-signal items in Chinese,
and prepends today's issue to data/briefings.json.

Zero third-party dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import email.utils
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

TZ_SHANGHAI = dt.timezone(dt.timedelta(hours=8))
WEEKDAYS_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]

REPO_ROOT = Path(__file__).resolve().parent.parent
BRIEFINGS_PATH = REPO_ROOT / "data" / "briefings.json"

USER_AGENT = "MorningBriefingBot/1.0 (+https://github.com/beimoyayaya/morning-briefing)"

FEEDS: list[dict[str, str]] = [
    # AI & Frontier Tech
    {"category": "ai", "source": "TechCrunch AI", "url": "https://techcrunch.com/category/artificial-intelligence/feed/"},
    {"category": "ai", "source": "Google AI Blog", "url": "https://blog.google/technology/ai/rss/"},
    {"category": "ai", "source": "OpenAI News", "url": "https://openai.com/news/rss.xml"},
    {"category": "ai", "source": "MIT Technology Review", "url": "https://www.technologyreview.com/feed/"},
    {"category": "ai", "source": "Hacker News", "url": "https://hnrss.org/frontpage?points=80"},
    {"category": "ai", "source": "The Verge AI", "url": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"},
    {"category": "ai", "source": "36氪", "url": "https://36kr.com/feed"},
    {"category": "ai", "source": "少数派", "url": "https://sspai.com/feed"},
    # Hard Tech, Semiconductors & Academic
    {"category": "hardware", "source": "IEEE Spectrum", "url": "https://spectrum.ieee.org/feeds/feed.rss"},
    {"category": "hardware", "source": "Ars Technica", "url": "https://feeds.arstechnica.com/arstechnica/technology-lab"},
    {"category": "hardware", "source": "Tom's Hardware", "url": "https://www.tomshardware.com/feeds/all"},
    {"category": "hardware", "source": "Solidot", "url": "https://www.solidot.org/index.rss"},
    {"category": "hardware", "source": "ScienceDaily Engineering", "url": "https://www.sciencedaily.com/rss/matter_energy/engineering.xml"},
    {"category": "hardware", "source": "ScienceDaily CS", "url": "https://www.sciencedaily.com/rss/computers_math/computer_science.xml"},
    # Business & Finance
    {"category": "finance", "source": "CNBC Top News", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114"},
    {"category": "finance", "source": "CNBC Finance", "url": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664"},
    {"category": "finance", "source": "BBC Business", "url": "https://feeds.bbci.co.uk/news/business/rss.xml"},
    {"category": "finance", "source": "FT中文网", "url": "https://www.ftchinese.com/rss/news"},
]


def strip_html(raw: str) -> str:
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:160]


def parse_datetime(raw: str | None) -> dt.datetime | None:
    if not raw:
        return None
    raw = raw.strip()
    try:
        parsed = email.utils.parsedate_to_datetime(raw)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(TZ_SHANGHAI)
    except Exception:
        pass
    try:
        iso = raw.replace("Z", "+00:00")
        parsed = dt.datetime.fromisoformat(iso)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(TZ_SHANGHAI)
    except Exception:
        return None


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def fetch_feed(feed: dict[str, str], cutoff: dt.datetime, max_items: int = 10) -> list[dict[str, str]]:
    req = urllib.request.Request(
        feed["url"],
        headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml"},
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            content = resp.read()
    except Exception as exc:
        print(f"[WARN] Feed failed ({feed['source']}): {exc}", file=sys.stderr)
        return []

    try:
        root = ET.fromstring(content)
    except Exception:
        try:
            sanitized = re.sub(rb"[\x00-\x08\x0b\x0c\x0e-\x1f]", b"", content)
            sanitized = re.sub(
                rb"&(?!amp;|lt;|gt;|quot;|apos;|#\d+;|#x[0-9a-fA-F]+;)",
                b"&amp;",
                sanitized,
            )
            root = ET.fromstring(sanitized)
        except Exception as exc:
            print(f"[WARN] XML parse failed ({feed['source']}): {exc}", file=sys.stderr)
            return []

    entries: list[dict[str, str]] = []
    # Support both RSS <item> and Atom <entry>
    nodes = [el for el in root.iter() if local_name(el.tag) in ("item", "entry")]

    for node in nodes:
        title = ""
        link = ""
        summary = ""
        pub_raw = ""

        for child in node:
            name = local_name(child.tag)
            if name == "title" and not title:
                title = strip_html(child.text or "")
            elif name == "link" and not link:
                href = child.attrib.get("href")
                link = (href or child.text or "").strip()
            elif name in ("description", "summary", "content") and not summary:
                summary = strip_html(child.text or "")
            elif name in ("pubdate", "published", "updated", "date") and not pub_raw:
                pub_raw = (child.text or "").strip()

        if not title or not link.startswith(("http://", "https://")):
            continue

        published_dt = parse_datetime(pub_raw)
        if published_dt is not None and published_dt < cutoff:
            continue

        entries.append(
            {
                "category_hint": feed["category"],
                "source": feed["source"],
                "title": title,
                "url": link,
                "snippet": summary,
                "published": published_dt.strftime("%Y-%m-%d %H:%M") if published_dt else "recent",
            }
        )
        if len(entries) >= max_items:
            break

    return entries


def collect_candidates(now: dt.datetime, hours: int = 36) -> list[dict[str, str]]:
    cutoff = now - dt.timedelta(hours=hours)
    all_items: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(FEEDS)) as pool:
        futures = [pool.submit(fetch_feed, feed, cutoff, 8) for feed in FEEDS]
        for fut in futures:
            for item in fut.result():
                if item["url"] not in seen_urls:
                    seen_urls.add(item["url"])
                    all_items.append(item)

    return all_items


def build_prompt(today_str: str, weekday_zh: str, candidates: list[dict[str, str]], recent_titles: list[str]) -> str:
    numbered = []
    for idx, item in enumerate(candidates, start=1):
        numbered.append(
            f"[{idx}] ({item['category_hint']} | {item['source']} | {item['published']}) "
            f"{item['title']}\n    URL: {item['url']}\n    Snippet: {item['snippet']}"
        )

    recent_block = "\n".join(f"- {t}" for t in recent_titles) if recent_titles else "（无）"

    return f"""你是专业的科技与财经早报编辑，请从下方候选新闻中精选今天的「每日专属早报」（日期：{today_str} {weekday_zh}）。

## 选材要求
1. 必须精选 **6 条**（如果候选确实不足则 5 条），覆盖三个领域且分布均衡（每领域约 2 条）：
   - `ai`：AI 与前沿科技（大模型、开发工具、科技巨头核心动态）
   - `hardware`：硬科技、电子与学术前沿（芯片/半导体、硬件工程、信号处理/电子信息与科研突破）
   - `finance`：商业与财经（宏观经济、行业格局、重磅财报与市场趋势）
2. **严格去噪**：过滤标题党、纯公关软文、无实质进展的口水战、加密货币短线炒作和重复旧闻。
3. **跨天去重**：避免选择与近期已发标题重复的事件：
{recent_block}
4. **完全忠于候选**：每条新闻的 `url` 必须原样取自下方某条候选的 `URL`，禁止编造链接或事实；所有文本统一用自然流畅的**简体中文**撰写。

## 输出 JSON 格式（仅返回合法 JSON，不要 Markdown 代码块）
{{
  "headline": "用分号串联今日 2-3 条最重磅看点的一句话总览（不超过 65 字）",
  "items": [
    {{
      "category": "ai 或 hardware 或 finance",
      "title": "直白凝练的中文标题（不标题党）",
      "summary": "2-3 句核心摘要，说清发生了什么、关键数据或技术细节",
      "whyItMatters": "1 句话点明行业意义、技术影响或后续看点",
      "source": "来源媒体名称（可直接使用候选中的 source）",
      "url": "原样复制对应候选的 URL"
    }}
  ]
}}

## 候选新闻池（共 {len(candidates)} 条）
""" + "\n".join(numbered)


def discover_gemini_flash_models(api_key: str) -> list[str]:
    """Query available Gemini Flash models for this key as an automatic fallback list."""
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models",
        headers={"x-goog-api-key": api_key},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"[WARN] Could not list Gemini models: {exc}", file=sys.stderr)
        return []

    discovered: list[str] = []
    for m in data.get("models", []):
        name = str(m.get("name", "")).removeprefix("models/")
        methods = m.get("supportedGenerationMethods", [])
        if "generateContent" not in methods:
            continue
        low = name.lower()
        if "flash" in low and not any(bad in low for bad in ("omni", "tts", "image", "audio", "live", "embedding", "1.5", "2.0")):
            discovered.append(name)
    # Prefer newer versions first
    discovered.sort(reverse=True)
    return discovered[:5]


def call_gemini(prompt: str, api_key: str) -> dict[str, Any]:
    preferred = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash").strip()
    models_to_try: list[str] = []
    for m in [preferred, "gemini-3.8-flash", "gemini-flash-latest", "gemini-flash-lite-latest"]:
        if m and m not in models_to_try:
            models_to_try.append(m)

    response_schema: dict[str, Any] = {
        "type": "OBJECT",
        "properties": {
            "headline": {"type": "STRING"},
            "items": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "category": {"type": "STRING", "enum": ["ai", "hardware", "finance"]},
                        "title": {"type": "STRING"},
                        "summary": {"type": "STRING"},
                        "whyItMatters": {"type": "STRING"},
                        "source": {"type": "STRING"},
                        "url": {"type": "STRING"},
                    },
                    "required": ["category", "title", "summary", "whyItMatters", "source", "url"],
                },
            },
        },
        "required": ["headline", "items"],
    }

    last_err: Exception | None = None
    tried: set[str] = set()
    discovered_loaded = False
    idx = 0

    while idx < len(models_to_try):
        model = models_to_try[idx]
        idx += 1
        if model in tried:
            continue
        tried.add(model)

        # Try with thinking disabled first on non-lite models; fallback cleanly if 400 rejects thinkingConfig/schema
        if "lite" in model.lower():
            configs: list[dict[str, Any]] = [
                {
                    "temperature": 0.3,
                    "responseMimeType": "application/json",
                    "maxOutputTokens": 8192,
                },
            ]
        else:
            configs = [
                {
                    "temperature": 0.3,
                    "responseMimeType": "application/json",
                    "responseSchema": response_schema,
                    "maxOutputTokens": 8192,
                    "thinkingConfig": {"thinkingBudget": 0},
                },
                {
                    "temperature": 0.3,
                    "responseMimeType": "application/json",
                    "maxOutputTokens": 8192,
                },
            ]

        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for cfg_idx, gen_config in enumerate(configs):
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": gen_config,
            }
            body = json.dumps(payload).encode("utf-8")
            retry_cfg_next = False

            for attempt in range(1, 4):
                req = urllib.request.Request(
                    endpoint,
                    data=body,
                    headers={
                        "Content-Type": "application/json",
                        "x-goog-api-key": api_key,
                    },
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req, timeout=45) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                    candidate = data["candidates"][0]
                    finish_reason = candidate.get("finishReason", "UNKNOWN")
                    parts = candidate.get("content", {}).get("parts", [])
                    if not parts:
                        raise ValueError(f"Empty content parts (finishReason={finish_reason})")
                    text = next((p["text"] for p in reversed(parts) if "text" in p and not p.get("thought")), parts[-1]["text"])
                    print(f"[INFO] Generated briefing using Gemini model: {model} (cfg={cfg_idx}, attempt={attempt}, finish={finish_reason})")
                    return parse_llm_json(text)
                except urllib.error.HTTPError as exc:
                    err_body = exc.read().decode("utf-8", errors="ignore")
                    print(f"[WARN] Gemini model {model} (cfg={cfg_idx}, attempt={attempt}) failed (HTTP {exc.code}): {err_body[:300]}", file=sys.stderr)
                    last_err = exc
                    if exc.code == 400 and cfg_idx == 0:
                        retry_cfg_next = True
                        break
                    if exc.code == 429 and ("quota" in err_body.lower() or "billing" in err_body.lower()):
                        print(f"[INFO] Model {model} has no available quota, switching immediately...", file=sys.stderr)
                        break
                    if exc.code in (429, 500, 502, 503, 504) and attempt < 3:
                        wait_s = 5 * (2 ** (attempt - 1))
                        print(f"[INFO] Transient HTTP {exc.code}, retrying in {wait_s}s...", file=sys.stderr)
                        time.sleep(wait_s)
                        continue
                    break
                except Exception as exc:
                    print(f"[WARN] Gemini model {model} (cfg={cfg_idx}, attempt={attempt}) failed: {exc}", file=sys.stderr)
                    last_err = exc
                    if attempt < 3:
                        wait_s = 4 * attempt
                        print(f"[INFO] Retrying in {wait_s}s...", file=sys.stderr)
                        time.sleep(wait_s)
                        continue
                    break

            if not retry_cfg_next:
                break

        # If initial models all failed, dynamically discover other available Flash models on this API key
        if idx >= len(models_to_try) and not discovered_loaded:
            discovered_loaded = True
            extra = [m for m in discover_gemini_flash_models(api_key) if m not in tried]
            if extra:
                print(f"[INFO] Discovered fallback Gemini models: {extra}")
                models_to_try.extend(extra)

    raise RuntimeError(f"All Gemini models failed. Last error: {last_err}")


def call_openai_compatible(prompt: str, api_key: str) -> dict[str, Any]:
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.deepseek.com/v1").rstrip("/")
    model = os.environ.get("OPENAI_MODEL", "deepseek-chat")
    endpoint = f"{base_url}/chat/completions"

    payload = {
        "model": model,
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": "You output strictly valid UTF-8 JSON only."},
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data["choices"][0]["message"]["content"]
    print(f"[INFO] Generated briefing using OpenAI-compatible model: {model}")
    return parse_llm_json(text)


def parse_llm_json(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


def validate_and_normalize(raw: dict[str, Any], today_str: str, weekday_zh: str, valid_urls: set[str]) -> dict[str, Any]:
    items = raw.get("items")
    if not isinstance(items, list) or len(items) < 3:
        raise ValueError(f"Expected at least 3 curated items, got: {items}")

    valid_categories = {"ai", "hardware", "finance"}
    normalized_items = []
    for idx, item in enumerate(items[:6], start=1):
        cat = str(item.get("category", "")).strip().lower()
        if cat not in valid_categories:
            cat = "ai"
        url = str(item.get("url", "")).strip()
        if valid_urls and url not in valid_urls:
            # Keep only https/http URLs even if slightly normalized
            if not url.startswith(("http://", "https://")):
                raise ValueError(f"Invalid URL returned by LLM: {url}")

        title = str(item.get("title", "")).strip()
        summary = str(item.get("summary", "")).strip()
        why = str(item.get("whyItMatters", "")).strip()
        source = str(item.get("source", "")).strip() or "行业媒体"

        if not title or not summary or not why:
            raise ValueError(f"Incomplete item at index {idx}: {item}")

        normalized_items.append(
            {
                "id": f"{today_str}-{idx:02d}",
                "category": cat,
                "title": title,
                "summary": summary,
                "whyItMatters": why,
                "source": source,
                "url": url,
            }
        )

    headline = str(raw.get("headline", "")).strip()
    if not headline:
        headline = "；".join(it["title"] for it in normalized_items[:3])

    return {
        "date": today_str,
        "weekday": weekday_zh,
        "readMinutes": 3,
        "headline": headline,
        "items": normalized_items,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Update daily morning briefing JSON.")
    parser.add_argument("--dry-run", action="store_true", help="Only fetch RSS candidates and print summary without calling LLM or writing files.")
    parser.add_argument("--skip-if-exists", action="store_true", help="Exit 0 immediately if today's date already exists in data/briefings.json.")
    args = parser.parse_args()

    now = dt.datetime.now(TZ_SHANGHAI)
    today_str = now.strftime("%Y-%m-%d")
    weekday_zh = WEEKDAYS_ZH[now.weekday()]

    briefings = json.loads(BRIEFINGS_PATH.read_text(encoding="utf-8"))
    if args.skip_if_exists and any(iss.get("date") == today_str for iss in briefings.get("issues", [])):
        print(f"[INFO] Briefing for {today_str} already exists. Skipping duplicate scheduled run.")
        return 0

    print(f"[INFO] Running briefing updater for {today_str} ({weekday_zh})")
    candidates = collect_candidates(now=now, hours=36)
    if len(candidates) < 6:
        print("[WARN] Fewer than 6 candidates in 36h window, widening to 72h...")
        candidates = collect_candidates(now=now, hours=72)

    by_cat: dict[str, int] = {}
    for c in candidates:
        by_cat[c["category_hint"]] = by_cat.get(c["category_hint"], 0) + 1
    print(f"[INFO] Collected {len(candidates)} candidates: {by_cat}")

    if not candidates:
        print("[ERROR] No RSS candidates collected.", file=sys.stderr)
        return 1

    if args.dry_run:
        for sample in candidates[:8]:
            print(f"  - [{sample['category_hint']}] ({sample['source']}) {sample['title']}")
        return 0

    recent_titles: list[str] = []
    for old_issue in briefings.get("issues", [])[:3]:
        if old_issue.get("date") == today_str:
            continue
        for old_item in old_issue.get("items", []):
            if old_item.get("title"):
                recent_titles.append(old_item["title"])

    # Pick up to 8 balanced candidates per domain (24 total) for fast, low-token curation
    balanced: list[dict[str, str]] = []
    for cat in ("ai", "hardware", "finance"):
        cat_items = [c for c in candidates if c["category_hint"] == cat][:8]
        balanced.extend(cat_items)

    prompt = build_prompt(today_str, weekday_zh, balanced or candidates[:24], recent_titles)

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()

    if gemini_key:
        raw_result = call_gemini(prompt, gemini_key)
    elif openai_key:
        raw_result = call_openai_compatible(prompt, openai_key)
    else:
        print(
            "[ERROR] Missing API key. Please set GEMINI_API_KEY (or OPENAI_API_KEY) in GitHub Repository Secrets.",
            file=sys.stderr,
        )
        return 1

    valid_urls = {c["url"] for c in candidates}
    new_issue = validate_and_normalize(raw_result, today_str, weekday_zh, valid_urls)

    issues: list[dict[str, Any]] = briefings.get("issues", [])
    issues = [iss for iss in issues if iss.get("date") != today_str]
    issues.insert(0, new_issue)
    briefings["issues"] = issues[:60]

    BRIEFINGS_PATH.write_text(
        json.dumps(briefings, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[INFO] Updated {BRIEFINGS_PATH} with {len(new_issue['items'])} items for {today_str}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
