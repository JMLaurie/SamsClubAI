"""
app.py – Sam's Club Store Forecast Intelligence Dashboard
Run:  streamlit run app.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Sam's Club | Forecast Intelligence",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sam's Club Theme ─────────────────────────────────────────────────────────
SAMS_BLUE      = "#0067A0"
SAMS_DARK      = "#003D6B"
SAMS_LIGHT     = "#E8F4FD"
SAMS_YELLOW    = "#FFC220"
SAMS_RED       = "#D0021B"
SAMS_GREEN     = "#2E7D32"
SAMS_ORANGE    = "#E65100"
SAMS_PURPLE    = "#6A1B9A"
SAMS_GREY      = "#546E7A"

COLOR_MAP = {
    "under":        SAMS_RED,
    "over":         SAMS_ORANGE,
    "insufficient": SAMS_PURPLE,
    "good":         SAMS_GREEN,
}

st.markdown(f"""
<style>
  /* Global */
  [data-testid="stAppViewContainer"] {{ background:#f0f4f8; color:WHITE !important; }}
  [data-testid="stAppViewContainer"] * {{ color:BLACK !important; }} [data-testid="stSidebar"] * {{ color:white !important; }} [data-testid="stSidebar"] {{ background:{SAMS_DARK} !important; }} /* Sidebar text — target only labels/markdown, NOT form inputs */ [data-testid="stSidebar"] p, [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, [data-testid="stSidebar"] h4, [data-testid="stSidebar"] label, [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] .stCaption, [data-testid="stSidebar"] small,
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{ color:white !important; }}
  /* Divider */
  [data-testid="stSidebar"] hr {{ border-color:rgba(255,255,255,.25); }}
  /* Multiselect pills – light bg so keep dark text */
  [data-testid="stSidebar"] [data-baseweb="tag"] {{ background:rgba(255,255,255,.18); }}
  [data-testid="stSidebar"] [data-baseweb="tag"] span {{ color:white !important; }}
  /* Expander header in sidebar */
  [data-testid="stSidebar"] [data-testid="stExpander"] summary span {{ color:white !important; }}
  /* Input fields keep their own styles (dark text on white bg) */
  [data-testid="stSidebar"] input,
  [data-testid="stSidebar"] [data-baseweb="select"] [data-testid="stMarkdownContainer"],
  [data-testid="stSidebar"] [role="listbox"] {{ color:{SAMS_YELLOW} !important; }}
  [data-testid="stSidebar"] .stButton > button {{
      background:{SAMS_YELLOW}; color:{SAMS_LIGHT}; font-weight:700;
      border:none; border-radius:6px; width:100%;
  }}
  /* Header banner */
  .sams-header {{
      background:linear-gradient(135deg,{SAMS_DARK} 0%,{SAMS_BLUE} 100%);
      color:white; padding:18px 28px; border-radius:10px;
      margin-bottom:20px; display:flex; align-items:center; gap:14px;
  }}
  .sams-header h1 {{ margin:0; font-size:1.5rem; font-weight:800; color:white; }}
  .sams-header p  {{ margin:0; font-size:.85rem; opacity:.85; color:white; }}
  .sams-badge {{
      background:{SAMS_YELLOW}; color:{SAMS_DARK}; font-weight:800;
      padding:4px 12px; border-radius:20px; font-size:.8rem;
  }}
  /* KPI cards */
  .kpi-card {{
      background:white; border:none; border-top:4px solid {SAMS_BLUE};
      border-radius:10px; padding:18px 14px; text-align:center;
      box-shadow:0 2px 8px rgba(0,103,160,.10);
  }}
  .kpi-val  {{ font-size:1.9rem; font-weight:800; color:{SAMS_DARK}; }}
  .kpi-lbl  {{ font-size:.78rem; color:{SAMS_GREY}; margin-top:5px; text-transform:uppercase; letter-spacing:.04em; }}
  .kpi-card.alert {{ border-top-color:{SAMS_RED}; }}
  .kpi-card.warn  {{ border-top-color:{SAMS_ORANGE}; }}
  .kpi-card.good  {{ border-top-color:{SAMS_GREEN}; }}
  /* Section headers */
  .section-hdr {{
      font-size:1rem; font-weight:700; color:{SAMS_DARK};
      border-left:4px solid {SAMS_BLUE}; padding-left:10px;
      margin:22px 0 10px 0;
  }}
  /* Latest forecast card */
  .fcst-card {{
      background:linear-gradient(135deg,{SAMS_BLUE} 0%,{SAMS_DARK} 100%);
      color:white; border-radius:10px; padding:20px 24px;
  }}
  .fcst-card h3 {{ color:white; margin:0 0 4px 0; font-size:1rem; opacity:.8; }}
  .fcst-card .fcst-big {{ font-size:3rem; font-weight:900; color:{SAMS_YELLOW}; line-height:1.1; }}
  .fcst-card .fcst-item {{ font-size:.85rem; opacity:.9; margin-top:8px; }}
  /* Source box */
  .source-box {{
      background:{SAMS_LIGHT}; border-left:4px solid {SAMS_BLUE};
      padding:8px 12px; border-radius:4px; font-size:.82rem;
      margin-top:6px; color:{SAMS_DARK};
  }}
  /* Streamlit tabs */
  [data-testid="stTabs"] button[role="tab"] {{
      background:{SAMS_LIGHT};
      color:{SAMS_DARK};
      border:1px solid rgba(0,0,0,0.08);
      border-bottom:none;
      border-radius:10px 10px 0 0;
      padding:10px 18px;
      margin-right:4px;
  }}
  [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
      background:{SAMS_YELLOW};
      color:{SAMS_DARK};
      font-weight:700;
      border-color:{SAMS_YELLOW};
  }}
  [data-testid="stTabs"] button[role="tab"]:hover {{
      background:rgba(255,194,32,0.16);
  }}
  /* Alert table severity */
  .sev-Critical {{ color:{SAMS_RED}; font-weight:700; }}
  .sev-High     {{ color:{SAMS_ORANGE}; font-weight:600; }}
  .sev-Medium   {{ color:#F57F17; }}
  .sev-Low      {{ color:{SAMS_GREEN}; }}
  /* Selectbox styling */
  [data-baseweb="select"] {{ background:#000 !important; }}
  [data-baseweb="select"] input {{ background:#000 !important; color:#fff !important; }}
  [data-baseweb="select"] [role="listbox"] {{ background:#000 !important; color:#fff !important; }}
  [data-testid="stSelectbox"] label {{ color:#000 !important; }}
  /* Metric styling */
  [data-testid="stMetric"] label {{ color:#000 !important; }}
  [data-testid="stMetric"] [data-testid="stMetricValue"] {{ color:#000 !important; }}
  /* Main content headings and captions */
  h3 {{ color:{SAMS_DARK} !important; }}
  [data-testid="stCaption"] {{ color:{SAMS_DARK} !important; }}
  [data-testid="stCaption"] * {{ color:{SAMS_DARK} !important; }}
  [data-testid="stCaption"] p {{ color:{SAMS_DARK} !important; }}
  [data-testid="stCaption"] small {{ color:{SAMS_DARK} !important; }}
  /* Bold markdown text in main content */
  [data-testid="stMarkdown"] strong {{ color:{SAMS_DARK} !important; }}
  [data-testid="stMarkdown"] b {{ color:{SAMS_DARK} !important; }}
</style>""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="sams-header">
  <span style="font-size:2.4rem">🏪</span>
  <div>
    <h1>Sam's Club Store Forecast Intelligence</h1>
    <p>AI-powered demand anomaly detection &amp; ordering recommendations for club managers</p>
  </div>
  <span class="sams-badge">STORE MANAGER DASHBOARD</span>
</div>""", unsafe_allow_html=True)

# ── Data & Pipeline ────────────────────────────────────────────────────────────
DATA_PATH = Path(__file__).parent / "data" / "KPI_outcome.csv"

@st.cache_resource(show_spinner="Building AI knowledge base...")
def init_pipeline():
    from src.phase6.integration_pipeline import ForecastAssistant
    return ForecastAssistant.build(data_path=DATA_PATH)

@st.cache_data(show_spinner="Loading store data...")
def load_df():
    from src.phase4.data_ingestion import load_data
    return load_data(DATA_PATH)

df_raw = load_df()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Sam's Club")
    st.markdown("### Forecast Intelligence")
    st.divider()

    try:
        from src.phase3.llm_config import check_ollama_connection, get_best_model
        ollama_ok = check_ollama_connection()
        model_name = get_best_model() or "—"
    except Exception:
        ollama_ok, model_name = False, "—"

    if ollama_ok:
        st.markdown(f"**AI Status:** Online ({model_name})")
    else:
        st.markdown("**AI Status:** Rule-based mode")
        with st.expander("Enable AI Assistant"):
            st.code("ollama pull llama3.2\nollama serve", language="bash")

    st.divider()
    st.markdown("Filter by Department / Item")
    items_all  = sorted(df_raw["item_desc"].unique().tolist())
    sel_items  = st.multiselect("Items", items_all,
                                default=items_all[:5] if len(items_all) > 5 else items_all)

    st.markdown("Filter by Forecast Status")
    classes_all = ["under", "over", "insufficient", "good"]
    sel_classes = st.multiselect("Status", classes_all,
                                 default=["under", "over", "insufficient"])

    st.markdown("Date Range")
    min_d = df_raw["wanted_date"].min().date()
    max_d = df_raw["wanted_date"].max().date()
    date_range = st.date_input("", value=(min_d, max_d), min_value=min_d, max_value=max_d)

    st.divider()
    rebuild_btn = st.button("Rebuild AI Knowledge Base")
    if rebuild_btn:
        st.cache_resource.clear()
        from src.phase4.vector_store import rebuild_store
        rebuild_store(df_raw)
        st.success("Rebuilt!")

# ── Apply filters ──────────────────────────────────────────────────────────────
df = df_raw.copy()
if sel_items:
    df = df[df["item_desc"].isin(sel_items)]
if sel_classes:
    df = df[df["consensus_class"].isin(sel_classes)]
if len(date_range) == 2:
    df = df[(df["wanted_date"] >= pd.Timestamp(date_range[0])) &
            (df["wanted_date"] <= pd.Timestamp(date_range[1]))]

# ── Pipeline ──────────────────────────────────────────────────────────────────
if "assistant" not in st.session_state:
    try:
        st.session_state.assistant = init_pipeline()
    except Exception as e:
        st.error(f"Pipeline error: {e}")
        st.stop()
assistant = st.session_state.assistant

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "   Dashboard   ",
    "   AI Order Advisor   ",
    "   Alert Explorer   ",
    "   System Health   ",
])

# ═════════════════════════════════════════════════════════════════════════════
# TAB 1 – DASHBOARD
# ═════════════════════════════════════════════════════════════════════════════
with tab1:

    # ── KPI Row ───────────────────────────────────────────────────────────────
    total       = len(df_raw)
    n_oor       = int((df_raw["within_bounds"] == 0).sum())
    n_under     = int((df_raw["consensus_class"] == "under").sum())
    n_over      = int((df_raw["consensus_class"] == "over").sum())
    n_insuf     = int((df_raw["consensus_class"] == "insufficient").sum())
    sales_gap   = float(df_raw["original_fcst_sales_lost"].sum())
    pct_oor     = n_oor / max(total, 1) * 100

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    cards = [
        (c1, str(total),          "Total SKU-Days Tracked",    ""),
        (c2, f"{pct_oor:.1f}%",   "Out-of-Bounds Rate",        "alert"),
        (c3, str(n_under),        "Under-Ordered Events",      "alert"),
        (c4, str(n_over),         "Over-Ordered Events",       "warn"),
        (c5, str(n_insuf),        "Needs Review",              "warn"),
        (c6, f"${abs(sales_gap):,.0f}", "Cumulative Sales Gap","good"),
    ]
    for col, val, lbl, cls in cards:
        col.markdown(
            f'''<div class="kpi-card {cls}">
                <div class="kpi-val">{val}</div>
                <div class="kpi-lbl">{lbl}</div>
            </div>''', unsafe_allow_html=True)

    st.markdown("")

    # ── Row 1: Sales Trend + Anomaly Highlights ───────────────────────────────
    st.markdown('<div class="section-hdr">Sales Trend & Forecast Anomalies</div>',
                unsafe_allow_html=True)

    item_for_trend = st.selectbox(
        "Select item to analyse:",
        options=sorted(df_raw["item_desc"].unique().tolist()),
        index=0, key="trend_item"
    )
    df_item = df_raw[df_raw["item_desc"] == item_for_trend].sort_values("wanted_date")

    fig_trend = go.Figure()

    # Actual sales
    fig_trend.add_trace(go.Scatter(
        x=df_item["wanted_date"], y=df_item["sum_scan_cnt"],
        name="Actual Units Sold", mode="lines",
        line=dict(color=SAMS_BLUE, width=2.5),
    ))

    # Upper / lower bounds as shaded band
    fig_trend.add_trace(go.Scatter(
        x=pd.concat([df_item["wanted_date"], df_item["wanted_date"][::-1]]),
        y=pd.concat([df_item["upper_bound"], df_item["lower_bound"][::-1]]),
        fill="toself", fillcolor="rgba(0,103,160,0.08)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Forecast Confidence Band", showlegend=True,
    ))

    # Anomaly scatter overlay (colour = classification)
    for cls, colour in COLOR_MAP.items():
        sub = df_item[df_item["consensus_class"] == cls]
        if sub.empty:
            continue
        fig_trend.add_trace(go.Scatter(
            x=sub["wanted_date"], y=sub["sum_scan_cnt"],
            mode="markers", name=cls.capitalize(),
            marker=dict(color=colour, size=9, symbol="circle",
                        line=dict(color="white", width=1.5)),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Actual: %{y} units<br>"
                "Forecast: %{customdata[1]}<br>"
                "Variance: %{customdata[2]:+.1f}%<br>"
                "Sales Impact: $%{customdata[3]:,.2f}<extra></extra>"
            ),
            customdata=sub[["date_str","new_forecast","variance_pct",
                             "original_fcst_sales_lost"]].values,
        ))

    fig_trend.update_layout(
        height=360, margin=dict(t=10, b=10, l=0, r=0),
        paper_bgcolor="white", plot_bgcolor="white",
        legend=dict(orientation="h", y=1.08),
        xaxis=dict(showgrid=False, title=""),
        yaxis=dict(showgrid=True, gridcolor="#e8ecf0", title="Units"),
        font=dict(family="Arial, sans-serif"),
    )
    st.plotly_chart(fig_trend, use_container_width=True)

    # ── Row 2: Before vs After Forecast Correction + Pie ─────────────────────
    col_corr, col_pie = st.columns([3, 1])

    with col_corr:
        st.markdown('<div class="section-hdr">Forecast Correction: Original vs AI-Adjusted</div>',
                    unsafe_allow_html=True)

        fig_corr = go.Figure()

        fig_corr.add_trace(go.Scatter(
            x=df_item["wanted_date"], y=df_item["fcst_unstandardized"],
            name="Original Forecast", mode="lines",
            line=dict(color="#B0BEC5", width=2, dash="dot"),
        ))
        fig_corr.add_trace(go.Scatter(
            x=df_item["wanted_date"], y=df_item["new_forecast"],
            name="AI-Corrected Forecast", mode="lines",
            line=dict(color=SAMS_YELLOW, width=2.5),
        ))
        fig_corr.add_trace(go.Scatter(
            x=df_item["wanted_date"], y=df_item["sum_scan_cnt"],
            name="Actual Sold", mode="lines",
            line=dict(color=SAMS_BLUE, width=1.5, dash="dash"),
            opacity=0.7,
        ))

        # Highlight rows where correction changed the forecast
        changed = df_item[df_item["new_forecast"] != df_item["fcst_unstandardized"]]
        if not changed.empty:
            fig_corr.add_trace(go.Scatter(
                x=changed["wanted_date"],
                y=changed["new_forecast"],
                mode="markers", name="Correction Applied",
                marker=dict(color=SAMS_YELLOW, size=8, symbol="diamond",
                            line=dict(color=SAMS_DARK, width=1)),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Original: %{customdata[1]}<br>"
                    "Corrected: %{y}<br>"
                    "Model used: %{customdata[2]}<extra></extra>"
                ),
                customdata=changed[["date_str","fcst_unstandardized","selected_model"]].values,
            ))

        fig_corr.update_layout(
            height=320, margin=dict(t=10, b=10, l=0, r=0),
            paper_bgcolor="white", plot_bgcolor="white",
            legend=dict(orientation="h", y=1.1),
            xaxis=dict(showgrid=False, title=""),
            yaxis=dict(showgrid=True, gridcolor="#e8ecf0", title="Units"),
            font=dict(family="Arial, sans-serif"),
        )
        st.plotly_chart(fig_corr, use_container_width=True)

        # Stats on correction impact
        n_changed = len(changed)
        n_total_item = len(df_item)
        avg_orig = df_item["fcst_unstandardized"].mean()
        avg_new  = df_item["new_forecast"].mean()
        pct_chg  = (avg_new - avg_orig) / max(avg_orig, 1) * 100
        sc1, sc2, sc3 = st.columns(3)
        sc1.metric("Days Forecast Was Corrected",   f"{n_changed} / {n_total_item}")
        sc2.metric("Avg Original Forecast (units)", f"{avg_orig:.1f}")
        sc3.metric("Avg AI-Adjusted Forecast",      f"{avg_new:.1f}",
                   delta=f"{pct_chg:+.1f}% vs original")

    with col_pie:
        st.markdown('<div class="section-hdr">Order Status Mix</div>',
                    unsafe_allow_html=True)
        cc = df_raw["consensus_class"].value_counts().reset_index()
        cc.columns = ["class", "count"]
        fig_pie = px.pie(
            cc, values="count", names="class",
            color="class", color_discrete_map=COLOR_MAP,
            height=220,
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label",
                              textfont_size=11)
        fig_pie.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0))
        st.plotly_chart(fig_pie, use_container_width=True)

        # Model selection breakdown
        st.markdown('<div class="section-hdr">Model Selected</div>',
                    unsafe_allow_html=True)
        mc = df_raw["selected_model"].value_counts().reset_index()
        mc.columns = ["model","count"]
        fig_model = px.bar(mc, x="count", y="model", orientation="h",
                           color_discrete_sequence=[SAMS_BLUE], height=150)
        fig_model.update_layout(margin=dict(t=0,b=0,l=0,r=0),
                                 xaxis_title="", yaxis_title="",
                                 paper_bgcolor="white", plot_bgcolor="white")
        st.plotly_chart(fig_model, use_container_width=True)

    # ── Row 3: Latest Forecast Card + Alert Table ─────────────────────────────
    col_latest, col_alerts = st.columns([1, 3])

    with col_latest:
        st.markdown('<div class="section-hdr">Latest Day Forecast</div>',
                    unsafe_allow_html=True)
        latest_row = df_item.sort_values("wanted_date").iloc[-1]
        latest_date    = latest_row["date_str"]
        latest_fcst    = int(latest_row["new_forecast"])
        latest_orig    = int(latest_row["fcst_unstandardized"])
        latest_actual  = int(latest_row["sum_scan_cnt"])
        latest_model   = latest_row["selected_model"]
        latest_cls     = latest_row["consensus_class"]
        latest_holiday = bool(latest_row["is_holiday"])
        holiday_note   = "  HOLIDAY" if latest_holiday else ""
        chg_note = f"(was {latest_orig})" if latest_fcst != latest_orig else "(unchanged)"

        st.markdown(f"""
<div class="fcst-card">
  <h3>RECOMMENDED ORDER QTY{holiday_note}</h3>
  <div class="fcst-big">{latest_fcst}</div>
  <div class="fcst-item">units &mdash; {item_for_trend[:30]}</div>
  <div class="fcst-item">Date: {latest_date} | Model: {latest_model}</div>
  <div class="fcst-item">{chg_note}</div>
  <div style="margin-top:10px;background:rgba(255,255,255,.15);
              border-radius:6px;padding:6px 10px;font-size:.8rem;">
    Status: <b>{latest_cls.upper()}</b> &nbsp;|&nbsp;
    Actual sold: {latest_actual} units
  </div>
</div>""", unsafe_allow_html=True)

    with col_alerts:
        st.markdown('<div class="section-hdr">Active Order Alerts (Out-of-Bounds)</div>',
                    unsafe_allow_html=True)
        oor = df_raw[df_raw["within_bounds"] == 0].copy()
        if oor.empty:
            st.info("No out-of-bounds records found.")
        else:
            oor_disp = oor[[
                "date_str","item_desc","store_nbr","sum_scan_cnt","new_forecast",
                "fcst_unstandardized","variance_units","variance_pct",
                "consensus_class","severity","original_fcst_sales_lost",
                "is_holiday","selected_model"
            ]].copy()
            oor_disp.columns = [
                "Date","Item","Store","Actual Sold","AI Forecast",
                "Orig Forecast","Variance","Var%",
                "Status","Severity","Sales Gap ($)","Holiday","Model Used"
            ]
            oor_disp = oor_disp.sort_values("Sales Gap ($)")

            sev_bg = {
                "Critical": "background-color:#FFEBEE",
                "High":     "background-color:#FFF3E0",
                "Medium":   "background-color:#FFFDE7",
                "Low":      "background-color:#E8F5E9",
            }
            def highlight_row(row):
                bg = sev_bg.get(row["Severity"], "")
                return [bg] * len(row)

            st.dataframe(
                oor_disp.style
                    .apply(highlight_row, axis=1)
                    .format({"Var%": "{:+.1f}%", "Sales Gap ($)": "${:,.2f}"}),
                use_container_width=True, height=320,
            )

# ═════════════════════════════════════════════════════════════════════════════
# TAB 2 – AI ORDER ADVISOR
# ═════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### AI Order Advisor")
    st.markdown("<p style='color:black'>Ask about any item, trend, or ordering decision. Powered by local AI with your store's data.</p>", unsafe_allow_html=True)

    if not ollama_ok:
        st.info("AI is in rule-based mode. Install Ollama for richer responses.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    QUICK = [
        "Which items need an urgent order increase?",
        "What caused the recent forecast spike?",
        "Show me the worst forecast misses this week",
        "Which items are consistently over-ordered?",
        "What action should I take for under-forecasted items?",
    ]
    st.markdown("**Quick Questions:**")
    qcols = st.columns(len(QUICK))
    for i, q in enumerate(QUICK):
        lbl = q[:32] + "..." if len(q) > 32 else q
        if qcols[i].button(lbl, key=f"q{i}", use_container_width=True):
            st.session_state.messages.append({"role":"user","content":q})
            with st.spinner("Analysing store data..."):
                result = assistant.chat(q)
            st.session_state.messages.append({
                "role":"assistant","content":result["answer"],
                "sources":result.get("sources",[]),
                "elapsed":result.get("elapsed_sec",0),
                "llm":result.get("llm_used",False),
            })
            st.rerun()

    st.divider()
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(f'<span style="color:">{msg["content"]}</span>', unsafe_allow_html=True)
            if msg["role"] == "assistant":
                srcs  = msg.get("sources", [])
                _lbl  = "[AI]" if msg.get("llm") else "[Rule-based]"
                with st.expander(f"Sources: {len(srcs)} records | {msg.get('elapsed',0):.2f}s | {_lbl}"):
                    for s in srcs[:3]:
                        st.markdown(
                            f'''<div class="source-box">{s["content"][:220]}...</div>''',
                            unsafe_allow_html=True)

    if prompt := st.chat_input("Ask about ordering, anomalies, or item performance..."):
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(f'<span style="color:black">{prompt}</span>', unsafe_allow_html=True)
        with st.chat_message("assistant"):
            with st.spinner("Checking store data..."):
                result = assistant.chat(prompt)
            st.markdown(f'<span style="color:black">{result["answer"]}</span>', unsafe_allow_html=True)
            st.session_state.messages.append({
                "role":"assistant","content":result["answer"],
                "sources":result.get("sources",[]),
                "elapsed":result.get("elapsed_sec",0),
                "llm":result.get("llm_used",False),
            })
            _lbl2 = "[AI]" if result.get("llm_used") else "[Rule-based]"
            with st.expander(f"Sources | {result['elapsed_sec']:.2f}s | {_lbl2}"):
                for s in result.get("sources",[])[:3]:
                    st.markdown(
                        f'''<div class="source-box">{s["content"][:220]}...</div>''',
                        unsafe_allow_html=True)

    if st.button("Clear conversation"):
        st.session_state.messages = []
        assistant.pipeline.clear_history()
        st.rerun()

# ═════════════════════════════════════════════════════════════════════════════
# TAB 3 – ALERT EXPLORER
# ═════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### Alert Explorer")
    st.caption("Review individual anomalies, explain root causes, and get ordering recommendations.")

    sev_filter = st.selectbox("Show severity:", ["All","Critical","High","Medium","Low"])
    sev_order  = ["Critical","High","Medium","Low"]
    exp_df = df_raw[df_raw["within_bounds"] == 0].copy()
    if sev_filter != "All":
        exp_df = exp_df[exp_df["severity"].isin(sev_order[:sev_order.index(sev_filter)+1])]
    exp_df = exp_df.sort_values("wanted_date", ascending=False).reset_index(drop=True)

    if exp_df.empty:
        st.info("No alerts match this filter.")
    else:
        for idx, row in exp_df.head(30).iterrows():
            sev  = row.get("severity","Low")
            cls  = row.get("consensus_class","good")
            sign = "over-ordered" if cls == "over" else ("under-ordered" if cls == "under" else cls)
            arrow = "▲" if row["variance_units"] > 0 else "▼"
            lbl  = (f"{row['date_str']}  |  {row['item_desc']}  |  "
                    f"Store {row['store_nbr']}  |  "
                    f"{sign.upper()} {arrow}{abs(row['variance_pct']):.0f}%  |  "
                    f"{sev}")
            with st.expander(lbl):
                mc1,mc2,mc3 = st.columns(3)
                mc1.metric("Actual Units Sold",   int(row["sum_scan_cnt"]))
                mc2.metric("AI-Adjusted Forecast", int(row["new_forecast"]))
                mc3.metric("Original Forecast",   int(row["fcst_unstandardized"]),
                           delta=f"{int(row['new_forecast'])-int(row['fcst_unstandardized']):+d} correction")

                mc4,mc5,mc6 = st.columns(3)
                mc4.metric("Sales Gap",     f"${row['original_fcst_sales_lost']:,.2f}")
                mc5.metric("Model Used",    row["selected_model"])
                mc6.metric("Holiday",       "Yes" if row["is_holiday"] else "No")

                st.caption(
                    f"Prophet: {row['prophet_class']}  |  "
                    f"XGBoost: {row['xgboost_class']}  |  "
                    f"Original model: {row['unstd_class']}"
                )

                alert_d = {
                    "date":row["date_str"], "item":row["item_desc"],
                    "store":row["store_nbr"],
                    "actual_units":int(row["sum_scan_cnt"]),
                    "forecast_units":int(row["new_forecast"]),
                    "variance":int(row["variance_units"]),
                    "variance_pct":float(row["variance_pct"]),
                    "classification":cls,
                    "sales_impact":float(row["original_fcst_sales_lost"]),
                    "severity":sev,
                    "is_holiday":bool(row["is_holiday"]),
                    "selected_model":row["selected_model"],
                    "within_bounds":bool(row["within_bounds"]),
                    "prophet_class":row["prophet_class"],
                    "xgboost_class":row["xgboost_class"],
                }
                b1,b2 = st.columns(2)
                if b1.button("Explain Root Cause", key=f"exp_{idx}"):
                    with st.spinner("Analysing..."):
                        expl = assistant.explain(alert_d)
                    st.info(expl)
                if b2.button("Get Order Recommendation", key=f"rec_{idx}"):
                    with st.spinner("Generating recommendation..."):
                        rec = assistant.recommend(alert_d)
                    st.success(rec)

# ═════════════════════════════════════════════════════════════════════════════
# TAB 4 – SYSTEM HEALTH
# ═════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("### System Health")

    if st.button("Run Health Checks"):
        with st.spinner("Running..."):
            checks = assistant.run_health_checks()
        for c in checks:
            icon = "✅" if c["status"]=="PASS" else ("⚠️" if c["status"]=="WARN" else "❌")
            st.markdown(f"{icon} **{c['check']}** — {c['detail']}")

    st.divider()
    status = assistant.system_status()
    perf   = status["performance"]

    pc1,pc2,pc3,pc4 = st.columns(4)
    pc1.metric("Total Queries",  perf["total_queries"])
    pc2.metric("Avg Latency",    f"{perf['avg_latency_sec']}s")
    pc3.metric("P95 Latency",    f"{perf['p95_latency_sec']}s")
    pc4.metric("Error Rate",     f"{perf['error_rate_pct']}%")

    st.divider()
    st.markdown("#### Data Coverage")
    ds = status["data_summary"]
    dc1,dc2,dc3 = st.columns(3)
    dc1.metric("Total Records",  ds["total_rows"])
    dc2.metric("Unique Items",   len(ds["items"]))
    dc3.metric("Anomaly Records",ds["anomaly_rows"])

    st.markdown("**Classification Breakdown:**")
    st.bar_chart(pd.Series(ds["class_counts"]))

    st.markdown("#### Recent Query Log")
    recent = assistant.monitor.get_recent_queries(10)
    if recent:
        st.dataframe(pd.DataFrame(recent)[["ts","query","elapsed_sec","llm_used","error"]],
                     use_container_width=True)
    else:
        st.caption("No queries this session.")

    if st.button("Export Query Log"):
        p = assistant.monitor.export_log()
        st.success(f"Saved: {p}")
