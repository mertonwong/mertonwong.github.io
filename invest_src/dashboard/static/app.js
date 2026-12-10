(function () {
  const main = document.getElementById("main");
  const genAt = document.getElementById("gen-at");
  const refreshBtn = document.getElementById("refresh-btn");

  // Card order: published ui_order.json (already applied to data.tickers) is
  // the source of truth. Browser localStorage may keep a same-publish drag
  // reorder; it is ignored when the published order changes (new sig).
  const ORDER_KEY = "invest-watch-card-order";
  const ORDER_SIG_KEY = "invest-watch-card-order-sig";
  let officialOrderSig = "";

  function tickersSig(tickers) {
    return tickers.map((t) => String(t && t.ticker != null ? t.ticker : t)).join("\n");
  }

  function loadSavedOrder(officialSig) {
    try {
      const raw = localStorage.getItem(ORDER_KEY);
      if (!raw) return null;
      const arr = JSON.parse(raw);
      if (!Array.isArray(arr) || !arr.length) return null;
      const sig = localStorage.getItem(ORDER_SIG_KEY);
      // Legacy saves have no sig and were often based on a stale DEFAULT_ORDER.
      if (!sig || !officialSig || sig !== officialSig) return null;
      return arr.map(String);
    } catch {
      return null;
    }
  }

  function saveOrder(tickers) {
    try {
      localStorage.setItem(ORDER_KEY, JSON.stringify(tickers));
      if (officialOrderSig) localStorage.setItem(ORDER_SIG_KEY, officialOrderSig);
    } catch {
      /* ignore quota */
    }
    fetch("/api/order", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ tickers }),
    }).catch(() => {});
  }

  function sortTickers(tickers) {
    officialOrderSig = tickersSig(tickers);
    const saved = loadSavedOrder(officialOrderSig);
    if (!saved || !saved.length) return tickers.slice();
    const rank = new Map(saved.map((t, i) => [String(t).toUpperCase(), i]));
    return tickers.slice().sort((a, b) => {
      const ta = String(a.ticker || "").toUpperCase();
      const tb = String(b.ticker || "").toUpperCase();
      const ia = rank.has(ta) ? rank.get(ta) : 10000;
      const ib = rank.has(tb) ? rank.get(tb) : 10000;
      if (ia !== ib) return ia - ib;
      return ta.localeCompare(tb);
    });
  }

  /* Day change % as reported by the price source (fetch_quotes.py).
     Colour: green = up, red = down (same green/red tokens the dashboard already uses). */
  function fmtDayChange(t) {
    const v = t && t.day_change_pct;
    if (v == null || v === "" || Number.isNaN(Number(v))) return "";
    const x = Number(v);
    const cls = x > 0 ? "up" : x < 0 ? "down" : "flat";
    const sign = x > 0 ? "+" : x < 0 ? "−" : "";
    const lab = t.day_change_basis === "24h" ? '<span class="chg-basis">24h</span>' : "";
    return '<span class="day-chg ' + cls + '" title="' + (t.day_change_basis === "24h" ? "24 小时涨跌" : "今日涨跌") + '">' +
      lab + sign + Math.abs(x).toFixed(2) + "%</span>";
  }

  function fmtMoney(n, ticker) {
    if (n == null || n === "") return "—";
    const x = Number(n);
    if (Number.isNaN(x)) return String(n);
    const isKrw = String(ticker || "").toUpperCase().endsWith(".KS");
    const prefix = isKrw ? "₩" : "$";
    if (Math.abs(x) >= 1000) {
      return (
        prefix +
        x.toLocaleString("en-US", { maximumFractionDigits: x >= 10000 ? 0 : 2 })
      );
    }
    return (
      prefix +
      x.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    );
  }



  function fmtBigMoney(n, currency) {
    if (n == null || n === "") return "—";
    const x = Number(n);
    if (Number.isNaN(x)) return "—";
    const abs = Math.abs(x);
    const sign = x < 0 ? "-" : "";
    const cur = String(currency || "USD").toUpperCase();
    const sym =
      cur === "USD"
        ? "$"
        : cur === "HKD"
          ? "HK$"
          : cur === "KRW"
            ? "₩"
            : cur === "CNY" || cur === "RMB"
              ? "¥"
              : cur === "EUR"
                ? "€"
                : cur + " ";
    // Chinese 亿 = 1e8; 万亿 = 1e12
    if (abs >= 1e12) return sign + sym + (abs / 1e12).toFixed(2) + "万亿";
    if (abs >= 1e8) return sign + sym + (abs / 1e8).toFixed(1) + "亿";
    if (abs >= 1e6) return sign + sym + (abs / 1e6).toFixed(1) + "M";
    return (
      sign +
      sym +
      abs.toLocaleString("en-US", { maximumFractionDigits: 0 })
    );
  }

  function fmtRatioX(n) {
    if (n == null || n === "") return "—";
    const x = Number(n);
    if (Number.isNaN(x)) return "—";
    if (!Number.isFinite(x)) return "—";
    if (x < 0) return "负";
    return x.toFixed(1) + "x";
  }

  function fmtPctRatio(n) {
    if (n == null || n === "") return "—";
    const x = Number(n);
    if (Number.isNaN(x)) return "—";
    // stored as fraction (0.25 = 25%)
    const pct = x * 100;
    const abs = Math.abs(pct);
    const digits = abs >= 100 ? 0 : abs >= 10 ? 1 : 1;
    return pct.toFixed(digits) + "%";
  }

  function renderFundamentals(f) {
    if (!f || f.skipped === "crypto") {
      return "";
    }
    if (!f.present) {
      return (
        '<section class="panel fundamentals-panel"><h2>基本面</h2>' +
        '<div class="empty">暂无基本面缓存（可运行 scripts/fetch_fundamentals.py）</div></section>'
      );
    }
    const cur = f.currency || "USD";
    const finCur =
      f.currency_mismatch && f.financial_currency
        ? f.financial_currency
        : cur;
    const cells = [
      ["市值", fmtBigMoney(f.market_cap, cur)],
      ["Forward P/E", fmtRatioX(f.forward_pe)],
      ["市销率 PS", fmtRatioX(f.ps)],
      ["FCF Yield", fmtPctRatio(f.fcf_yield)],
      ["毛利率", fmtPctRatio(f.gross_margin)],
      ["营业利润率", fmtPctRatio(f.op_margin)],
      ["净利率", fmtPctRatio(f.net_margin)],
      ["ROE", fmtPctRatio(f.roe)],
      ["ROIC", fmtPctRatio(f.roic)],
      ["现金", fmtBigMoney(f.cash, finCur)],
      ["负债", fmtBigMoney(f.debt, finCur)],
    ];
    let grid = '<div class="fundamentals-grid">';
    for (const [label, value] of cells) {
      grid +=
        '<div class="fund-cell"><div class="fund-label">' +
        escapeText(label) +
        '</div><div class="fund-value">' +
        escapeText(value) +
        "</div></div>";
    }
    grid += "</div>";
    const asOf =
      f.price_derived_as_of || f.fundamentals_as_of || f.as_of || "";
    const sticky = f.fundamentals_as_of || f.as_of || "";
    let foot = '<div class="fundamentals-foot">';
    if (asOf) {
      foot += "数据截至 " + escapeText(fmtTime(asOf));
      if (sticky && sticky !== asOf) {
        foot += " · 财报字段 " + escapeText(fmtDateTimeShort(sticky));
      }
      if (f.source) foot += " · " + escapeText(String(f.source));
      if (f.currency_mismatch) {
        foot +=
          " · 报表币种 " +
          escapeText(String(f.financial_currency || "")) +
          " 与报价不同，PS/FCF Yield 暂缺";
      }
    } else {
      foot += "数据来源：Yahoo Finance";
    }
    foot += "</div>";
    return (
      '<section class="panel fundamentals-panel"><h2>基本面</h2>' +
      grid +
      foot +
      "</section>"
    );
  }

  function fmtTokenAmt(n, unit) {
    if (n == null || n === "") return "—";
    const x = Number(n);
    if (Number.isNaN(x)) return "—";
    const abs = Math.abs(x);
    let body;
    if (abs >= 1e8) body = (x / 1e8).toFixed(2) + "亿";
    else if (abs >= 1e4) body = (x / 1e4).toFixed(abs >= 1e7 ? 0 : 1) + "万";
    else body = x.toLocaleString("en-US", { maximumFractionDigits: 0 });
    return body + (unit ? " " + unit : "");
  }

  function fmtShortDate(iso) {
    if (!iso) return "—";
    const m = String(iso).match(/^(\d{4})-(\d{2})-(\d{2})/);
    if (!m) return String(iso);
    return Number(m[2]) + "/" + Number(m[3]);
  }

  function renderCryptoMetrics(c, ticker) {
    if (!c || !c.present) return "";
    const unit = ticker || "";
    const px =
      c.price == null
        ? "—"
        : "$" + Number(c.price).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    const pxChg =
      c.chg_24h_pct == null ? "" : " (" + (c.chg_24h_pct >= 0 ? "+" : "") + Number(c.chg_24h_pct).toFixed(1) + "%)";
    const sub = (main, extra) => (extra ? main + '<div class="fund-sub">' + escapeText(extra) + "</div>" : main);
    const cells = [
      ["价格", escapeText(px + pxChg)],
      ["流通市值", escapeText(fmtBigMoney(c.market_cap_circ, "USD"))],
      ["FDV", escapeText(fmtBigMoney(c.fdv, "USD"))],
      [
        "24h 永续成交量",
        sub(
          escapeText(fmtBigMoney(c.perp_vol_24h, "USD")),
          c.hip3_vol_share != null ? "HIP-3 占 " + fmtPctRatio(c.hip3_vol_share) : ""
        ),
      ],
      ["30日成交量", escapeText(fmtBigMoney(c.perp_vol_30d, "USD"))],
      [
        "未平仓 OI",
        sub(
          escapeText(fmtBigMoney(c.open_interest, "USD")),
          c.open_interest_hip3 != null ? "HIP-3 " + fmtBigMoney(c.open_interest_hip3, "USD") : ""
        ),
      ],
      ["30日手续费", escapeText(fmtBigMoney(c.fees_30d, "USD"))],
      [
        "年化收入",
        sub(
          escapeText(fmtBigMoney(c.revenue_annualized, "USD")),
          c.p_rev_circ != null ? "流通口径 " + fmtRatioX(c.p_rev_circ) : ""
        ),
      ],
      [
        "援助基金持仓",
        sub(
          escapeText(fmtTokenAmt(c.af_hype, unit)),
          c.af_value_usd != null ? "≈ " + fmtBigMoney(c.af_value_usd, "USD") : ""
        ),
      ],
      [
        "30日回购",
        sub(
          escapeText(fmtTokenAmt(c.af_buy_30d_hype, unit)),
          c.af_buy_30d_usd != null ? "≈ " + fmtBigMoney(c.af_buy_30d_usd, "USD") : ""
        ),
      ],
      [
        "回购收益率",
        sub(
          escapeText(fmtPctRatio(c.buyback_yield_circ)),
          c.buyback_yield_fdv != null ? "FDV 口径 " + fmtPctRatio(c.buyback_yield_fdv) : ""
        ),
      ],
      [
        "下次解锁",
        sub(
          escapeText(fmtShortDate(c.next_unlock_date)),
          c.last_unlock_actual && c.last_unlock_actual.amount != null
            ? "上次实发 " + fmtTokenAmt(c.last_unlock_actual.amount, "")
            : ""
        ),
      ],
      ["月度解锁上限", escapeText(fmtTokenAmt(c.unlock_monthly_cap, unit))],
      [
        "质押率",
        sub(
          escapeText(fmtPctRatio(c.stake_ratio)),
          c.staked_hype != null ? fmtTokenAmt(c.staked_hype, unit) : ""
        ),
      ],
    ];
    let grid = '<div class="fundamentals-grid">';
    for (const [label, valueHtml] of cells) {
      grid +=
        '<div class="fund-cell"><div class="fund-label">' +
        escapeText(label) +
        '</div><div class="fund-value">' +
        valueHtml +
        "</div></div>";
    }
    grid += "</div>";
    let foot = '<div class="fundamentals-foot">';
    if (c.as_of) foot += "数据截至 " + escapeText(fmtTime(c.as_of));
    if (c.source) foot += " · " + escapeText(String(c.source));
    foot += " · 每日更新";
    if (c.af_buy_30d_method) foot += " · 回购：" + escapeText(String(c.af_buy_30d_method));
    if (Array.isArray(c.stale_fields) && c.stale_fields.length) {
      foot += " · 部分字段沿用上次数据";
    }
    foot += "</div>";
    return (
      '<section class="panel fundamentals-panel crypto-metrics-panel"><h2>链上指标</h2>' +
      grid +
      foot +
      "</section>"
    );
  }

  function renderShortMetrics(m) {
    if (!m || !m.generated_at) return "";
    const f2 = (x, d) => (x == null ? "-" : Number(x).toFixed(d == null ? 2 : d));
    const mn = m.mnav || {}, sc = m.strc || {}, bo = (m.short || {}).borrow || {};
    const cells = [
      ["mNAV", (mn.strategy_def == null ? "-" : f2(mn.strategy_def) + "x")],
      ["STRC 价格", sc.price == null ? "-" : "$" + f2(sc.price)],
      ["STRC 股息率", sc.rate_pct == null ? "-" : f2(sc.rate_pct, 2) + "%"],
      ["借券年费（IBKR）", bo.fee_pct == null ? "-" : f2(bo.fee_pct) + "%"],
    ];
    let grid = '<div class="fundamentals-grid">';
    for (const [label, v] of cells) {
      grid += '<div class="fund-cell"><div class="fund-label">' + escapeText(label) + '</div><div class="fund-value">' + escapeText(v) + "</div></div>";
    }
    grid += "</div>";
    const foot = '<div class="fundamentals-foot">刷新 ' + escapeText(fmtTime(m.generated_at)) + " · mNAV 为 strategy.com 口径（股价÷每股净 BTC 价值）· 美股盯盘顺带更新，非实时</div>";
    return '<section class="panel fundamentals-panel crypto-metrics-panel"><h2>做空监控</h2>' + grid + foot + "</section>";
  }


  // ---- MSTR detail: mNAV history line chart (strategy.com official daily series) ----
  function mnavDayNum(d) {
    const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(d || ""));
    if (!m) return NaN;
    return Date.UTC(+m[1], +m[2] - 1, +m[3]) / 86400000;
  }
  function mnavMD(d) {
    const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(d || ""));
    return m ? +m[2] + "/" + +m[3] : String(d || "");
  }
  function mnavX(v) { return v == null || isNaN(v) ? "-" : Number(v).toFixed(2) + "x"; }
  function renderMnavChart(h) {
    const W = 380, H = 220, L = 32, R = 10, T = 18, B = 28;
    const raw = (h.series || []).map((p) => [String(p[0]), Number(p[1]), mnavDayNum(p[0])]).filter((p) => !isNaN(p[2]) && !isNaN(p[1]));
    if (raw.length < 2) return "";
    const t0 = raw[0][2], t1 = raw[raw.length - 1][2];
    let lo = Infinity, hi = -Infinity;
    for (const p of raw) { lo = Math.min(lo, p[1]); hi = Math.max(hi, p[1]); }
    lo = Math.min(lo, 1.0); hi = Math.max(hi, 1.0);
    const pad = (hi - lo) * 0.12 || 0.1; lo -= pad; hi += pad;
    const X = (t) => L + ((t - t0) / (t1 - t0 || 1)) * (W - L - R);
    const Y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
    const f = (n) => n.toFixed(1);
    let svg = '<svg class="ah-svg mnav-svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="MSTR mNAV 历史曲线">';
    // y grid + labels
    const span = hi - lo;
    const step = span > 1.2 ? 0.25 : span > 0.5 ? 0.1 : 0.05;
    for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) {
      const y = Y(v);
      svg += '<line class="mnav-grid" x1="' + L + '" y1="' + f(y) + '" x2="' + (W - R) + '" y2="' + f(y) + '"/>';
      svg += '<text class="mnav-ytick" text-anchor="end" x="' + (L - 4) + '" y="' + f(y + 4) + '">' + v.toFixed(2) + "</text>";
    }
    svg += '<line class="ah-axis" x1="' + L + '" y1="' + (H - B) + '" x2="' + (W - R) + '" y2="' + (H - B) + '"/>';
    // reference line mNAV = 1.0
    const y1 = Y(1.0);
    svg += '<line class="mnav-ref" x1="' + L + '" y1="' + f(y1) + '" x2="' + (W - R) + '" y2="' + f(y1) + '"/>';
    // line (break on gaps > 7 calendar days)
    let seg = [];
    const flush = () => { if (seg.length > 1) svg += '<polyline class="ah-line" points="' + seg.join(" ") + '"/>'; seg = []; };
    for (let i = 0; i < raw.length; i++) {
      if (i > 0 && raw[i][2] - raw[i - 1][2] > 7) flush();
      seg.push(f(X(raw[i][2])) + "," + f(Y(raw[i][1])));
    }
    flush();
    // max / min markers
    const st = h.stats || {};
    const mark = (d, v, up, label) => {
      const t = mnavDayNum(d); if (isNaN(t)) return "";
      const x = X(t), y = Y(v);
      const anchor = x > W - 80 ? "end" : x < L + 60 ? "start" : "middle";
      const dx = anchor === "start" ? 4 : anchor === "end" ? -4 : 0;
      return '<circle class="ah-pk" cx="' + f(x) + '" cy="' + f(y) + '" r="2.6"/><text class="ah-lbl" text-anchor="' + anchor + '" x="' + f(x + dx) + '" y="' + f(y + (up ? -7 : 14)) + '">' + label + " " + mnavMD(d) + " " + mnavX(v) + "</text>";
    };
    const cur = raw[raw.length - 1];
    if (st.max && st.max[0] !== cur[0]) svg += mark(st.max[0], Number(st.max[1]), true, "最高");
    if (st.min && st.min[0] !== cur[0]) svg += mark(st.min[0], Number(st.min[1]), false, "最低");
    // current dot + label
    {
      const x = X(cur[2]), y = Y(cur[1]);
      svg += '<circle class="ah-cur-ring" cx="' + f(x) + '" cy="' + f(y) + '" r="6.5"/><circle class="ah-cur" cx="' + f(x) + '" cy="' + f(y) + '" r="3.8"/>';
      svg += '<text class="ah-lbl ah-lbl-cur" text-anchor="end" x="' + f(x - 9) + '" y="' + f(y + (cur[1] > (lo + hi) / 2 ? 15 : -9)) + '">现值 ' + mnavX(cur[1]) + "</text>";
    }
    // x-axis: month ticks (labelled with year), thinned on narrow screens
    {
      const months = [];
      const d0 = new Date(t0 * 86400000), d1 = new Date(t1 * 86400000);
      let yy = d0.getUTCFullYear(), mm = d0.getUTCMonth();
      for (let k = 0; k < 240; k++) {
        const t = Date.UTC(yy, mm, 1) / 86400000;
        if (t > t1) break;
        if (t >= t0) months.push({ t: t, y: yy, m: mm + 1 });
        mm++; if (mm > 11) { mm = 0; yy++; }
      }
      const totalMonths = (d1.getUTCFullYear() - d0.getUTCFullYear()) * 12 + d1.getUTCMonth() - d0.getUTCMonth() + 1;
      const stepWide = totalMonths > 48 ? 6 : totalMonths > 24 ? 3 : totalMonths > 8 ? 2 : 1;
      const stepNarrow = totalMonths > 48 ? 12 : totalMonths > 24 ? 6 : totalMonths > 8 ? 3 : 2;
      for (const mo of months) {
        const x = X(mo.t);
        if (x - L < 78 || (W - R) - x < 92) continue;
        const idx = (mo.y - d0.getUTCFullYear()) * 12 + mo.m - 1 - d0.getUTCMonth();
        const wide = idx % stepWide === 0, narrow = idx % stepNarrow === 0;
        if (!wide && !narrow) continue;
        const cls = wide && narrow ? "" : wide ? " ah-tick-wide-only" : " ah-tick-narrow-only";
        svg += '<line class="ah-tick' + cls + '" x1="' + f(x) + '" y1="' + (H - B) + '" x2="' + f(x) + '" y2="' + (H - B + 4) + '"/>';
        const lab = (mo.m === 1 || mo === months[0]) ? mo.y + "-" + String(mo.m).padStart(2, "0") : mo.m + "月";
        svg += '<text class="ah-year' + cls.replace(/tick/g, "year") + '" text-anchor="middle" x="' + f(x) + '" y="' + (H - 8) + '">' + lab + "</text>";
      }
    }
    // start / end dates at the axis ends
    svg += '<text class="ah-year" x="' + L + '" y="' + (H - 8) + '">' + raw[0][0].slice(0, 4) + "/" + mnavMD(raw[0][0]) + "</text>";
    svg += '<text class="ah-year" text-anchor="end" x="' + (W - R) + '" y="' + (H - 8) + '">' + cur[0].slice(0, 4) + "/" + mnavMD(cur[0]) + "</text>";
    return svg + "</svg>";
  }
  function renderMnavHistory(h) {
    if (!h || !Array.isArray(h.series) || h.series.length < 2) return "";
    const st = h.stats || {};
    const chart = renderMnavChart(h);
    if (!chart) return "";
    const md = (d) => { const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(d || "")); return m ? +m[2] + "/" + +m[3] : String(d || ""); };
    const maxD = (st.max_dates || [st.max && st.max[0]]).map(md).join("、");
    const minD = (st.min_dates || [st.min && st.min[0]]).map(md).join("、");
    const cur = st.current || h.series[h.series.length - 1];
    let pos = "";
    if (st.max && st.min) {
      const rng = Number(st.max[1]) - Number(st.min[1]);
      const frac = rng > 0 ? (Number(cur[1]) - Number(st.min[1])) / rng : 0.5;
      pos = frac <= 0.33 ? "处于区间偏低位置" : frac >= 0.67 ? "处于区间偏高位置" : "处于区间中部";
    }
    const cap = "数据为 strategy.com 图表接口公布的官方日度 mNAV（收盘），口径为股价÷每股净 BTC 价值，与上方卡片一致；官方序列自 " +
      md(st.start) + " 起。区间最高 " + mnavX(st.max && st.max[1]) + "（" + maxD + "），最低 " +
      mnavX(st.min && st.min[1]) + "（" + minD + "）；最新 " + mnavX(cur[1]) + "（" + md(cur[0]) + " 收盘）" + (pos ? "，" + pos : "") + "。";
    return '<section class="panel mnav-history-panel"><h2>mNAV 历史曲线</h2>' +
      '<div class="ah-legend"><span><i class="ah-k ah-k-line"></i>mNAV（日度）</span><span><i class="ah-k mnav-k-ref"></i>1.0x 参考线</span><span><i class="ah-k ah-k-cur"></i>现值</span></div>' +
      '<div class="mnav-chart">' + chart + "</div>" +
      '<p class="mnav-caption">' + escapeText(cap) + "</p></section>";
  }

  // ---- gold valuation panel: 7 horizontal row cards (text left, SVG history chart right) ----
  function ahTime(d) {
    let m = /^(\d{4})Q(\d)$/.exec(d);
    if (m) return +m[1] + (+m[2] - 0.5) / 4;
    m = /^(\d{4})-(\d{2})(?:-(\d{2}))?/.exec(d);
    if (m) return +m[1] + (+m[2] - 1) / 12 + (m[3] ? (+m[3] - 1) / 372 : 0);
    return NaN;
  }
  function ahFmt(id, x) {
    if (x == null || isNaN(x)) return "-";
    if (id === "gold_m2" || id === "gold_spx") return x.toFixed(3);
    if (id === "gold_oil" || id === "gold_silver") return x.toFixed(1);
    if (id === "price_aisc") return x.toFixed(2) + "倍";
    if (id === "official_gold_debt") return x.toFixed(1) + "%";
    if (id === "positioning") return Math.round(x) + "吨";
    return String(x);
  }
  function ahYear(d) { return String(d).slice(0, 4); }
  function renderAnchorChart(h) {
    const W = 380, H = 200, L = 8, R = 10, T = 16, B = 26;
    const pts = h.series.map((p) => [ahTime(p[0]), p[1]]).filter((p) => !isNaN(p[0]));
    const cur = h.current || {};
    const ct = ahTime(cur.date), cv = cur.value;
    if (!isNaN(ct) && cv != null && ct > pts[pts.length - 1][0]) pts.push([ct, cv]);
    const st = h.stats || {};
    const post = ahTime((window.__ahPostStart || "2022-01") + "");
    const t0 = pts[0][0], t1 = pts[pts.length - 1][0];
    let lo = Infinity, hi = -Infinity;
    for (const p of pts) { if (p[1] < lo) lo = p[1]; if (p[1] > hi) hi = p[1]; }
    if (st.full_median != null) { lo = Math.min(lo, st.full_median); hi = Math.max(hi, st.full_median); }
    const pad = (hi - lo) * 0.08 || 1; lo -= pad; hi += pad;
    const X = (t) => L + ((t - t0) / (t1 - t0)) * (W - L - R);
    const Y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
    const f = (n) => n.toFixed(1);
    let svg = '<svg class="ah-svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' + escapeText(h.name + " 历史走势") + '">';
    // post-2022 shading
    const px = X(Math.max(post, t0));
    svg += '<rect class="ah-post" x="' + f(px) + '" y="' + T + '" width="' + f(W - R - px) + '" height="' + (H - T - B) + '"/>';
    // AISC p25-p75 band
    if (h.id === "price_aisc" && h.cycles) {
      svg += '<rect class="ah-band" x="' + L + '" y="' + f(Y(h.cycles.p75)) + '" width="' + (W - L - R) + '" height="' + f(Y(h.cycles.p25) - Y(h.cycles.p75)) + '"/>';
    }
    svg += '<line class="ah-axis" x1="' + L + '" y1="' + (H - B) + '" x2="' + (W - R) + '" y2="' + (H - B) + '"/>';
    // medians
    const ym = Y(st.full_median);
    svg += '<line class="ah-med" x1="' + L + '" y1="' + f(ym) + '" x2="' + (W - R) + '" y2="' + f(ym) + '"/>';
    const yp = Y(st.post2022_median);
    svg += '<line class="ah-med2" x1="' + f(px) + '" y1="' + f(yp) + '" x2="' + (W - R) + '" y2="' + f(yp) + '"/>';
    // line
    svg += '<polyline class="ah-line" points="' + pts.map((p) => f(X(p[0])) + "," + f(Y(p[1]))).join(" ") + '"/>';
    // labels for medians (left side, over the line with halo)
    // median labels sit at the left edge: the upper line's label above it, the lower line's label below it
    const upperIsFull = ym <= yp;
    svg += '<text class="ah-lbl ah-lbl-med" x="' + (L + 2) + '" y="' + f(upperIsFull ? ym - 4 : ym + 12) + '">全史中位 ' + escapeText(ahFmt(h.id, st.full_median)) + "</text>";
    svg += '<text class="ah-lbl ah-lbl-med2" x="' + (L + 2) + '" y="' + f(upperIsFull ? yp + 12 : yp - 4) + '">22年来中位 ' + escapeText(ahFmt(h.id, st.post2022_median)) + "</text>";
    // peaks / troughs (full history)
    const mark = (d, v, up) => {
      const t = ahTime(d); if (isNaN(t)) return "";
      const x = X(t), y = Y(v); const anchor = x > W - 70 ? "end" : x < 70 ? "start" : "middle";
      return '<circle class="ah-pk" cx="' + f(x) + '" cy="' + f(y) + '" r="2.6"/><text class="ah-lbl" text-anchor="' + anchor + '" x="' + f(x) + '" y="' + f(y + (up ? -6 : 12)) + '">' + ahYear(d) + " " + escapeText(ahFmt(h.id, v)) + "</text>";
    };
    if (st.full_max) svg += mark(st.full_max[0], st.full_max[1], true);
    if (st.full_min) svg += mark(st.full_min[0], st.full_min[1], false);
    // current dot
    if (!isNaN(ct) && cv != null) {
      const x = X(ct), y = Y(cv);
      svg += '<circle class="ah-cur-ring" cx="' + f(x) + '" cy="' + f(y) + '" r="6.5"/><circle class="ah-cur" cx="' + f(x) + '" cy="' + f(y) + '" r="3.8"/>';
      svg += '<text class="ah-lbl ah-lbl-cur" text-anchor="end" x="' + f(x - 9) + '" y="' + f(y + (cv > (lo + hi) / 2 ? 14 : -8)) + '">现值 ' + escapeText(ahFmt(h.id, cv)) + "</text>";
    }
    // x-axis year ticks: desktop every 2-4 years depending on span, narrow screens every 3-5; each set is generated on its own
    {
      const y0 = Math.floor(t0), y1 = Math.floor(t1), span = t1 - t0;
      const stepAll = span > 22 ? 4 : span > 12 ? 3 : 2;
      const stepNarrow = span > 22 ? 5 : span > 12 ? 4 : 3;
      const cand = [];
      for (let yr = y0 + 1; yr < y1; yr++) {
        const x = X(yr);
        if (x - L < 44 || (W - R) - x < 44) continue;
        cand.push(yr);
      }
      // evenly thin a list of candidate years down to at most `maxN`
      const thin = (list, maxN) => { if (list.length <= maxN) return list; const out = []; for (let k = 0; k < maxN; k++) out.push(list[Math.round(k * (list.length - 1) / (maxN - 1))]); return [...new Set(out)]; };
      const desk = thin(cand.filter((y) => y % stepAll === 0), 7);
      const mob = thin(cand.filter((y) => y % stepNarrow === 0), 4);
      const years = [...new Set(desk.concat(mob))].sort((a, b) => a - b);
      for (const yr of years) {
        const x = X(yr), d = desk.includes(yr), m = mob.includes(yr);
        const cls = d && m ? "" : d ? " ah-tick-wide-only" : " ah-tick-narrow-only";
        svg += '<line class="ah-tick' + cls + '" x1="' + f(x) + '" y1="' + (H - B) + '" x2="' + f(x) + '" y2="' + (H - B + 4) + '"/>';
        svg += '<text class="ah-year' + cls.replace(/tick/g, "year") + '" text-anchor="middle" x="' + f(x) + '" y="' + (H - 8) + '">' + yr + "</text>";
      }
    }
    svg += '<text class="ah-year" x="' + L + '" y="' + (H - 8) + '">' + ahYear(h.series[0][0]) + "</text>";
    svg += '<text class="ah-year" text-anchor="end" x="' + (W - R) + '" y="' + (H - 8) + '">' + ahYear(cur.date || h.series[h.series.length - 1][0]) + "</text>";
    return svg + "</svg>";
  }

  function renderValuationRead(v, hist) {
    if (!v || !Array.isArray(v.anchors)) return "";
    const cls = (l) => (l && l.indexOf("便宜") >= 0 ? "ok" : l && l.indexOf("贵") >= 0 ? (l === "偏贵" ? "warn" : "mid") : "ok2");
    const H = {};
    if (hist && Array.isArray(hist.anchors)) {
      for (const a of hist.anchors) H[a.id] = a;
      window.__ahPostStart = hist.post_start || "2022-01";
    }
    let html = '<section class="panel valuation-read-panel"><h2>估值判断（无价值线）</h2>';
    html += '<div class="verdict-box"><div class="verdict-label">当前读数</div><p><b>' + escapeText(v.label || "-") + "</b>　" + escapeText(v.summary || "") + "</p></div>";
    if (v.why_no_value_line) html += '<p class="fund-sub">' + escapeText(v.why_no_value_line) + "</p>";
    html += '<div class="ah-legend"><span><i class="ah-k ah-k-line"></i>历史走势</span><span><i class="ah-k ah-k-med"></i>全史中位</span><span><i class="ah-k ah-k-med2"></i>2022年以来中位</span><span><i class="ah-k ah-k-cur"></i>现值</span><span><i class="ah-k ah-k-post"></i>2022年以来区间</span></div>';
    html += '<div class="ah-rows">';
    for (const a of v.anchors) {
      const h = H[a.id];
      const label = a.label || "";
      html += '<div class="ah-row"><div class="ah-text">';
      html += '<div class="ah-head"><span class="ah-name">' + escapeText(a.name) + '</span><span class="chip chip-' + cls(label) + ' ah-tag">' + escapeText(label) + "</span></div>";
      if (h && h.stats) {
        const s = h.stats;
        html += '<div class="ah-now"><span class="ah-val">' + escapeText(ahFmt(a.id, h.current.value)) + '</span><span class="ah-unit">' + escapeText(h.unit || "") + "</span></div>";
        html += '<div class="ah-pct">全史 <b>' + s.pct_full + '</b> 分位 · 2022年以来 <b>' + s.pct_post2022 + "</b> 分位 · 全史中位 " + escapeText(ahFmt(a.id, s.full_median)) + " · 2022年以来中位 " + escapeText(ahFmt(a.id, s.post2022_median)) + "</div>";
      } else {
        html += '<div class="ah-now"><span class="ah-val">' + escapeText(a.value || "") + "</span></div>";
      }
      html += '<p class="ah-explain">' + escapeText(a.explain || a.note || "") + "</p>";
      html += "</div>";
      if (h && h.series && h.series.length > 2) {
        h.cycles = a.id === "price_aisc" ? hist.aisc_cycles : null;
        html += '<div class="ah-chart">' + renderAnchorChart(h) + '<div class="ah-src">' + escapeText(h.source || "") + (a.id === "price_aisc" && h.cycles ? "；蓝色横带 = 全史 P25–P75（" + h.cycles.p25.toFixed(2) + "–" + h.cycles.p75.toFixed(2) + " 倍）" : "") + "（" + escapeText(h.series[0][0]) + " 至 " + escapeText(h.stats.end) + "）</div></div>";
      }
      html += "</div>";
    }
    html += "</div>";
    if (v.reading_rule) html += '<div class="val-rails-src">读数规则：' + escapeText(v.reading_rule) + "</div>";
    if (Array.isArray(v.zone_map)) {
      html += '<table class="val-rails-table"><thead><tr><th>价格区</th><th>读数</th><th>依据</th></tr></thead><tbody>';
      for (const z of v.zone_map) {
        html += "<tr><td>" + escapeText(z.range) + "</td><td>" + escapeText(z.label) + "</td><td>" + escapeText(z.note || "") + "</td></tr>";
      }
      html += "</tbody></table>";
    }
    if (v.b_rationale) html += '<div class="val-rails-src">操作位 B：' + escapeText(v.b_rationale) + "</div>";
    if (v.as_of) html += '<div class="fundamentals-foot">读数截至 ' + escapeText(fmtTime(v.as_of)) + "（月度/季度历史自算，口径见各图下方来源；现值为最新现货）</div>";
    return html + "</section>";
  }

  function renderPbocPanel(m) {
    const ps = m && m.pboc_series;
    if (!ps || !ps.stats) return "";
    const st = ps.stats;
    const f1 = (v, d) => (v == null ? "-" : Number(v).toFixed(d == null ? 1 : d));
    const months = (ps.monthly || []).filter((r) => r.month >= "2022-03");
    // compact SVG bar chart of the whole series since 2022-03 (Russia reserve freeze)
    const W = 760, H = 210, L = 34, R = 8, T = 16, B = 40;
    const n = months.length;
    const maxv = Math.max.apply(null, months.map((r) => r.tonnes_added).concat([1]));
    const top = Math.ceil(maxv / 10) * 10;
    const bw = (W - L - R) / n;
    const Y = (v) => T + (1 - v / top) * (H - T - B);
    const yearFirst = {};
    months.forEach((r, k) => { const y = r.month.slice(0, 4); if (!(y in yearFirst)) yearFirst[y] = k; });
    let bars = '<svg class="pboc-svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="中国央行月度购金，2022-03 起">';
    for (let g = 0; g <= top; g += 10) {
      bars += '<line class="pboc-grid" x1="' + L + '" y1="' + Y(g).toFixed(1) + '" x2="' + (W - R) + '" y2="' + Y(g).toFixed(1) + '"/>' +
        '<text class="pboc-axis" text-anchor="end" x="' + (L - 4) + '" y="' + (Y(g) + 4).toFixed(1) + '">' + g + "</text>";
    }
    months.forEach((r, k) => {
      const x = L + k * bw, y = Y(r.tonnes_added), h = Y(0) - y;
      if (r.tonnes_added > 0) bars += '<rect class="pboc-rect" x="' + (x + bw * 0.15).toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + (bw * 0.7).toFixed(1) + '" height="' + Math.max(1, h).toFixed(1) + '"><title>' + escapeText(r.month + "：+" + f1(r.tonnes_added) + " 吨") + "</title></rect>";
      else bars += '<rect class="pboc-zero" x="' + (x + bw * 0.3).toFixed(1) + '" y="' + (Y(0) - 1.5).toFixed(1) + '" width="' + (bw * 0.4).toFixed(1) + '" height="3"><title>' + escapeText(r.month + "：0 吨") + "</title></rect>";
      if (r.month.slice(5) === "01") bars += '<line class="pboc-yearline" x1="' + x.toFixed(1) + '" y1="' + T + '" x2="' + x.toFixed(1) + '" y2="' + (Y(0) + 4).toFixed(1) + '"/>';
      if (k === 0 || r.month.slice(5) === "01") bars += '<text class="pboc-ylabel" text-anchor="' + (k === 0 ? "start" : "middle") + '" x="' + (k === 0 ? x : x).toFixed(1) + '" y="' + (H - B + 18) + '">' + r.month.slice(0, 4) + "</text>";
    });
    bars += '<text class="pboc-axis" x="' + L + '" y="' + (T - 5) + '">吨</text>';
    bars += "</svg>";
    // full table
    let tbl = '<details class="pboc-details"><summary>逐月明细表（' + months[0].month + " 至 " + months[n - 1].month + "，共 " + n + " 个月）</summary>";
    tbl += '<div class="pboc-tblwrap"><table class="val-rails-table pboc-table"><thead><tr><th>月份</th><th>增持（吨）</th><th>月末持仓（吨）</th></tr></thead><tbody>';
    for (const r of months) {
      tbl += "<tr" + (r.tonnes_added === 0 ? ' class="pboc-row-zero"' : "") + "><td>" + escapeText(r.month) + "</td><td>" + (r.tonnes_added > 0 ? "+" : "") + f1(r.tonnes_added) + "</td><td>" + (r.holdings_t == null ? "-" : Number(r.holdings_t).toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })) + "</td></tr>";
    }
    tbl += "</tbody></table></div></details>";
    bars = bars + tbl;
    const pr = ps.peers_reported || {};
    const y = pr.ytd_reported_t || {};
    const r1 = st.run_2022_11_to_2024_04 || {};
    const cur = st.current_run_since_2024_11 || {};
    const sf = st.since_freeze_2022_03 || {};
    const cells = [
      ["最新月（" + st.latest_month + "）", f1(st.latest_added_t) + " 吨", "上月 " + f1(st.prior_month_added_t) + " 吨"],
      ["连续增持", st.streak_months + " 个月", "2024-11 起，此前 2024-05 至 10 暂停 6 个月"],
      ["官方持仓", f1(st.holdings_t, 0) + " 吨", "今年累计 +" + f1(st.ytd_2026_t, 0) + " 吨"],
      ["近 6 个月月均", f1(st.avg_last6_t) + " 吨", "2025 年月均 " + f1(st.avg_2025_t) + " 吨"],
      ["2022-11 至 2024-04", f1(r1.avg_t) + " 吨/月", r1.months + " 个月共 " + f1(r1.total_t, 0) + " 吨；单月最高 32.0（2022-11）"],
      ["本轮自 2024-11", f1(cur.avg_t) + " 吨/月", cur.months + " 个月共 " + f1(cur.total_t, 0) + " 吨"],
      ["2022-03 冻结后至今", "+" + f1(sf.total_t, 0) + " 吨", "共 " + sf.months + " 个月，月均 " + f1(sf.avg_t) + " 吨；两段 0 增持：2022-03 至 10 月、2024-05 至 10 月"],
      ["WGC 已披露口径（截至 10 月）", "波兰 " + (y.Poland || "-") + "t / 中国 " + (y.China || "-") + "t", "11 月中国 +" + f1(st.latest_added_t) + " → 累计 " + f1(st.ytd_2026_t, 0) + "t；波兰 11 月未出"],
    ];
    let grid = '<div class="fundamentals-grid">';
    for (const [l, v, n] of cells) {
      grid += '<div class="fund-cell"><div class="fund-label">' + escapeText(l) + '</div><div class="fund-value">' + escapeText(v) + '<div class="fund-sub">' + escapeText(n) + "</div></div></div>";
    }
    grid += "</div>";
    const ur = ps.unreported_estimates || {};
    let un = "";
    if (Array.isArray(ur.items)) {
      un = '<div class="fund-sub"><b>未披露买盘（' + escapeText(ur.label || "估计值") + "）：</b>";
      un += ur.items.slice(0, 4).map((i) => escapeText(i.who + "：" + i.what)).join("；") + "。" + escapeText(ur.caveat || "") + "</div>";
    }
    return '<section class="panel fundamentals-panel crypto-metrics-panel"><h2>中国央行购金（PBoC/SAFE 月度）</h2>' + grid +
      '<div class="pboc-chart">' + bars + "</div>" + un +
      '<div class="fundamentals-foot">数据 ' + escapeText(ps.source || "") + " · 每月 7 日前后发布上月末 · 美股/开盘前轮自动刷新（每月一次）· 吨数＝持仓盎司变化换算</div></section>";
  }

  function renderGoldMetrics(m) {
    if (!m || !m.spot) return "";
    const f1 = (v, d) => (v == null || Number.isNaN(Number(v)) ? "-" : Number(v).toFixed(d == null ? 2 : d));
    const sub = (main, note) => escapeText(main) + (note ? '<div class="fund-sub">' + escapeText(note) + "</div>" : "");
    const mm = m.manual || {};
    const cb = mm.central_bank || {};
    const pb = mm.pboc || {};
    const et = mm.etf || {};
    const ai = mm.aisc || {};
    const dv = m.derived || {};
    const ref = dv.gold_to_m2_ref || {};
    const gld = m.gld || {};
    const cells = [
      ["10年期实际利率", sub(f1(m.real_10y && m.real_10y.pct) + "%", "TIPS · " + ((m.real_10y && m.real_10y.as_of) || ""))],
      ["10年期名义/盈亏平衡", sub(f1(m.nominal_10y && m.nominal_10y.pct) + "%", "盈亏平衡通胀 " + f1(m.breakeven_10y_pct) + "%")],
      ["美元指数 DXY", f1(m.dxy && m.dxy.price)],
      ["布伦特原油", "$" + f1(m.brent && m.brent.price)],
      ["GLD 等价", sub("$" + f1(gld.price), gld.per_oz != null ? "每股≈" + f1(gld.per_oz, 4) + " 盎司" : "")],
      ["央行购金", sub(f1(cb.q3_2026_t, 0) + " 吨（Q3）", "今年累计 " + f1(cb.ytd_2026_t, 0) + " 吨 · 五年季均 " + f1(cb.five_yr_q_avg_t, 0))],
      ["中国央行", sub(f1(pb.holdings_t, 0) + " 吨", "连续 " + (pb.streak_months || "-") + " 个月增持 · " + (pb.latest_month || "") + " +" + f1(pb.latest_added_t, 1) + " 吨")],
      ["全球黄金 ETF", sub(f1(et.global_holdings_t, 0) + " 吨", "11月流出 $" + f1(Math.abs(et.nov_2026_flow_busd || 0), 1) + "B · 年内 +" + f1(et.ytd_change_t, 0) + " 吨")],
      ["COMEX 净多", sub(f1(mm.comex_net_long_t && mm.comex_net_long_t.value, 0) + " 吨", (mm.comex_net_long_t && mm.comex_net_long_t.as_of) || "")],
      ["矿企成本 AISC", sub("$" + f1(ai.median_q3_2026, 0) + "（Q3 中位数）", "行业均值 Q2 $" + f1(ai.industry_avg_q2_2026, 0) + " 为纪录")],
      ["金价/M2", sub(f1(dv.gold_to_m2, 3), "2000年来中位 " + f1(ref.median_2000_2026, 3) + " · 2011顶 " + f1(ref.peak_2011_09, 3))],
      ["地上黄金市值", sub("$" + f1(dv.gold_stock_mcap_usd_tn, 1) + "万亿", "占全球债务 " + f1(dv.share_of_global_debt_pct, 1) + "%")],
      ["官方储备中黄金占比", sub("26.5%（IMF 2026Q3）", "2010年约12.7% · 占比上升＝官方需求旺盛（2022年俄罗斯储备冻结后尤甚），非贵/便宜判断")],
    ];
    let grid = '<div class="fundamentals-grid">';
    for (const [label, valueHtml] of cells) {
      grid += '<div class="fund-cell"><div class="fund-label">' + escapeText(label) + '</div><div class="fund-value">' + valueHtml + "</div></div>";
    }
    grid += "</div>";
    const foot =
      '<div class="fundamentals-foot">刷新 ' + escapeText(fmtTime(m.generated_at)) +
      " · 利率/美元/GLD 随美股盯盘顺带更新；央行、ETF、成本为月/季度人工更新（" + escapeText(String(mm.as_of || "")) + "）· 来源 FRED、Yahoo、WGC、PBoC</div>";
    return '<section class="panel fundamentals-panel crypto-metrics-panel"><h2>黄金驱动指标</h2>' + grid + foot + "</section>";
  }

  function fmtTargetDisplay(t) {
    const ticker = t.ticker;
    if (t.watch_mode === "short_monitor") {
      const ss = t.short_summary || t.short_metrics_summary || null;
      const dash = (v, fmt) => (v == null ? "-" : fmt(v));
      if (!ss) return "-";
      const lines = [
        "mNAV " + dash(ss.mnav, (x) => Number(x).toFixed(2) + "x"),
        "STRC " + dash(ss.strc_price, (x) => "$" + Number(x).toFixed(1)),
        "股息 " + dash(ss.strc_rate_pct, (x) => Number(x).toFixed(2) + "%"),
        "借券 " + dash(ss.borrow_fee_pct, (x) => Number(x).toFixed(2) + "%"),
      ];
      return '<div class="target-ab">' + lines.map((x) => '<div class="target-line">' + escapeText(x) + "</div>").join("") + "</div>";
    }
    if (t.no_value_line) {
      return (
        '<div class="target-ab">' +
        '<div class="target-line"><span class="ab-tag">A</span> -</div>' +
        '<div class="target-line"><span class="ab-tag">B</span> ' + fmtMoney(t.target_b, ticker) + "</div>" +
        (t.valuation_label ? '<div class="target-line">估值：' + escapeText(t.valuation_label) + "</div>" : "") +
        "</div>"
      );
    }
    if (t.dual_target && t.target_a != null && t.target_b != null) {
      // two lines so homepage cards stay narrow
      return (
        '<div class="target-ab">' +
        '<div class="target-line"><span class="ab-tag">A</span> ' +
        fmtMoney(t.target_a, ticker) +
        "</div>" +
        '<div class="target-line"><span class="ab-tag">B</span> ' +
        fmtMoney(t.target_b, ticker) +
        "</div></div>"
      );
    }
    const single = t.target_buy != null ? t.target_buy : t.target_a != null ? t.target_a : t.target_b;
    return fmtMoney(single, ticker);
  }

  function targetBlockClass(t) {
    // ≤A 绿底；仅 ≤B 绿边；单轨触及时绿底
    if (t.below_a) return " below-a";
    if (t.below_b) return " below-b";
    if (t.below_target) return " below-a";
    return "";
  }

  function fmtTime(iso) {
    if (!iso) return "";
    try {
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return iso;
      return (
        d.toLocaleString("zh-CN", {
          timeZone: "America/Los_Angeles",
          year: "numeric",
          month: "numeric",
          day: "numeric",
          hour: "2-digit",
          minute: "2-digit",
          hour12: false,
        }) + " PT"
      );
    } catch {
      return iso;
    }
  }

  function fmtDateTimeShort(iso) {
    if (!iso) return "—";
    try {
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return iso;
      return (
        d.toLocaleString("zh-CN", {
          timeZone: "America/Los_Angeles",
          month: "numeric",
          day: "numeric",
          hour: "2-digit",
          minute: "2-digit",
          hour12: false,
        }) + " PT"
      );
    } catch {
      return iso;
    }
  }

  async function api(path) {
    const res = await fetch(path, { cache: "no-store" });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.error || res.statusText || "请求失败");
    }
    return res.json();
  }

  function setActiveNav(route) {
    document.querySelectorAll(".nav-link").forEach((a) => {
      a.classList.toggle("active", a.dataset.route === route);
    });
  }

  function route() {
    const hash = location.hash.replace(/^#/, "") || "/";
    const parts = hash.split("/").filter(Boolean);
    if (!parts.length) return { name: "home" };
    if (parts[0] === "ticker" && parts[1]) return { name: "ticker", sym: parts[1].toUpperCase() };
    if (parts[0] === "logs") return { name: "logs", id: parts[1] || null };
    return { name: "home" };
  }

  async function render() {
    const r = route();
    main.innerHTML = '<div class="loading">加载中…</div>';
    try {
      if (r.name === "home") {
        setActiveNav("home");
        await renderHome();
      } else if (r.name === "ticker") {
        setActiveNav("home");
        await renderTicker(r.sym);
      } else if (r.name === "logs") {
        setActiveNav("logs");
        await renderLogs(r.id);
      }
    } catch (e) {
      main.innerHTML = '<div class="error">加载失败：' + escapeText(e.message) + "</div>";
    }
  }

  function escapeText(s) {
    const d = document.createElement("div");
    d.textContent = s == null ? "" : String(s);
    return d.innerHTML;
  }

  function bindCardDrag(grid) {
    let dragEl = null;
    let didDrag = false;

    grid.querySelectorAll(".ticker-card").forEach((card) => {
      card.setAttribute("draggable", "true");

      card.addEventListener("dragstart", (e) => {
        dragEl = card;
        didDrag = false;
        card.classList.add("dragging");
        grid.classList.add("reordering");
        try {
          e.dataTransfer.effectAllowed = "move";
          e.dataTransfer.setData("text/plain", card.dataset.ticker || "");
        } catch {
          /* ignore */
        }
      });

      card.addEventListener("dragend", () => {
        card.classList.remove("dragging");
        grid.classList.remove("reordering");
        grid.querySelectorAll(".drag-over").forEach((el) => el.classList.remove("drag-over"));
        if (didDrag) {
          const order = [...grid.querySelectorAll(".ticker-card")].map((el) => el.dataset.ticker);
          saveOrder(order);
        }
        // prevent accidental navigation after a drag
        if (didDrag) {
          const block = (ev) => {
            ev.preventDefault();
            card.removeEventListener("click", block, true);
          };
          card.addEventListener("click", block, true);
          setTimeout(() => card.removeEventListener("click", block, true), 0);
        }
        dragEl = null;
        didDrag = false;
      });

      card.addEventListener("dragover", (e) => {
        e.preventDefault();
        if (!dragEl || dragEl === card) return;
        didDrag = true;
        const rect = card.getBoundingClientRect();
        const before = e.clientY < rect.top + rect.height / 2;
        card.classList.add("drag-over");
        if (before) {
          grid.insertBefore(dragEl, card);
        } else {
          grid.insertBefore(dragEl, card.nextSibling);
        }
      });

      card.addEventListener("dragleave", () => {
        card.classList.remove("drag-over");
      });

      card.addEventListener("drop", (e) => {
        e.preventDefault();
        card.classList.remove("drag-over");
        didDrag = true;
      });
    });
  }


  function logoHtml(t, cls) {
    const url = t && t.logo_url;
    const sym = (t && t.ticker) || "";
    const initials = String(sym)
      .replace(/\.[A-Z]{2}$/i, "")
      .replace(/[^A-Za-z0-9]/g, "")
      .slice(0, 2)
      .toUpperCase() || "?";
    const fallback =
      '<span class="ticker-logo fallback' + (cls ? " " + cls : "") + '" aria-hidden="true">' +
      escapeText(initials) +
      "</span>";
    if (!url) return fallback;
    return (
      '<img class="ticker-logo' +
      (cls ? " " + cls : "") +
      '" src="' +
      escapeText(url) +
      '" alt="" loading="lazy" decoding="async" onerror="this.classList.add(\'broken\');this.replaceWith(Object.assign(document.createElement(\'span\'),{className:\'ticker-logo fallback' + (cls ? " " + cls : "") + '\',textContent:\'' +
      escapeText(initials).replace(/'/g, "") +
      '\'}))" />'
    );
  }

  /* 今日总结 lead: keep only the time, drop session labels
     ("港股 A 股开盘 · HK/A OPEN、KR 盘中 · 过去 24 小时："), and show the
     summary as short separate lines for phones. */
  const SESSION_KW = /(开盘|收盘|盘中|午盘|午休|收市|已收|盘前|盘后|休市|OPEN|CLOSE|亚盘|美股|韩股|港股|A ?股)/i;
  function splitDailyLead(md) {
    const lines = String(md || "").replace(/\r\n/g, "\n").split("\n");
    let i = 0;
    while (i < lines.length && (!lines[i].trim() || /^#\s/.test(lines[i]))) i++;
    if (i >= lines.length || !/^>/.test(lines[i])) return null;
    const buf = [];
    while (i < lines.length && /^>/.test(lines[i])) {
      buf.push(lines[i].replace(/^>\s?/, ""));
      i++;
    }
    let text = buf.join("\n").trim();
    if (/^\*\*[\s\S]*\*\*$/.test(text) && text.indexOf("**", 2) === text.length - 2) {
      text = text.slice(2, -2).trim();
    }
    let time = "";
    const tm = /^(?:\*\*)?(\d{1,2}\/\d{1,2}\s+\d{1,2}:\d{2}\s*(?:PT|PDT|PST)?)(?:\*\*)?\s*(?:[·•|—–\-]\s*)?/.exec(text);
    if (tm) {
      time = tm[1].trim();
      text = text.slice(tm[0].length);
    }
    // Drop leading short session-label segments, then a leading "过去 xx：" label.
    const segs = text.split(/\s*·\s*/);
    while (
      segs.length > 1 &&
      segs[0].length <= 45 &&
      !/^过去/.test(segs[0]) &&
      (!/[，；。：:]/.test(segs[0]) || SESSION_KW.test(segs[0]))
    ) {
      segs.shift();
    }
    text = segs.join(" · ").replace(/^过去[^：:\n]{0,24}[：:]\s*/, "");
    const items = text
      .split(/\n+|；|;\s|。(?=\S)/)
      .map((x) => {
        let y = x.replace(/^\s*[-–•]\s+/, "").replace(/[；;。\s]+$/, "").trim();
        if ((y.match(/\*\*/g) || []).length % 2) y = y.replace(/\*\*/g, "");
        return y;
      })
      .filter(Boolean);
    return { time, items, rest: lines.slice(i).join("\n") };
  }

  function renderDailySummary(md) {
    const lead = splitDailyLead(md);
    if (!lead || (!lead.time && !lead.items.length)) return renderMarkdown(md);
    const inl = window.renderInline || escapeText;
    let h = '<div class="daily-lead">';
    if (lead.time) h += '<div class="lead-time">' + escapeText(lead.time) + "</div>";
    if (lead.items.length) {
      h += '<ul class="lead-list">' + lead.items.map((x) => "<li>" + inl(x) + "</li>").join("") + "</ul>";
    }
    h += "</div>";
    return h + renderMarkdown(lead.rest);
  }

  /* Collapsible homepage monitor panel (AI 泡沫 / 韩股杠杆). */
  function monitorPanel(cls, aria, title, phase, oneLine, bodyHtml) {
    return (
      '<details class="pc-strip pc-collapsible ' + cls + '" aria-label="' + escapeText(aria) + '">' +
      '<summary class="pc-sum">' +
      '<span class="pc-sum-top"><span class="pc-sum-title">' + escapeText(title) + "</span>" +
      (phase ? '<span class="pc-phase">' + escapeText(phase) + "</span>" : "") +
      '<span class="pc-chev" aria-hidden="true"></span></span>' +
      (oneLine ? '<span class="pc-sum-line">' + escapeText(oneLine) + "</span>" : "") +
      "</summary>" +
      '<div class="pc-body">' + bodyHtml + "</div></details>"
    );
  }

  async function renderHome() {
    const data = await api("/api/overview");
    if (genAt) genAt.textContent = "更新于 " + fmtTime(data.generated_at);

    let html = "";
    const summary = data.daily_summary;
    if (summary && summary.present && summary.markdown) {
      html +=
        '<section class="attr-strip summary-strip" aria-label="今日总结">' +
        "<h2>今日总结 · " +
        escapeText(summary.date) +
        "</h2>" +
        '<div class="md-body">' +
        renderDailySummary(summary.markdown) +
        "</div></section>";
    }

    const bub = data.ai_bubble;
    if (bub && bub.present) {
      const sev = bub.severity || "watch";
      const phase = bub.phase_zh || bub.verdict_label || "";
      let bullets = "";
      if (Array.isArray(bub.bullets) && bub.bullets.length) {
        bullets =
          '<ul class="pc-bullets">' +
          bub.bullets
            .map((b) => "<li>" + escapeText(String(b)) + "</li>")
            .join("") +
          "</ul>";
      }
      let metrics = "";
      if (Array.isArray(bub.display_metrics) && bub.display_metrics.length) {
        metrics =
          '<div class="pc-metrics">' +
          bub.display_metrics
            .map((m) => {
              const hint = m.hint_zh
                ? '<div class="pc-m-hint">' + escapeText(m.hint_zh) + "</div>"
                : "";
              return (
                '<div class="pc-m">' +
                '<div class="pc-m-label">' +
                escapeText(m.label_zh || "") +
                "</div>" +
                '<div class="pc-m-val">' +
                escapeText(m.value || "") +
                "</div>" +
                hint +
                "</div>"
              );
            })
            .join("") +
          "</div>";
      }
      const src = bub.source_url
        ? ' · <a class="pc-src" href="' +
          escapeText(bub.source_url) +
          '" target="_blank" rel="noopener">来源</a>'
        : "";
      const issue =
        bub.issue_number != null
          ? "Issue " + escapeText(String(bub.issue_number))
          : "";
      const bubTitle = escapeText(bub.title_zh || "AI 泡沫监测");
      const bubTitleHtml = bub.source_url
        ? '<a class="pc-title-link" href="' +
          escapeText(bub.source_url) +
          '" target="_blank" rel="noopener">' +
          bubTitle +
          "</a>"
        : bubTitle;
      html += monitorPanel(
        "bubble-strip sev-" + sev,
        "AI泡沫监测",
        bub.title_zh || "AI 泡沫监测",
        phase,
        bub.summary_zh || "",
        '<p class="pc-summary">' +
          escapeText(bub.summary_zh || "") +
          "</p>" +
          metrics +
          bullets +
          '<div class="pc-meta">' +
          (issue ? issue + " · " : "") +
          (bub.source_as_of
            ? "对方 as_of " + escapeText(String(bub.source_as_of)) + " · "
            : "") +
          (bub.as_of ? "我方更新 " + escapeText(fmtTime(bub.as_of)) : "") +
          src +
          "</div>"
      );
    }


    const kim = data.kimpremium;
    if (kim && kim.present) {
      const sev = kim.severity || "watch";
      const phase = kim.phase_zh || kim.verdict_label || "";
      let bullets = "";
      if (Array.isArray(kim.bullets) && kim.bullets.length) {
        bullets =
          '<ul class="pc-bullets">' +
          kim.bullets
            .map((b) => "<li>" + escapeText(String(b)) + "</li>")
            .join("") +
          "</ul>";
      }
      let metrics = "";
      if (Array.isArray(kim.display_metrics) && kim.display_metrics.length) {
        metrics =
          '<div class="pc-metrics">' +
          kim.display_metrics
            .map((m) => {
              const hint = m.hint_zh
                ? '<div class="pc-m-hint">' + escapeText(m.hint_zh) + "</div>"
                : "";
              return (
                '<div class="pc-m">' +
                '<div class="pc-m-label">' +
                escapeText(m.label_zh || "") +
                "</div>" +
                '<div class="pc-m-val">' +
                escapeText(m.value || "") +
                "</div>" +
                hint +
                "</div>"
              );
            })
            .join("") +
          "</div>";
      }
      const src = kim.source_url
        ? ' · <a class="pc-src" href="' +
          escapeText(kim.source_url) +
          '" target="_blank" rel="noopener">来源</a>'
        : "";
      const kimTitle = escapeText(kim.title_zh || "韩股杠杆监控");
      const kimTitleHtml = kim.source_url
        ? '<a class="pc-title-link" href="' +
          escapeText(kim.source_url) +
          '" target="_blank" rel="noopener">' +
          kimTitle +
          "</a>"
        : kimTitle;
      html += monitorPanel(
        "kim-strip sev-" + sev,
        "韩股杠杆监控",
        kim.title_zh || "韩股杠杆监控",
        phase,
        kim.summary_zh || "",
        '<p class="pc-summary">' +
          escapeText(kim.summary_zh || "") +
          "</p>" +
          metrics +
          bullets +
          '<div class="pc-meta">' +
          (kim.source_as_of
            ? "对方 asof " + escapeText(String(kim.source_as_of)) + " · "
            : "") +
          (kim.source_generated
            ? "生成 " + escapeText(String(kim.source_generated)) + " BJ · "
            : "") +
          (kim.as_of ? "我方更新 " + escapeText(fmtTime(kim.as_of)) : "") +
          src +
          "</div>"
      );
    }


    html +=
      '<div class="section-head"><h1>观察列表</h1><span class="meta">' +
      data.count +
      ' 个标的 · <span class="drag-hint">可拖动卡片排序</span></span></div>';

    if (!data.tickers.length) {
      html += '<div class="empty">暂无观察标的。请在 /workspace/invest/watchlist/ 添加 JSON。</div>';
      main.innerHTML = html;
      return;
    }

    const tickers = sortTickers(data.tickers);

    html += '<div class="ticker-grid">';
    for (const t of tickers) {
      const hit = !!(t.below_b || t.below_a || t.below_target);
      const hitA = !!t.below_a;
      const verdict = t.latest_verdict || "暂无最新结论";
      const badgeExtra = hitA ? " · 价值区" : hit ? " · 周期买区" : "";
      html +=
        '<a class="ticker-card' +
        (hit ? " hit" : "") +
        '" href="#/ticker/' +
        encodeURIComponent(t.ticker) +
        '" data-link draggable="true" data-ticker="' +
        escapeText(t.ticker) +
        '">' +
        '<div class="card-top">' +
        '<div class="sym-row">' +
        logoHtml(t, "sm") +
        '<div class="sym-text sym-inline"><span class="sym">' +
        escapeText(t.ticker) +
        '</span><span class="sym-name">' +
        escapeText(t.name || "") +
        "</span></div></div>" +
        '<span class="badge ' +
        escapeText(String(t.status || "watch").toLowerCase()) +
        (hit ? " hit-badge" : "") +
        '">' +
        escapeText(t.status_label || t.status || "观察中") +
        badgeExtra +
        "</span></div>" +
        '<div class="price-row">' +
        '<div class="price-block">' +
        '<div class="price-label"><span>最新价</span>' + fmtDayChange(t) + "</div>" +
        '<div class="price">' +
        fmtMoney(t.last_price, t.ticker) +
        "</div></div>" +
        '<div class="target-block' +
        targetBlockClass(t) +
        '">' +
        '<div class="target-label">' +
        (t.watch_mode === "short_monitor" ? "做空监控" : "目标价") +
        "</div>" +
        '<div class="target-value">' +
        fmtTargetDisplay(t) +
        "</div></div>" +
        "</div>" +
        '<div class="summary">' +
        escapeText(verdict) +
        "</div>" +
        "</a>";
    }
    html += "</div>";
    main.innerHTML = html;
    const grid = main.querySelector(".ticker-grid");
    if (grid) bindCardDrag(grid);
  }


  function renderValuationRails(data) {
    const ticker = data.ticker;
    const a = data.target_a;
    const b = data.target_b;
    const dual = !!data.dual_target;
    const lo = data.street_pt_low;
    const hi = data.street_pt_high;
    const avg = data.street_pt_avg;
    const src = data.street_pt_source;
    const hasStreet = lo != null || hi != null || avg != null;
    if (data.watch_mode === "short_monitor") {
      if (!hasStreet) return "";
      return (
        '<div class="val-rails" aria-label="街目标（参考）">' +
        '<div class="val-rails-title">街目标（仅参考，非买入线；做空监控模式无 A/B）</div>' +
        '<table class="val-rails-table"><thead><tr><th>华尔街目标（街低–街高）</th></tr></thead><tbody><tr>' +
        '<td class="rail-street">' + (lo != null && hi != null
          ? fmtMoney(lo, ticker) + " – " + fmtMoney(hi, ticker) + (avg != null ? "（均 " + fmtMoney(avg, ticker) + "）" : "")
          : "—") + "</td></tr></tbody></table>" +
        (src ? '<div class="val-rails-src">街目标来源：' + escapeText(src) + "</div>" : "") +
        "</div>"
      );
    }
    if (a == null && b == null && !hasStreet) return "";
    if (data.no_value_line) {
      const vr = data.valuation_read || {};
      const sc = lo != null && hi != null
        ? fmtMoney(lo, ticker) + " – " + fmtMoney(hi, ticker) + (avg != null ? "（均 " + fmtMoney(avg, ticker) + "）" : "")
        : "—";
      return (
        '<div class="val-rails" aria-label="估值对照">' +
        '<div class="val-rails-title">估值对照（无价值线：黄金不产生现金流，不设 A）</div>' +
        '<table class="val-rails-table"><thead><tr><th>估值判断</th><th>价值线 A</th><th>操作位 B（回撤线）</th><th>华尔街目标（街低–街高）</th></tr></thead><tbody><tr>' +
        '<td class="rail-a">' + escapeText(vr.label || "—") + "</td>" +
        '<td class="rail-a">-</td>' +
        '<td class="rail-b">' + (b != null ? fmtMoney(b, ticker) : "-") + "</td>" +
        '<td class="rail-street">' + sc + "</td></tr></tbody></table>" +
        (src ? '<div class="val-rails-src">街目标来源：' + escapeText(src) + "</div>" : "") +
        "</div>"
      );
    }

    let streetCell = "—";
    if (lo != null && hi != null) {
      streetCell = fmtMoney(lo, ticker) + " – " + fmtMoney(hi, ticker);
      if (avg != null) streetCell += "（均 " + fmtMoney(avg, ticker) + "）";
    } else if (avg != null) {
      streetCell = "均 " + fmtMoney(avg, ticker);
    } else if (lo != null) {
      streetCell = "低 " + fmtMoney(lo, ticker);
    } else if (hi != null) {
      streetCell = "高 " + fmtMoney(hi, ticker);
    }

    const aCell = a != null ? fmtMoney(a, ticker) : "—";
    const bCell = dual && b != null ? fmtMoney(b, ticker) : "-";

    return (
      '<div class="val-rails" aria-label="估值对照">' +
      '<div class="val-rails-title">估值对照</div>' +
      '<table class="val-rails-table"><thead><tr>' +
      "<th>独立价值 A</th><th>动量/周期 B</th><th>华尔街目标（街低–街高）</th>" +
      "</tr></thead><tbody><tr>" +
      '<td class="rail-a">' + aCell + "</td>" +
      '<td class="rail-b">' + bCell + "</td>" +
      '<td class="rail-street">' + streetCell + "</td>" +
      "</tr></tbody></table>" +
      (src
        ? '<div class="val-rails-src">街目标来源：' + escapeText(src) + "</div>"
        : "") +
      "</div>"
    );
  }

  async function renderTicker(sym) {
    const data = await api("/api/ticker/" + encodeURIComponent(sym));
    const tLike = {
      ticker: data.ticker,
      target_a: data.target_a,
      target_b: data.target_b,
      target_buy: data.target_buy,
      dual_target: data.dual_target,
      no_value_line: data.no_value_line,
      valuation_label: (data.valuation_read || {}).label,
      below_a: data.below_a,
      below_b: data.below_b,
      below_target: data.below_target,
      watch_mode: data.watch_mode,
      short_summary: data.short_metrics
        ? {
            mnav: (data.short_metrics.mnav || {}).strategy_def,
            strc_price: (data.short_metrics.strc || {}).price,
            strc_rate_pct: (data.short_metrics.strc || {}).rate_pct,
            borrow_fee_pct: ((data.short_metrics.short || {}).borrow || {}).fee_pct,
          }
        : null,
    };
    let html =
      '<a class="back" href="#/" data-link>← 返回总览</a>' +
      '<section class="detail-hero">' +
      "<h1>" +
      logoHtml(data, "lg") +
      "<span>" +
      escapeText(data.ticker) +
      '</span><span class="name">' +
      escapeText(data.name || "") +
      '</span><span class="badge ' +
      escapeText(String(data.status || "").toLowerCase()) +
      '">' +
      escapeText(data.status_label || data.status || "") +
      "</span></h1>" +
      '<div class="stats">' +
      '<div class="stat"><div class="label stat-label-chg"><span>最新价</span>' + fmtDayChange(data) + '</div><div class="value">' +
      fmtMoney(data.last_price, data.ticker) +
      "</div></div>" +
      '<div class="stat stat-target' +
      targetBlockClass(tLike).trim() +
      '"><div class="label">' +
      (data.watch_mode === "short_monitor" ? "做空监控" : "目标价") +
      '</div><div class="value">' +
      fmtTargetDisplay(tLike) +
      "</div></div>" +
      "</div>";

    const verdict = data.latest_verdict || "暂无最新结论";
    html +=
      '<div class="verdict-box"><div class="verdict-label">最新结论</div><p>' +
      escapeText(verdict) +
      "</p></div>";
    html += "</section>";

    html += renderFundamentals(data.fundamentals);
    html += renderCryptoMetrics(data.crypto_metrics, data.ticker);
    html += renderShortMetrics(data.short_metrics);
    html += renderMnavHistory(data.mnav_history);
    html += renderValuationRead(data.valuation_read, data.anchor_history);
    html += renderGoldMetrics(data.gold_metrics);
    html += renderPbocPanel(data.gold_metrics);

    html +=
      '<section class="panel"><h2>完整分析</h2>' +
      renderValuationRails(data) +
      (data.has_analysis
        ? '<div class="md-body">' + renderMarkdown(data.analysis_markdown) + "</div>"
        : '<div class="empty">暂无分析文件（analysis/' +
          escapeText(sym) +
          ".md）</div>") +
      "</section>";

    const updates = Array.isArray(data.updates) ? data.updates : [];
    html += '<section class="panel" id="changelog-panel"><h2>更新日志</h2>';
    if (updates.length) {
      html +=
        '<div class="changelog" id="changelog-list" data-page="0" data-page-size="8"></div>' +
        '<div class="changelog-pager" id="changelog-pager"></div>';
    } else {
      html += '<div class="empty">暂无更新记录。</div>';
    }
    html += "</section>";

    main.innerHTML = html;
    if (updates.length) bindChangelogPager(updates);
  }

  function renderChangelogItems(updates) {
    let html = "";
    for (const u of updates) {
      const title = u.title_zh || u.text_zh || "更新";
      const summary = u.text_zh || "";
      const hasDetail = !!(u.has_detail || u.detail_md);
      if (hasDetail) {
        html +=
          '<details class="changelog-item">' +
          '<summary class="changelog-summary-row">' +
          '<time class="changelog-ts">' +
          escapeText(fmtDateTimeShort(u.ts)) +
          "</time>" +
          '<div class="changelog-main">' +
          '<span class="changelog-title">' +
          escapeText(title) +
          "</span>" +
          (summary && summary !== title
            ? '<span class="changelog-summary">' + escapeText(summary) + "</span>"
            : "") +
          "</div>" +
          '<span class="changelog-open-hint">详情</span>' +
          "</summary>" +
          '<div class="changelog-detail md-body">' +
          renderMarkdown(u.detail_md || "") +
          "</div></details>";
      } else {
        html +=
          '<div class="changelog-item flat">' +
          '<time class="changelog-ts">' +
          escapeText(fmtDateTimeShort(u.ts)) +
          "</time>" +
          '<span class="changelog-title">' +
          escapeText(title) +
          "</span>" +
          (summary && summary !== title
            ? '<span class="changelog-summary">' + escapeText(summary) + "</span>"
            : "") +
          "</div>";
      }
    }
    return html;
  }

  function bindChangelogPager(updates) {
    const list = document.getElementById("changelog-list");
    const pager = document.getElementById("changelog-pager");
    if (!list || !pager) return;
    const pageSize = Number(list.dataset.pageSize || 8);
    const totalPages = Math.max(1, Math.ceil(updates.length / pageSize));

    function paint(page) {
      page = Math.max(0, Math.min(totalPages - 1, page));
      list.dataset.page = String(page);
      const start = page * pageSize;
      const slice = updates.slice(start, start + pageSize);
      list.innerHTML = renderChangelogItems(slice);
      if (totalPages <= 1) {
        pager.innerHTML =
          '<span class="pager-meta">共 ' + updates.length + " 条</span>";
        return;
      }
      pager.innerHTML =
        '<button type="button" class="pager-btn" data-dir="-1"' +
        (page === 0 ? " disabled" : "") +
        ">上一页</button>" +
        '<span class="pager-meta">第 ' +
        (page + 1) +
        " / " +
        totalPages +
        " 页 · 共 " +
        updates.length +
        " 条</span>" +
        '<button type="button" class="pager-btn" data-dir="1"' +
        (page >= totalPages - 1 ? " disabled" : "") +
        ">下一页</button>";
      pager.querySelectorAll(".pager-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const dir = Number(btn.getAttribute("data-dir") || 0);
          paint(page + dir);
        });
      });
    }
    paint(0);
  }

  async function renderLogs(openId) {
    const data = await api("/api/logs");
    let html =
      '<div class="section-head"><h1>盯盘日志</h1><span class="meta">按轮询展开 · 最新在前</span></div>';

    if (!data.logs.length) {
      html += '<div class="empty">暂无日志。</div>';
      main.innerHTML = html;
      return;
    }

    html += '<div class="log-list">';
    for (const log of data.logs) {
      const open = openId && openId === log.id ? " open" : "";
      const tickers =
        log.tickers_touched && log.tickers_touched.length
          ? log.tickers_touched.join(" · ")
          : "";
      html +=
        '<details class="log-item"' +
        open +
        ' data-id="' +
        escapeText(log.id) +
        '">' +
        "<summary>" +
        '<span class="log-date">' +
        escapeText(fmtDateTimeShort(log.ts)) +
        "</span>" +
        '<span class="log-title">' +
        escapeText(log.title || "盯盘轮询") +
        "</span>" +
        (log.has_market_summary ? '<span class="log-tag">含大盘归因</span>' : "") +
        (tickers
          ? '<span class="log-tickers">' + escapeText(tickers) + "</span>"
          : "") +
        '<span class="log-preview">' +
        escapeText(log.preview || "") +
        "</span>" +
        "</summary>" +
        '<div class="log-body loading">加载中…</div>' +
        "</details>";
    }
    html += "</div>";
    main.innerHTML = html;

    main.querySelectorAll("details.log-item").forEach((el) => {
      el.addEventListener("toggle", async () => {
        if (!el.open) return;
        const body = el.querySelector(".log-body");
        if (!body || body.dataset.loaded === "1") return;
        const id = el.dataset.id;
        try {
          const detail = await api("/api/logs/entry/" + encodeURIComponent(id));
          body.classList.remove("loading");
          body.innerHTML =
            '<div class="md-body">' + renderMarkdown(detail.markdown || detail.body_zh || "") + "</div>";
          body.dataset.loaded = "1";
          history.replaceState(null, "", "#/logs/" + id);
        } catch (e) {
          body.textContent = "加载失败：" + e.message;
        }
      });
      if (el.open) el.dispatchEvent(new Event("toggle"));
    });
  }

  window.addEventListener("hashchange", render);
  refreshBtn.addEventListener("click", render);

  document.body.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-link]");
    if (!a) return;
    const href = a.getAttribute("href");
    if (href && href.startsWith("#")) {
      // let browser handle hash
    }
  });

  render();
})();
