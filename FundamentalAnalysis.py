import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import warnings
warnings.filterwarnings("ignore")

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="EquityLens · Fundamental Analysis",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Theme Constants ───────────────────────────────────────────────────────────
BG       = "#080c14"
BG2      = "#0e1422"
BG3      = "#131929"
BORDER   = "#1c2538"
ACCENT   = "#00d4ff"
ACCENT2  = "#7c3aed"
GREEN    = "#00e5a0"
RED      = "#ff4d6d"
MUTED    = "#4a5568"
TEXT     = "#e2e8f0"
TEXT_DIM = "#8892a4"

PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="JetBrains Mono, monospace", color=TEXT_DIM, size=11),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=BORDER),
)

AXIS_STYLE = dict(gridcolor=BORDER, zeroline=False, showline=False)


def apply_theme(fig):
    """Apply base theme + axis styles to any figure."""
    fig.update_layout(**PLOTLY_THEME)
    fig.update_xaxes(**AXIS_STYLE)
    fig.update_yaxes(**AXIS_STYLE)
    return fig

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@300;400;500;600&display=swap');

*, *::before, *::after {{ box-sizing: border-box; }}
html, body, [class*="css"] {{ font-family: 'Syne', sans-serif; }}
.stApp {{ background: {BG}; color: {TEXT}; }}
.block-container {{ padding: 1.5rem 2rem 3rem 2rem; max-width: 1600px; }}

[data-testid="stSidebar"] {{
    background: {BG2};
    border-right: 1px solid {BORDER};
}}
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown p {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: {TEXT_DIM};
    text-transform: uppercase;
    letter-spacing: 0.1em;
}}
[data-testid="stSidebar"] .stTextInput input {{
    background: {BG3};
    border: 1px solid {BORDER};
    color: {TEXT};
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.95rem;
    border-radius: 6px;
    padding: 0.5rem 0.75rem;
}}
[data-testid="stSidebar"] .stTextInput input:focus {{
    border-color: {ACCENT};
    box-shadow: 0 0 0 2px rgba(0,212,255,0.15);
    outline: none;
}}
[data-testid="stSidebar"] .stButton button {{
    background: linear-gradient(135deg, {ACCENT}, {ACCENT2});
    color: #fff;
    border: none;
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    width: 100%;
    padding: 0.55rem;
    cursor: pointer;
}}

[data-testid="stTabs"] [data-baseweb="tab-list"] {{
    background: {BG2};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 0.25rem;
    gap: 2px;
}}
[data-testid="stTabs"] [data-baseweb="tab"] {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: {MUTED};
    padding: 0.45rem 1rem;
    border-radius: 6px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    border: none;
}}
[data-testid="stTabs"] [aria-selected="true"] {{
    background: {BG3} !important;
    color: {ACCENT} !important;
    border-bottom: none !important;
}}

.kpi-card {{
    background: {BG2};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 1.1rem 1.3rem;
    height: 100%;
}}
.kpi-label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: {TEXT_DIM};
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 0.35rem;
}}
.kpi-value {{
    font-size: 1.45rem;
    font-weight: 700;
    color: {TEXT};
    line-height: 1.1;
}}
.kpi-sub {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    margin-top: 0.25rem;
}}
.pos {{ color: {GREEN}; }}
.neg {{ color: {RED}; }}
.neutral {{ color: {TEXT_DIM}; }}

