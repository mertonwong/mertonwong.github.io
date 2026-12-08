# 投资观察看板（本地）

中文暗色 UI，实时读取 `../watchlist`、`../analysis`、`../logs`、`../daily`。

## 启动

```bash
python3 /workspace/invest/dashboard/server.py
```

浏览器打开：**http://127.0.0.1:8765/**

仅依赖 Python 3 标准库（`http.server`），无需 pip。

## 页面

| 页面 | 说明 |
|------|------|
| 总览 `/` | **今日总结**（`daily/YYYY-MM-DD.md`）+ 观察卡片：最新价、**目标价**突出、中文 `latest_verdict` |
| 详情 `#/ticker/BTC` | 中文最新结论、**基本面**格子、完整分析、**更新日志** |
| 日志 `#/logs` | **每次轮询一条**（日期+时间），展开为中文正文 |

## API

- `GET /api/overview` — `daily_summary` + tickers（含 `latest_verdict`、`target_buy`）
- `GET /api/ticker/{sym}` — 标的 + `latest_verdict` + `updates[]` + analysis markdown + **`fundamentals`**
- `GET /api/logs` — 轮询条目索引（每条含 `ts` / `title`）
- `GET /api/logs/entry/{YYYY-MM-DDTHH-MM-SS}` — 单条中文正文
- `GET /api/logs/{YYYY-MM-DD}` — 旧版按日日志（兼容）

## 数据

```
invest/
  watchlist/*.json   # latest_verdict, updates[{ts,text_zh}]
  analysis/*.md
  daily/YYYY-MM-DD.md
  logs/entries.jsonl # 每轮询一条 {ts,title,body_zh,...}
  logs/entries/*.md
  logs/YYYY-MM-DD.md # 原始按日 quiet log（保留）
```

## 目录

```
dashboard/
  server.py
  README.md
  static/
    index.html
    app.css
    app.js
    markdown.js
```

## 基本面

详情页「基本面」展示市值、Forward P/E、市销率 PS、FCF Yield、毛利率、营业利润率、净利率、ROE、ROIC、现金、负债。

- 缓存：`market/fundamentals/{SYM}.json`（毛利率等随财报；市值/PE/PS/FCF Yield 打开详情时用 `last_price` 重算）
- 拉取：`/workspace/invest/.venv/bin/python /workspace/invest/scripts/fetch_fundamentals.py`（需 yfinance；加密货币跳过）
- API：`GET /api/ticker/{sym}` 返回 `fundamentals` 对象；缺字段为 `null`，UI 显示 —


## GitHub Pages（公开静态版，2026-10-27 起替代 Mac 同步）

```bash
bash /workspace/invest/publish_pages.sh
```

- 网址：**https://mertonwong.github.io/invest/**（仓库 `mertonwong/mertonwong.github.io`，`main` 分支 `invest/` 子目录；根目录是另一个站点「每日资讯」，不要动）
- `scripts/publish_pages.py` 导入 `server.py`，把 `/api/overview`、`/api/ticker/{SYM}`、`/api/logs`、`/api/logs/entry/{id}` 预渲染成 `api/*.json`；`static/static-shim.js` 把前端的 `fetch('/api/...')` 映射到这些 JSON，全部相对路径。
- 构建输出 `/workspace/pages-build/invest`，工作副本 `/workspace/pages-repo`；数据没变时 `no changes` 退出 0，失败退出非 0。
- 认证：环境变量 `GITHUB_PAGES_TOKEN`（细粒度 PAT，仅此仓库 Contents 读写），通过临时 credential helper 使用，不写入 git config、不打印。
- 静态版限制：基本面市值/PE/PS/FCF Yield 按发布时的最新价计算（打开详情不再实时重算或拉 yfinance）；HYPE 链上指标为发布时缓存；拖动排序只存在本机浏览器（不写回 `ui_order.json`）；「刷新」只是重新读取最近一次发布的快照。
- 站点公开：只发布看板本来就显示的内容（ticker JSON 去掉了未渲染的原始 `watchlist` 字段；不发布 logs 原始文件、routine_debug、.venv、脚本）。