.co-banner {{
    background: {BG2};
    border: 1px solid {BORDER};
    border-radius: 12px;
    padding: 1.75rem 2rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 1rem;
}}
.co-name {{ font-size: 1.9rem; font-weight: 800; color: {TEXT}; letter-spacing: -0.02em; }}
.co-ticker {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: {ACCENT};
    background: rgba(0,212,255,0.08);
    border: 1px solid rgba(0,212,255,0.2);
    padding: 0.15rem 0.55rem;
    border-radius: 4px;
    display: inline-block;
    margin-left: 0.6rem;
    vertical-align: middle;
    letter-spacing: 0.1em;
}}
.co-meta {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: {TEXT_DIM};
    margin-top: 0.4rem;
    line-height: 1.8;
}}
.price-block {{ text-align: right; }}
.price-main {{ font-size: 2.2rem; font-weight: 800; color: {TEXT}; }}
.sec-label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: {ACCENT};
    text-transform: uppercase;
    letter-spacing: 0.15em;
    border-left: 2px solid {ACCENT};
    padding-left: 0.6rem;
    margin-bottom: 1rem;
    display: block;
}}
.rating-badge {{
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.2rem 0.6rem;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}}
.buy  {{ background: rgba(0,229,160,0.12);  color: {GREEN};   border: 1px solid rgba(0,229,160,0.3); }}
.hold {{ background: rgba(251,191,36,0.12); color: #fbbf24;   border: 1px solid rgba(251,191,36,0.3); }}
.sell {{ background: rgba(255,77,109,0.12); color: {RED};     border: 1px solid rgba(255,77,109,0.3); }}
</style>
""", unsafe_allow_html=True)


# ── Currency Config (set after data fetch) ────────────────────────────────────
# These are module-level defaults; overwritten once info is loaded.
CURRENCY_CODE   = "USD"
CURRENCY_SYMBOL = "$"
IS_INR          = False   # enables Cr. / Lakh formatting

# Known currency → symbol map
CURRENCY_SYMBOLS = {
    "USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥",
    "CNY": "¥", "HKD": "HK$", "SGD": "S$", "AUD": "A$",
    "CAD": "C$", "CHF": "Fr", "INR": "₹", "KRW": "₩",
    "BRL": "R$", "MXN": "MX$", "ZAR": "R", "SEK": "kr",
    "NOK": "kr", "DKK": "kr", "NZD": "NZ$", "TWD": "NT$",
}

def get_currency_symbol(code: str) -> str:
    return CURRENCY_SYMBOLS.get(code.upper(), code + " ")


# ── Helpers ───────────────────────────────────────────────────────────────────
def fmt_large(val, sym=None):
    """Format large numbers with appropriate currency symbol and scale.
    For INR: uses Cr. (crore = 1e7) and L (lakh = 1e5).
    For others: uses T / B / M.
    """
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return "—"
    val = float(val)
    s = sym if sym is not None else CURRENCY_SYMBOL
    neg = "-" if val < 0 else ""
    val = abs(val)

    if IS_INR:
        if val >= 1e7:    return f"{neg}{s}{val/1e7:.2f} Cr."
        if val >= 1e5:    return f"{neg}{s}{val/1e5:.2f} L"
        return f"{neg}{s}{val:,.0f}"
    else:
        if val >= 1e12:   return f"{neg}{s}{val/1e12:.2f}T"
        if val >= 1e9:    return f"{neg}{s}{val/1e9:.2f}B"
        if val >= 1e6:    return f"{neg}{s}{val/1e6:.2f}M"
        return f"{neg}{s}{val:,.0f}"


def fmt_chart_val(val):
    """Return (divisor, unit_label) for chart y-axes based on currency."""
    if IS_INR:
        return 1e7, f"{CURRENCY_SYMBOL} Crores"
    return 1e9, f"{CURRENCY_SYMBOL} Billions"


def fmt_table_val(val):
    """Format a raw financial value for dataframe display."""
    if not isinstance(val, (int, float)) or pd.isna(val):
        return val
    val = float(val)
    neg = "-" if val < 0 else ""
    v = abs(val)
    s = CURRENCY_SYMBOL
    if IS_INR:
        if v >= 1e7:  return f"{neg}{s}{v/1e7:.2f} Cr."
        if v >= 1e5:  return f"{neg}{s}{v/1e5:.2f} L"
        return f"{neg}{s}{v:,.0f}"
    else:
        if v >= 1e12: return f"{neg}{s}{v/1e12:.3f}T"
        if v >= 1e9:  return f"{neg}{s}{v/1e9:.3f}B"
        if v >= 1e6:  return f"{neg}{s}{v/1e6:.2f}M"
        return f"{neg}{s}{v:,.0f}"


def fmt_price(val):
    """Format a per-share price value."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return "—"
    return f"{CURRENCY_SYMBOL}{float(val):,.2f}"


def fmt_pct(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return "—"
    return f"{float(val)*100:.2f}%"

def safe(d, key, fallback="—"):
    v = d.get(key, fallback)
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return fallback
    return v

def delta_class(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return "neutral"
    return "pos" if float(val) >= 0 else "neg"

def delta_arrow(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    return "▲" if float(val) >= 0 else "▼"

def kpi(label, value, sub=None, sub_class="neutral"):
    sub_html = f'<div class="kpi-sub {sub_class}">{sub}</div>' if sub else ""
    return f"""<div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {sub_html}
    </div>"""




# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style="margin-bottom:1.5rem;">
        <div style="font-family:'Syne',sans-serif;font-size:1.25rem;font-weight:800;color:{TEXT};">
            Equity<span style="color:{ACCENT};">Lens</span>
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.65rem;color:{TEXT_DIM};
                    text-transform:uppercase;letter-spacing:0.1em;margin-top:2px;">
            Fundamental Analysis Terminal
        </div>
    </div>
    """, unsafe_allow_html=True)

    ticker_input = st.text_input("Ticker Symbol", value="AAPL", placeholder="e.g. MSFT, TSLA…").upper().strip()
    analyze_btn  = st.button("Run Analysis")

    st.markdown("---")
    st.markdown(f'<span style="font-family:JetBrains Mono,monospace;font-size:0.65rem;color:{TEXT_DIM};text-transform:uppercase;letter-spacing:0.1em;">Data · Yahoo Finance via yfinance</span>', unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
if "ticker" not in st.session_state:
    st.session_state.ticker = None

if analyze_btn and ticker_input:
    st.session_state.ticker = ticker_input

if not st.session_state.ticker:
    st.markdown(f"""
    <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;
                height:65vh;text-align:center;">
        <div style="font-size:3.5rem;font-weight:800;color:{TEXT};letter-spacing:-0.03em;margin-bottom:0.5rem;">
            Equity<span style="color:{ACCENT};">Lens</span>
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:0.8rem;color:{TEXT_DIM};
                    text-transform:uppercase;letter-spacing:0.15em;margin-bottom:2rem;">
            Professional Fundamental Analysis Terminal
        </div>
        <div style="font-size:0.95rem;color:{MUTED};max-width:420px;line-height:1.7;">
            Enter a ticker symbol in the sidebar and click
            <strong style="color:{ACCENT};">Run Analysis</strong>
            to load a full breakdown — financials, ratios, dividends, and analyst consensus.
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ── Fetch Data ────────────────────────────────────────────────────────────────
ticker_sym = st.session_state.ticker

with st.spinner(f"Fetching data for {ticker_sym}…"):
    try:
        tk   = yf.Ticker(ticker_sym)
        info = tk.info

        price_check = info.get("regularMarketPrice") or info.get("currentPrice")
        if not info or not price_check:
            st.error(f"No data found for **{ticker_sym}**. Check the symbol and try again.")
            st.session_state.ticker = None
            st.stop()

        income_annual   = tk.financials
        income_qtrly    = tk.quarterly_financials
        balance_annual  = tk.balance_sheet
        balance_qtrly   = tk.quarterly_balance_sheet
        cashflow_annual = tk.cashflow
        cashflow_qtrly  = tk.quarterly_cashflow
        recs            = tk.recommendations
        hist_1y         = tk.history(period="1y")
        divs            = tk.dividends
        splits          = tk.splits

    except Exception as e:
        st.error(f"Error fetching data: {e}")
        st.session_state.ticker = None
        st.stop()

# ── Currency Setup ────────────────────────────────────────────────────────────
CURRENCY_CODE   = (info.get("financialCurrency") or info.get("currency") or "USD").upper()
CURRENCY_SYMBOL = get_currency_symbol(CURRENCY_CODE)
IS_INR          = (CURRENCY_CODE == "INR")


# ── Company Banner ────────────────────────────────────────────────────────────
price      = float(info.get("currentPrice") or info.get("regularMarketPrice") or 0)
prev_close = float(info.get("previousClose") or price)
chg        = price - prev_close
chg_pct    = (chg / prev_close * 100) if prev_close else 0
chg_cls    = "pos" if chg >= 0 else "neg"
arrow      = "▲" if chg >= 0 else "▼"
co_name    = info.get("longName", ticker_sym)

st.markdown(f"""
<div class="co-banner">
  <div>
    <div class="co-name">{co_name}<span class="co-ticker">{ticker_sym}</span></div>
    <div class="co-meta">
      {info.get("exchange","—")} &nbsp;·&nbsp; {info.get("sector","—")} &nbsp;·&nbsp; {info.get("industry","—")}<br>
      {info.get("country","—")} &nbsp;·&nbsp; Currency: {info.get("financialCurrency","USD")}
    </div>
  </div>
  <div class="price-block">
    <div class="price-main">{fmt_price(price)}</div>
    <div class="kpi-sub {chg_cls}" style="font-size:1rem;font-weight:700;">
      {arrow} {CURRENCY_SYMBOL}{abs(chg):,.2f} ({abs(chg_pct):.2f}%)
    </div>
    <div class="co-meta">vs. prev. close {fmt_price(prev_close)}</div>
  </div>
</div>
""", unsafe_allow_html=True)


# ── Tabs ──────────────────────────────────────────────────────────────────────
tabs = st.tabs([
    "📈  Overview",
    "📋  Income Statement",
    "🏦  Balance Sheet",
    "💸  Cash Flow",
    "🔢  Key Ratios",
    "🎯  Analyst",
    "💰  Dividends",
])


# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
with tabs[0]:
    st.markdown('<span class="sec-label">Market Snapshot</span>', unsafe_allow_html=True)

    mkt_cap  = info.get("marketCap")
    ev       = info.get("enterpriseValue")
    vol      = info.get("volume")
    avg_vol  = info.get("averageVolume")
    wk52h    = info.get("fiftyTwoWeekHigh")
    wk52l    = info.get("fiftyTwoWeekLow")
    pct52h   = ((price - wk52h) / wk52h * 100) if wk52h else None
    pct52l   = ((price - wk52l) / wk52l * 100) if wk52l else None

    c1,c2,c3,c4,c5 = st.columns(5)
    c1.markdown(kpi("Market Cap",       fmt_large(mkt_cap)), unsafe_allow_html=True)
    c2.markdown(kpi("Enterprise Value", fmt_large(ev)),      unsafe_allow_html=True)
    c3.markdown(kpi("Volume",
                    f"{vol:,}" if vol else "—",
                    f"Avg {avg_vol/1e6:.1f}M" if avg_vol else None), unsafe_allow_html=True)
    c4.markdown(kpi("52-Wk High",
                    fmt_price(wk52h) if wk52h else "—",
                    f"{delta_arrow(pct52h)} {abs(pct52h):.1f}% from high" if pct52h is not None else None,
                    delta_class(pct52h)), unsafe_allow_html=True)
    c5.markdown(kpi("52-Wk Low",
                    fmt_price(wk52l) if wk52l else "—",
                    f"{delta_arrow(pct52l)} {abs(pct52l):.1f}% from low" if pct52l is not None else None,
                    delta_class(pct52l)), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="sec-label">Price History · 1Y with Volume</span>', unsafe_allow_html=True)

    if not hist_1y.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=hist_1y.index, y=hist_1y["Close"],
            mode="lines", name="Close",
            line=dict(color=ACCENT, width=1.8),
            fill="tozeroy", fillcolor="rgba(0,212,255,0.05)",
            yaxis="y1",
        ))
        fig.add_trace(go.Bar(
            x=hist_1y.index, y=hist_1y["Volume"],
            name="Volume", marker_color="rgba(124,58,237,0.3)",
            yaxis="y2",
        ))
        apply_theme(fig)
        fig.update_layout(
            yaxis2=dict(overlaying="y", side="right", showgrid=False,
                        tickfont=dict(size=9), title="Volume"),
            height=380, hovermode="x unified",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<span class="sec-label">Business Description</span>', unsafe_allow_html=True)
    summary = info.get("longBusinessSummary", "No description available.")
    st.markdown(
        f'<div style="font-size:0.85rem;line-height:1.8;color:{TEXT_DIM};max-width:960px;">{summary}</div>',
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — INCOME STATEMENT
# ══════════════════════════════════════════════════════════════════════════════
with tabs[1]:
    period_inc = st.radio("Period", ["Annual", "Quarterly"], horizontal=True, key="inc_p")
    df_inc = income_annual if period_inc == "Annual" else income_qtrly

    if df_inc is not None and not df_inc.empty:
        st.markdown('<span class="sec-label">Key Metrics · Latest Period</span>', unsafe_allow_html=True)

        key_rows = ["Total Revenue", "Gross Profit", "Operating Income", "Net Income"]
        avail    = [r for r in key_rows if r in df_inc.index]
        latest   = df_inc.columns[0]
        prev_col = df_inc.columns[1] if len(df_inc.columns) > 1 else None

        cols = st.columns(len(avail))
        for i, row in enumerate(avail):
            v = df_inc.loc[row, latest]
            p = df_inc.loc[row, prev_col] if prev_col else None
            yoy = ((v - p) / abs(p) * 100) if (p and p != 0) else None
            sub = f"{delta_arrow(yoy)} {abs(yoy):.1f}% YoY" if yoy is not None else None
            cols[i].markdown(kpi(row, fmt_large(v), sub, delta_class(yoy)), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Grouped bar: Revenue / Gross / Operating / Net over time
        st.markdown('<span class="sec-label">Multi-Period Trend</span>', unsafe_allow_html=True)
        cols_sorted = sorted(df_inc.columns)
        trend_rows  = [r for r in ["Total Revenue", "Gross Profit", "Operating Income", "Net Income"]
                       if r in df_inc.index]
        palette = [ACCENT, GREEN, ACCENT2, "#f59e0b"]
        div_inc, lbl_inc = fmt_chart_val(None)
        fig_bar = go.Figure()
        for i, row in enumerate(trend_rows):
            fig_bar.add_trace(go.Bar(
                x=[str(c)[:10] for c in cols_sorted],
                y=[df_inc.loc[row, c] / div_inc for c in cols_sorted],
                name=row, marker_color=palette[i % len(palette)], opacity=0.85,
            ))
        apply_theme(fig_bar)
        fig_bar.update_layout(barmode="group", height=360,
                              yaxis_title=lbl_inc, hovermode="x unified")
        st.plotly_chart(fig_bar, use_container_width=True)

        # Margin trends
        st.markdown('<span class="sec-label">Margin Trends</span>', unsafe_allow_html=True)
        fig_mg = go.Figure()
        if "Total Revenue" in df_inc.index:
            rev_series = {c: df_inc.loc["Total Revenue", c] for c in cols_sorted}
            for mrow, color, label in [
                ("Gross Profit",     GREEN,   "Gross Margin"),
                ("Operating Income", ACCENT,  "Operating Margin"),
                ("Net Income",       ACCENT2, "Net Margin"),
            ]:
                if mrow in df_inc.index:
                    margins = [
                        (df_inc.loc[mrow, c] / rev_series[c] * 100)
                        if rev_series[c] else None
                        for c in cols_sorted
                    ]
                    fig_mg.add_trace(go.Scatter(
                        x=[str(c)[:10] for c in cols_sorted],
                        y=margins, mode="lines+markers",
                        name=label, line=dict(color=color, width=2),
                        marker=dict(size=5),
                    ))
        apply_theme(fig_mg)
        fig_mg.update_layout(height=300, yaxis_title="Margin %",
                             hovermode="x unified")
        st.plotly_chart(fig_mg, use_container_width=True)

        with st.expander("Full Income Statement"):
            disp = df_inc.copy()
            disp.columns = [str(c)[:10] for c in disp.columns]
            disp = disp.map(fmt_table_val)
            st.dataframe(disp, use_container_width=True)
    else:
        st.info("Income statement data unavailable.")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — BALANCE SHEET
# ══════════════════════════════════════════════════════════════════════════════
with tabs[2]:
    period_bs = st.radio("Period", ["Annual", "Quarterly"], horizontal=True, key="bs_p")
    df_bs = balance_annual if period_bs == "Annual" else balance_qtrly

    if df_bs is not None and not df_bs.empty:
        latest_bs = df_bs.columns[0]
        st.markdown('<span class="sec-label">Snapshot · Latest Period</span>', unsafe_allow_html=True)

        snap = {
            "Total Assets":       "Total Assets",
            "Total Liabilities":  "Total Liabilities Net Minority Interest",
            "Stockholders Equity":"Stockholders Equity",
            "Cash & Equiv.":      "Cash And Cash Equivalents",
            "Total Debt":         "Total Debt",
            "Working Capital":    "Working Capital",
        }
        cols_bs = st.columns(3)
        for i, (label, key) in enumerate(snap.items()):
            val = df_bs.loc[key, latest_bs] if key in df_bs.index else None
            cols_bs[i % 3].markdown(kpi(label, fmt_large(val)), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown('<span class="sec-label">Asset Composition</span>', unsafe_allow_html=True)
            asset_keys = [
                ("Cash & Equiv",    "Cash And Cash Equivalents"),
                ("PP&E",            "Net PPE"),
                ("Investments",     "Investments And Advances"),
                ("Receivables",     "Receivables"),
                ("Goodwill",        "Goodwill"),
                ("Other Intangibles","Other Intangible Assets"),
            ]
            labels_a, vals_a = [], []
            for label, key in asset_keys:
                if key in df_bs.index:
                    v = df_bs.loc[key, latest_bs]
                    if v and abs(v) > 0:
                        labels_a.append(label)
                        vals_a.append(abs(float(v)))
            if labels_a:
                fig_pie = go.Figure(go.Pie(
                    labels=labels_a, values=vals_a, hole=0.55,
                    marker=dict(colors=[ACCENT, GREEN, ACCENT2, "#f59e0b", "#ec4899", "#6366f1"]),
                    textinfo="label+percent",
                    textfont=dict(family="JetBrains Mono", size=9),
                ))
                apply_theme(fig_pie)
                fig_pie.update_layout(height=300, showlegend=False,
                                      annotations=[dict(text="Assets", font_size=12,
                                                        font_color=TEXT, showarrow=False)])
                st.plotly_chart(fig_pie, use_container_width=True)

        with col_b:
            st.markdown('<span class="sec-label">Debt vs Equity Over Time</span>', unsafe_allow_html=True)
            cols_sorted_bs = sorted(df_bs.columns)
            div_bs, lbl_bs = fmt_chart_val(None)
            fig_de = go.Figure()
            for key, color, name in [
                ("Total Debt",          RED,   "Total Debt"),
                ("Stockholders Equity", GREEN, "Equity"),
            ]:
                if key in df_bs.index:
                    fig_de.add_trace(go.Bar(
                        x=[str(c)[:10] for c in cols_sorted_bs],
                        y=[df_bs.loc[key, c] / div_bs for c in cols_sorted_bs],
                        name=name, marker_color=color, opacity=0.85,
                    ))
            apply_theme(fig_de)
            fig_de.update_layout(barmode="group", height=300,
                                 yaxis_title=lbl_bs)
            st.plotly_chart(fig_de, use_container_width=True)

        with st.expander("Full Balance Sheet"):
            disp_bs = df_bs.copy()
            disp_bs.columns = [str(c)[:10] for c in disp_bs.columns]
            disp_bs = disp_bs.map(fmt_table_val)
            st.dataframe(disp_bs, use_container_width=True)
    else:
        st.info("Balance sheet data unavailable.")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — CASH FLOW
# ══════════════════════════════════════════════════════════════════════════════
with tabs[3]:
    period_cf = st.radio("Period", ["Annual", "Quarterly"], horizontal=True, key="cf_p")
    df_cf = cashflow_annual if period_cf == "Annual" else cashflow_qtrly

    if df_cf is not None and not df_cf.empty:
        latest_cf = df_cf.columns[0]
        st.markdown('<span class="sec-label">Cash Flow Summary · Latest</span>', unsafe_allow_html=True)

        cf_map = {
            "Operating CF":   "Operating Cash Flow",
            "Investing CF":   "Investing Cash Flow",
            "Financing CF":   "Financing Cash Flow",
            "Free Cash Flow": "Free Cash Flow",
            "Capex":          "Capital Expenditure",
        }
        cols_cf = st.columns(5)
        for i, (label, key) in enumerate(cf_map.items()):
            val = df_cf.loc[key, latest_cf] if key in df_cf.index else None
            sc  = "pos" if (val and float(val) >= 0) else ("neg" if val else "neutral")
            cols_cf[i].markdown(kpi(label, fmt_large(val), sub_class=sc), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Grouped bar
        st.markdown('<span class="sec-label">Cash Flow Components · All Periods</span>', unsafe_allow_html=True)
        cols_sorted_cf = sorted(df_cf.columns)
        div_cf, lbl_cf = fmt_chart_val(None)
        cf_components  = [r for r in ["Operating Cash Flow", "Investing Cash Flow",
                                       "Financing Cash Flow"] if r in df_cf.index]
        fig_cf = go.Figure()
        cf_colors_bar = [GREEN, RED, ACCENT2]
        for i, row in enumerate(cf_components):
            fig_cf.add_trace(go.Bar(
                x=[str(c)[:10] for c in cols_sorted_cf],
                y=[df_cf.loc[row, c] / div_cf for c in cols_sorted_cf],
                name=row.replace(" Cash Flow", ""),
                marker_color=cf_colors_bar[i], opacity=0.85,
            ))
        apply_theme(fig_cf)
        fig_cf.update_layout(barmode="group", height=340,
                             yaxis_title=lbl_cf, hovermode="x unified")
        st.plotly_chart(fig_cf, use_container_width=True)

        # FCF trend
        if "Free Cash Flow" in df_cf.index:
            st.markdown('<span class="sec-label">Free Cash Flow Trend</span>', unsafe_allow_html=True)
            fcf_vals = [df_cf.loc["Free Cash Flow", c] / div_cf for c in cols_sorted_cf]
            unit_short = "Cr." if IS_INR else "B"
            fig_fcf  = go.Figure(go.Bar(
                x=[str(c)[:10] for c in cols_sorted_cf],
                y=fcf_vals,
                marker_color=[GREEN if v >= 0 else RED for v in fcf_vals],
                text=[f"{CURRENCY_SYMBOL}{v:.2f}{unit_short}" for v in fcf_vals],
                textposition="outside",
                textfont=dict(family="JetBrains Mono", size=10, color=TEXT),
            ))
            apply_theme(fig_fcf)
            fig_fcf.update_layout(height=300, showlegend=False,
                                  yaxis_title=lbl_cf)
            st.plotly_chart(fig_fcf, use_container_width=True)

        with st.expander("Full Cash Flow Statement"):
            disp_cf = df_cf.copy()
            disp_cf.columns = [str(c)[:10] for c in disp_cf.columns]
            disp_cf = disp_cf.map(fmt_table_val)
            st.dataframe(disp_cf, use_container_width=True)
    else:
        st.info("Cash flow data unavailable.")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — KEY RATIOS
# ══════════════════════════════════════════════════════════════════════════════
with tabs[4]:
    col_v, col_p2 = st.columns(2)

    with col_v:
        st.markdown('<span class="sec-label">Valuation Multiples</span>', unsafe_allow_html=True)
        val_data = {
            "P/E (TTM)":     info.get("trailingPE"),
            "P/E (Forward)": info.get("forwardPE"),
            "P/S (TTM)":     info.get("priceToSalesTrailing12Months"),
            "P/B":           info.get("priceToBook"),
            "EV/EBITDA":     info.get("enterpriseToEbitda"),
            "EV/Revenue":    info.get("enterpriseToRevenue"),
            "PEG Ratio":     info.get("pegRatio"),
        }
        rows_v = [{"Metric": k, "Value": f"{float(v):.2f}x"}
                  for k, v in val_data.items()
                  if v and not (isinstance(v, float) and pd.isna(v))]
        if rows_v:
            st.dataframe(pd.DataFrame(rows_v).set_index("Metric"), use_container_width=True)

    with col_p2:
        st.markdown('<span class="sec-label">Profitability & Returns</span>', unsafe_allow_html=True)
        prof_data = {
            "Gross Margin":     info.get("grossMargins"),
            "Operating Margin": info.get("operatingMargins"),
            "Net Margin":       info.get("profitMargins"),
            "ROE":              info.get("returnOnEquity"),
            "ROA":              info.get("returnOnAssets"),
        }
        rows_p2 = [{"Metric": k, "Value": fmt_pct(v)}
                   for k, v in prof_data.items()
                   if v and not (isinstance(v, float) and pd.isna(v))]
        if rows_p2:
            st.dataframe(pd.DataFrame(rows_p2).set_index("Metric"), use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_g, col_l = st.columns(2)

    with col_g:
        st.markdown('<span class="sec-label">Growth Rates</span>', unsafe_allow_html=True)
        growth_data = {
            "Revenue Growth (YoY)":  info.get("revenueGrowth"),
            "Earnings Growth (YoY)": info.get("earningsGrowth"),
            "EPS Growth (Qtrly)":    info.get("earningsQuarterlyGrowth"),
        }
        rows_g = [{"Metric": k, "Value": fmt_pct(v),
                   "Signal": "▲" if float(v) > 0 else "▼"}
                  for k, v in growth_data.items()
                  if v and not (isinstance(v, float) and pd.isna(v))]
        if rows_g:
            st.dataframe(pd.DataFrame(rows_g).set_index("Metric"), use_container_width=True)

    with col_l:
        st.markdown('<span class="sec-label">Liquidity & Leverage</span>', unsafe_allow_html=True)
        liq_data = {
            "Current Ratio": info.get("currentRatio"),
            "Quick Ratio":   info.get("quickRatio"),
            "Debt / Equity": info.get("debtToEquity"),
            "Beta":          info.get("beta"),
        }
        rows_l = [{"Metric": k, "Value": f"{float(v):.2f}x"}
                  for k, v in liq_data.items()
                  if v and not (isinstance(v, float) and pd.isna(v))]
        if rows_l:
            st.dataframe(pd.DataFrame(rows_l).set_index("Metric"), use_container_width=True)

    # Radar
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="sec-label">Fundamental Radar</span>', unsafe_allow_html=True)
    radar_map = {
        "Gross Margin": info.get("grossMargins", 0) or 0,
        "Net Margin":   info.get("profitMargins", 0) or 0,
        "ROE":          info.get("returnOnEquity", 0) or 0,
        "ROA":          info.get("returnOnAssets", 0) or 0,
        "Rev Growth":   info.get("revenueGrowth", 0) or 0,
    }
    radar_vals = [min(max(float(v), -0.5), 1) for v in radar_map.values()]
    cats_r = list(radar_map.keys()) + [list(radar_map.keys())[0]]
    vals_r = radar_vals + [radar_vals[0]]

    cr1, cr2 = st.columns([1.2, 0.8])
    with cr1:
        fig_radar = go.Figure(go.Scatterpolar(
            r=vals_r, theta=cats_r, fill="toself",
            line=dict(color=ACCENT, width=2),
            fillcolor="rgba(0,212,255,0.1)",
            name=ticker_sym,
        ))
        apply_theme(fig_radar)
        fig_radar.update_layout(
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(visible=True, gridcolor=BORDER,
                                tickfont=dict(size=8, color=TEXT_DIM), range=[-0.1, 1]),
                angularaxis=dict(gridcolor=BORDER,
                                 tickfont=dict(family="JetBrains Mono", size=9, color=TEXT_DIM)),
            ),
            height=340, showlegend=False,
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with cr2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        for k, v in radar_map.items():
            pct_str = fmt_pct(v)
            color   = GREEN if float(v) > 0.1 else (RED if float(v) < 0 else "#fbbf24")
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;margin-bottom:0.5rem;">'
                f'<span style="font-family:JetBrains Mono,monospace;font-size:0.75rem;color:{TEXT_DIM};">{k}</span>'
                f'<span style="font-family:JetBrains Mono,monospace;font-size:0.75rem;font-weight:600;color:{color};">{pct_str}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════════════════════════════════════
# TAB 6 — ANALYST RECOMMENDATIONS
# ══════════════════════════════════════════════════════════════════════════════
with tabs[5]:
    st.markdown('<span class="sec-label">Consensus & Price Targets</span>', unsafe_allow_html=True)

    rec_mean  = info.get("recommendationMean")
    rec_key   = (info.get("recommendationKey") or "n/a").upper()
    n_analysts= info.get("numberOfAnalystOpinions", "—")
    tgt_mean  = info.get("targetMeanPrice")
    tgt_hi    = info.get("targetHighPrice")
    tgt_lo    = info.get("targetLowPrice")
    upside    = ((tgt_mean - price) / price * 100) if tgt_mean and price else None

    badge_cls = "buy" if rec_key in ["BUY","STRONG_BUY","STRONG BUY"] else \
                "sell" if rec_key in ["SELL","UNDERPERFORM","STRONG_SELL"] else "hold"

    ca1,ca2,ca3,ca4 = st.columns(4)
    ca1.markdown(kpi("Consensus",
                     f'<span class="rating-badge {badge_cls}">{rec_key.replace("_"," ")}</span>',
                     f"Score {rec_mean:.1f}/5" if rec_mean else None),
                 unsafe_allow_html=True)
    ca2.markdown(kpi("Analysts", str(n_analysts)), unsafe_allow_html=True)
    ca3.markdown(kpi("Price Target (Mean)",
                     fmt_price(tgt_mean) if tgt_mean else "—",
                     f"{delta_arrow(upside)} {abs(upside):.1f}% upside" if upside is not None else None,
                     delta_class(upside)),
                 unsafe_allow_html=True)
    ca4.markdown(kpi("Target Range",
                     f"{fmt_price(tgt_lo)} – {fmt_price(tgt_hi)}" if tgt_lo and tgt_hi else "—"),
                 unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Gauge
    if tgt_lo and tgt_hi and tgt_mean and price:
        st.markdown('<span class="sec-label">Current vs Analyst Target</span>', unsafe_allow_html=True)
        fig_g = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=price,
            delta={"reference": tgt_mean, "relative": True,
                   "valueformat": ".1%", "prefix": "vs target "},
            gauge={
                "axis": {"range": [tgt_lo * 0.85, tgt_hi * 1.1],
                         "tickfont": dict(family="JetBrains Mono", size=9, color=TEXT_DIM)},
                "bar": {"color": ACCENT, "thickness": 0.25},
                "steps": [
                    {"range": [tgt_lo * 0.85, tgt_lo], "color": "rgba(255,77,109,0.2)"},
                    {"range": [tgt_lo, tgt_hi],          "color": "rgba(0,229,160,0.1)"},
                    {"range": [tgt_hi, tgt_hi * 1.1],   "color": "rgba(0,212,255,0.15)"},
                ],
                "threshold": {"line": {"color": GREEN, "width": 2},
                              "thickness": 0.75, "value": tgt_mean},
            },
            number={"prefix": "$", "font": {"family": "Syne", "size": 36, "color": TEXT}},
        ))
        apply_theme(fig_g)
        fig_g.update_layout(height=280)
        st.plotly_chart(fig_g, use_container_width=True)

    # Recommendation history
    if recs is not None and not recs.empty:
        st.markdown('<span class="sec-label">Recommendation History</span>', unsafe_allow_html=True)
        try:
            if "strongBuy" in recs.columns:
                recs_disp = recs[["strongBuy","buy","hold","sell","strongSell"]].tail(8)
                recs_disp.index = [str(i)[:10] for i in recs_disp.index]
                fig_r = go.Figure()
                for col, color, name in [
                    ("strongBuy","#00e5a0","Strong Buy"),
                    ("buy","#34d399","Buy"),
                    ("hold","#fbbf24","Hold"),
                    ("sell","#f87171","Sell"),
                    ("strongSell","#ff4d6d","Strong Sell"),
                ]:
                    if col in recs_disp.columns:
                        fig_r.add_trace(go.Bar(
                            x=recs_disp.index, y=recs_disp[col],
                            name=name, marker_color=color,
                        ))
                apply_theme(fig_r)
                fig_r.update_layout(barmode="stack",
                                    height=320, yaxis_title="# Analysts")
                st.plotly_chart(fig_r, use_container_width=True)
            else:
                st.dataframe(recs.tail(15), use_container_width=True)
        except Exception:
            st.dataframe(recs.tail(15), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# TAB 7 — DIVIDENDS
# ══════════════════════════════════════════════════════════════════════════════
with tabs[6]:
    st.markdown('<span class="sec-label">Dividend Overview</span>', unsafe_allow_html=True)

    div_rate  = info.get("dividendRate")
    div_yield = info.get("dividendYield")
    payout    = info.get("payoutRatio")
    ex_date   = info.get("exDividendDate")
    five_yr   = info.get("fiveYearAvgDividendYield")

    if not div_rate:
        st.markdown(f"""
        <div style="padding:2.5rem;text-align:center;border:1px solid {BORDER};
                    border-radius:10px;margin-top:1rem;">
            <div style="font-size:1.2rem;font-weight:700;color:{TEXT_DIM};margin-bottom:0.5rem;">
                No Dividend Paid
            </div>
            <div style="font-family:'JetBrains Mono',monospace;font-size:0.78rem;color:{MUTED};">
                {ticker_sym} does not currently pay a dividend or no data is available.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        try:
            ex_str = pd.Timestamp(ex_date, unit="s").strftime("%b %d, %Y") if ex_date else "—"
        except Exception:
            ex_str = "—"

        cd1,cd2,cd3,cd4,cd5 = st.columns(5)
        cd1.markdown(kpi("Annual Dividend",  f"{CURRENCY_SYMBOL}{div_rate:.4f}"), unsafe_allow_html=True)
        cd2.markdown(kpi("Dividend Yield",   fmt_pct(div_yield)),  unsafe_allow_html=True)
        cd3.markdown(kpi("Payout Ratio",     fmt_pct(payout)),     unsafe_allow_html=True)
        cd4.markdown(kpi("5-Yr Avg Yield",   f"{five_yr:.2f}%" if five_yr else "—"), unsafe_allow_html=True)
        cd5.markdown(kpi("Ex-Div Date",      ex_str),              unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if divs is not None and not divs.empty:
        st.markdown('<span class="sec-label">Dividend History</span>', unsafe_allow_html=True)
        divs_df = divs.reset_index()
        divs_df.columns = ["Date", "Dividend"]

        fig_div = go.Figure()
        fig_div.add_trace(go.Bar(
            x=divs_df["Date"], y=divs_df["Dividend"],
            name="Dividend/Share", marker_color=ACCENT2, opacity=0.85,
        ))
        if len(divs_df) >= 4:
            divs_df["MA4"] = divs_df["Dividend"].rolling(4).mean()
            fig_div.add_trace(go.Scatter(
                x=divs_df["Date"], y=divs_df["MA4"],
                mode="lines", name="4-Period MA",
                line=dict(color=GREEN, width=2, dash="dot"),
            ))
        apply_theme(fig_div)
        fig_div.update_layout(height=320,
                              yaxis_title=f"Dividend per Share ({CURRENCY_SYMBOL})",
                              hovermode="x unified")
        st.plotly_chart(fig_div, use_container_width=True)

        # Annual summary table
        st.markdown('<span class="sec-label">Annual Dividend Summary</span>', unsafe_allow_html=True)
        divs_df["Year"] = pd.to_datetime(divs_df["Date"]).dt.year
        annual = divs_df.groupby("Year")["Dividend"].sum().reset_index()
        annual.columns = ["Year", "Annual Total ($)"]
        annual = annual.sort_values("Year", ascending=False).reset_index(drop=True)
        annual["YoY Growth"] = annual["Annual Total ($)"].pct_change(-1).apply(
            lambda x: f"{x*100:+.1f}%" if pd.notna(x) else "—"
        )
        st.dataframe(annual.set_index("Year"), use_container_width=True)

    # Stock splits
    if splits is not None and not splits.empty:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<span class="sec-label">Stock Split History</span>', unsafe_allow_html=True)
        sp_df = splits.reset_index()
        sp_df.columns = ["Date", "Split Ratio"]
        sp_df["Date"] = pd.to_datetime(sp_df["Date"]).dt.strftime("%b %d, %Y")
        st.dataframe(sp_df.set_index("Date"), use_container_width=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="margin-top:3rem;padding:1rem 0;border-top:1px solid {BORDER};
            font-family:'JetBrains Mono',monospace;font-size:0.65rem;
            color:{MUTED};text-align:center;letter-spacing:0.08em;">
  EquityLens · Data sourced from Yahoo Finance via yfinance ·
  For informational purposes only · Not financial advice
</div>
""", unsafe_allow_html=True)