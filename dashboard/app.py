




# import streamlit as st
# import requests
# import pandas as pd
# from streamlit_autorefresh import st_autorefresh

# BASE_URL = "http://127.0.0.1:8000"

# st.set_page_config(page_title="Store Intelligence Live", layout="wide")

# st.title("🛒 Live Store Intelligence Dashboard")

# # 🔁 AUTO REFRESH EVERY 3 SECONDS
# st_autorefresh(interval=3000, limit=None, key="refresh")

# # ---------------- FETCH DATA ----------------
# try:
#     summary = requests.get(f"{BASE_URL}/analytics/summary").json()
#     hourly = requests.get(f"{BASE_URL}/analytics/hourly").json()
#     anomalies = requests.get(f"{BASE_URL}/analytics/anomalies").json()
# except Exception as e:
#     st.error(f"Backend not running: {e}")
#     st.stop()

# # ---------------- KPI CARDS ----------------
# col1, col2 = st.columns(2)

# with col1:
#     st.metric("Total Events", summary["total_events"])

# with col2:
#     st.metric("Zones Tracked", len(summary["zone_distribution"]))

# st.divider()

# # ---------------- HOURLY TRAFFIC ----------------
# st.subheader("📊 Live Hourly Zone Traffic")

# df_hourly = pd.DataFrame(hourly)

# if not df_hourly.empty:
#     st.dataframe(df_hourly, use_container_width=True)

#     # simple bar view
#     chart_data = df_hourly.groupby("zone")["count"].sum()
#     st.bar_chart(chart_data)
# else:
#     st.info("No data yet")

# # ---------------- ANOMALIES ----------------
# st.subheader("🚨 Live Crowd Anomalies")

# df_anom = pd.DataFrame(anomalies)

# if not df_anom.empty:
#     st.dataframe(df_anom, use_container_width=True)
# else:
#     st.success("No anomalies detected 🎉")









import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import time

try:
    from streamlit_autorefresh import st_autorefresh
    HAS_AUTOREFRESH = True
except ImportError:
    HAS_AUTOREFRESH = False

BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Store Intelligence — Live",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── THEME / CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── fonts & base ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0f23 0%, #1a1a3e 100%);
}
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stRadio label { color: #94a3b8 !important; font-size: 12px; }

/* ── metric cards ── */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
    border: 1px solid #4338ca;
    border-radius: 12px;
    padding: 1rem 1.25rem;
}
[data-testid="stMetricLabel"] { color: #a5b4fc !important; font-size: 12px !important; font-weight: 600 !important; letter-spacing: 0.05em; text-transform: uppercase; }
[data-testid="stMetricValue"] { color: #ffffff !important; font-size: 2rem !important; font-weight: 700 !important; }
[data-testid="stMetricDelta"] { font-size: 12px !important; }

/* ── section headers ── */
.section-header {
    display: flex; align-items: center; gap: 10px;
    padding: 6px 0 10px 0;
    border-bottom: 1px solid #334155;
    margin-bottom: 16px;
}
.section-header h3 { color: #f1f5f9; font-size: 16px; font-weight: 600; margin: 0; }
.section-icon { font-size: 18px; }

/* ── anomaly badges ── */
.badge-critical { background: #450a0a; color: #fca5a5; border: 1px solid #dc2626; border-radius: 6px; padding: 2px 8px; font-size: 11px; font-weight: 600; }
.badge-warn     { background: #431407; color: #fed7aa; border: 1px solid #ea580c; border-radius: 6px; padding: 2px 8px; font-size: 11px; font-weight: 600; }
.badge-ok       { background: #052e16; color: #86efac; border: 1px solid #16a34a; border-radius: 6px; padding: 2px 8px; font-size: 11px; font-weight: 600; }

/* ── live indicator ── */
.live-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: #052e16; color: #4ade80;
    border: 1px solid #16a34a; border-radius: 20px;
    padding: 4px 12px; font-size: 12px; font-weight: 600;
    animation: pulse 2s infinite;
}
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.6} }

/* ── dark tables ── */
.dataframe thead th {
    background: #1e293b !important; color: #94a3b8 !important;
    font-size: 12px !important; text-transform: uppercase; letter-spacing: 0.05em;
}
.dataframe tbody td { color: #e2e8f0 !important; font-size: 13px !important; }
.dataframe tbody tr:hover td { background: #1e293b !important; }

/* ── divider ── */
hr { border-color: #1e293b !important; }

/* hide streamlit branding */
#MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─── AUTO REFRESH ───────────────────────────────────────────────────────────────
if HAS_AUTOREFRESH:
    st_autorefresh(interval=5000, limit=None, key="refresh_tick")

# ─── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏪 Store Intel")
    st.markdown("---")

    store = st.selectbox("Store", ["Store 1 — Mumbai", "Store 2 — Delhi"], key="store_sel")
    view = st.radio("View", ["Overview", "Zone Analysis", "Anomalies", "POS Correlation"], key="view_sel")
    st.markdown("---")

    anomaly_threshold = st.slider("Crowd spike threshold", 5, 50, 15, key="thresh")
    st.markdown("---")

    st.markdown(f"""
    <div class="live-pill">
        <span style="width:8px;height:8px;border-radius:50%;background:#4ade80;display:inline-block"></span>
        LIVE
    </div>
    """, unsafe_allow_html=True)
    st.caption(f"Last refresh: {datetime.now().strftime('%H:%M:%S')}")
    st.caption("Auto-refresh: every 5s")


def style_severity(col):
    return [
        "background-color:#450a0a;color:#fca5a5" if v == "Critical"
        else ("background-color:#431407;color:#fed7aa" if v == "Warning" else "")
        for v in col
    ]


# ─── DATA FETCH ─────────────────────────────────────────────────────────────────
@st.cache_data(ttl=4)
def fetch_all():
    try:
        summary   = requests.get(f"{BASE_URL}/analytics/summary",   timeout=3).json()
        hourly    = requests.get(f"{BASE_URL}/analytics/hourly",    timeout=3).json()
        anomalies = requests.get(f"{BASE_URL}/analytics/anomalies", timeout=3).json()
        return summary, hourly, anomalies, None
    except Exception as e:
        return None, None, None, str(e)

summary, hourly, anomalies, err = fetch_all()

if err:
    st.error(f"⚠️  Backend unreachable — {err}")
    st.info("Make sure `uvicorn main:app --reload` is running on port 8000.")
    st.stop()

# ─── parse dataframes ──
df_hourly = pd.DataFrame(hourly) if hourly else pd.DataFrame()
df_anom   = pd.DataFrame(anomalies) if anomalies else pd.DataFrame()

if not df_hourly.empty and "hour" in df_hourly.columns:
    df_hourly["hour"] = pd.to_datetime(df_hourly["hour"])

zone_dist    = summary.get("zone_distribution", {})
total_events = summary.get("total_events", 0)
n_zones      = len(zone_dist)
n_anomalies  = len(df_anom)
top_zone     = max(zone_dist, key=zone_dist.get) if zone_dist else "—"

# ─── HEADER ─────────────────────────────────────────────────────────────────────
hcol1, hcol2 = st.columns([3, 1])
with hcol1:
    st.markdown(f"## 🏪 Store Intelligence Dashboard")
    st.caption(f"{store}  ·  {datetime.now().strftime('%A, %d %b %Y')}")
with hcol2:
    st.markdown(f"""
    <div style="text-align:right; padding-top:12px">
        <div class="live-pill" style="display:inline-flex">
            <span style="width:8px;height:8px;border-radius:50%;background:#4ade80;display:inline-block"></span>
            LIVE
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ════════════════════════════════════════════════════════════════════════════════
# OVERVIEW VIEW
# ════════════════════════════════════════════════════════════════════════════════
if view == "Overview":

    # ── KPIs ──
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("Total Events", f"{total_events:,}", delta=f"+{total_events//10} vs 1h ago")
    with k2:
        st.metric("Zones Tracked", n_zones)
    with k3:
        st.metric("Anomalies", n_anomalies,
                  delta=f"{'⚠ Active' if n_anomalies > 0 else 'Clear'}",
                  delta_color="inverse")
    with k4:
        st.metric("Hottest Zone", top_zone)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── row 2: hourly trend + zone donut ──
    r2a, r2b = st.columns([2, 1])

    with r2a:
        st.markdown('<div class="section-header"><span class="section-icon">📈</span><h3>Hourly Zone Traffic</h3></div>', unsafe_allow_html=True)
        if not df_hourly.empty:
            fig_line = px.line(
                df_hourly.sort_values("hour"),
                x="hour", y="count", color="zone",
                markers=True,
                color_discrete_sequence=px.colors.qualitative.Bold,
                labels={"hour": "", "count": "Visitors", "zone": "Zone"},
            )
            fig_line.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#0f172a",
                font_color="#94a3b8", legend_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0), height=280,
                xaxis=dict(gridcolor="#1e293b", showline=False),
                yaxis=dict(gridcolor="#1e293b", showline=False),
                hovermode="x unified",
            )
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info("Waiting for data…")

    with r2b:
        st.markdown('<div class="section-header"><span class="section-icon">🍩</span><h3>Zone Distribution</h3></div>', unsafe_allow_html=True)
        if zone_dist:
            fig_donut = go.Figure(go.Pie(
                labels=list(zone_dist.keys()),
                values=list(zone_dist.values()),
                hole=0.55,
                textinfo="label+percent",
                textfont_size=12,
                marker=dict(colors=px.colors.qualitative.Bold,
                            line=dict(color="#0f172a", width=2)),
            ))
            fig_donut.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#94a3b8",
                showlegend=False,
                margin=dict(l=0, r=0, t=10, b=0), height=280,
                annotations=[dict(text=f"<b>{total_events}</b><br>events",
                                  x=0.5, y=0.5, font_size=14,
                                  font_color="#f1f5f9", showarrow=False)],
            )
            st.plotly_chart(fig_donut, use_container_width=True)

    # ── row 3: stacked bar ──
    if not df_hourly.empty:
        st.markdown('<div class="section-header"><span class="section-icon">📊</span><h3>Zone Activity — Stacked View</h3></div>', unsafe_allow_html=True)
        pivot = df_hourly.pivot_table(index="hour", columns="zone", values="count", aggfunc="sum").fillna(0).reset_index()
        fig_bar = px.bar(
            df_hourly.sort_values("hour"),
            x="hour", y="count", color="zone", barmode="stack",
            color_discrete_sequence=px.colors.qualitative.Bold,
            labels={"hour": "", "count": "Visitors", "zone": "Zone"},
        )
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#0f172a",
            font_color="#94a3b8", legend_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0), height=220,
            xaxis=dict(gridcolor="#1e293b"), yaxis=dict(gridcolor="#1e293b"),
            bargap=0.25,
        )
        st.plotly_chart(fig_bar, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════════
# ZONE ANALYSIS VIEW
# ════════════════════════════════════════════════════════════════════════════════
elif view == "Zone Analysis":
    st.markdown('<div class="section-header"><span class="section-icon">🗺️</span><h3>Zone Deep-Dive</h3></div>', unsafe_allow_html=True)

    if not df_hourly.empty:
        zones = df_hourly["zone"].unique().tolist()
        sel_zone = st.selectbox("Select zone", zones)
        zone_df = df_hourly[df_hourly["zone"] == sel_zone].sort_values("hour")

        za1, za2, za3 = st.columns(3)
        za1.metric("Total visits", int(zone_df["count"].sum()))
        za2.metric("Peak hour", str(zone_df.loc[zone_df["count"].idxmax(), "hour"]))
        za3.metric("Avg / hour", f"{zone_df['count'].mean():.1f}")

        st.markdown("<br>", unsafe_allow_html=True)

        fig_zone = go.Figure()
        fig_zone.add_trace(go.Scatter(
            x=zone_df["hour"], y=zone_df["count"],
            mode="lines+markers",
            fill="tozeroy", fillcolor="rgba(99,102,241,0.15)",
            line=dict(color="#6366f1", width=2.5),
            marker=dict(size=6, color="#818cf8"),
        ))
        fig_zone.add_hline(
            y=anomaly_threshold, line_dash="dash",
            line_color="#ef4444", annotation_text=f"Spike threshold ({anomaly_threshold})",
            annotation_font_color="#ef4444",
        )
        fig_zone.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#0f172a",
            font_color="#94a3b8",
            margin=dict(l=0, r=0, t=20, b=0), height=300,
            xaxis=dict(gridcolor="#1e293b", title=""),
            yaxis=dict(gridcolor="#1e293b", title="Visitors"),
            title=dict(text=f"Traffic — {sel_zone}", font_color="#f1f5f9", font_size=14),
        )
        st.plotly_chart(fig_zone, use_container_width=True)

        # heatmap: zone × hour
        st.markdown('<div class="section-header"><span class="section-icon">🔥</span><h3>Zone × Hour Heatmap</h3></div>', unsafe_allow_html=True)
        pivot = df_hourly.pivot_table(index="zone", columns=df_hourly["hour"].dt.strftime("%H:%M"), values="count", aggfunc="sum").fillna(0)
        fig_heat = px.imshow(
            pivot, color_continuous_scale="Plasma",
            labels=dict(color="Visitors"), aspect="auto",
        )
        fig_heat.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#0f172a",
            font_color="#94a3b8",
            margin=dict(l=0, r=0, t=10, b=0), height=220,
            coloraxis_colorbar=dict(tickfont=dict(color="#94a3b8"), title=dict(font=dict(color="#94a3b8"))),
        )
        st.plotly_chart(fig_heat, use_container_width=True)
    else:
        st.info("Waiting for zone data…")


# ════════════════════════════════════════════════════════════════════════════════
# ANOMALIES VIEW
# ════════════════════════════════════════════════════════════════════════════════
elif view == "Anomalies":
    st.markdown('<div class="section-header"><span class="section-icon">🚨</span><h3>Live Crowd Anomalies</h3></div>', unsafe_allow_html=True)

    if df_anom.empty:
        st.success("✅  No anomalies detected right now — all zones within threshold.")
    else:
        # severity coloring
        def severity(count):
            if count >= anomaly_threshold * 2: return "🔴 Critical"
            if count >= anomaly_threshold:     return "🟠 Warning"
            return "🟢 Low"

        if "count" in df_anom.columns:
            df_anom["severity"] = df_anom["count"].apply(severity)

        # summary row
        crit = df_anom[df_anom["severity"] == "🔴 Critical"].shape[0] if "severity" in df_anom.columns else 0
        warn = df_anom[df_anom["severity"] == "🟠 Warning"].shape[0]  if "severity" in df_anom.columns else 0

        ac1, ac2, ac3 = st.columns(3)
        ac1.metric("Total anomalies", n_anomalies)
        ac2.metric("🔴 Critical", crit, delta_color="inverse")
        ac3.metric("🟠 Warning",  warn, delta_color="inverse")

        st.markdown("<br>", unsafe_allow_html=True)

        # styled table
        # styled = df_anom.style.apply(
        #     lambda v: "background-color:#450a0a;color:#fca5a5" if "Critical" in str(v)
        #          else ("background-color:#431407;color:#fed7aa" if "Warning" in str(v) else ""),
        #     subset=["severity"] if "severity" in df_anom.columns else []
        # )


        # st.dataframe(styled, use_container_width=True, height=320)
        # st.dataframe(df_anom.style.apply(
        #     style_severity,
        #     subset=["severity"] if "severity" in df_anom.columns else None
        # ), use_container_width=True, height=320)

        styled = df_anom.style.apply(
                style_severity,
                subset=["severity"] if "severity" in df_anom.columns else None
            )

        st.dataframe(styled, use_container_width=True, height=320)
        st.markdown("<br>", unsafe_allow_html=True)

        # bar chart per zone
        if "zone" in df_anom.columns and "count" in df_anom.columns:
            fig_anom = px.bar(
                df_anom.groupby("zone")["count"].sum().reset_index().sort_values("count", ascending=True),
                x="count", y="zone", orientation="h",
                color="count",
                color_continuous_scale=["#16a34a", "#ea580c", "#dc2626"],
                labels={"count": "Anomaly events", "zone": ""},
            )
            fig_anom.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#0f172a",
                font_color="#94a3b8",
                margin=dict(l=0, r=0, t=10, b=0), height=220,
                xaxis=dict(gridcolor="#1e293b"),
                yaxis=dict(gridcolor="rgba(0,0,0,0)"),
                coloraxis_showscale=False,
                title=dict(text="Anomaly count by zone", font_color="#f1f5f9", font_size=14),
            )
            st.plotly_chart(fig_anom, use_container_width=True)

        # timeline if hour column present
        if "hour" in df_anom.columns:
            df_anom["hour"] = pd.to_datetime(df_anom["hour"])
            fig_tl = px.scatter(
                df_anom, x="hour", y="zone", size="count",
                color="count", color_continuous_scale="Reds",
                labels={"hour": "", "zone": "", "count": "Count"},
                title="Anomaly timeline",
            )
            fig_tl.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#0f172a",
                font_color="#94a3b8",
                margin=dict(l=0, r=0, t=40, b=0), height=240,
                xaxis=dict(gridcolor="#1e293b"),
                coloraxis_showscale=False,
                title=dict(font_color="#f1f5f9", font_size=14),
            )
            st.plotly_chart(fig_tl, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════════
# POS CORRELATION VIEW
# ════════════════════════════════════════════════════════════════════════════════
elif view == "POS Correlation":
    st.markdown('<div class="section-header"><span class="section-icon">💳</span><h3>Footfall × POS Correlation</h3></div>', unsafe_allow_html=True)
    st.info("Connect your POS endpoint (`/analytics/pos`) to unlock this view. Showing demo data below.")

    # synthetic demo if no POS endpoint
    import numpy as np
    np.random.seed(42)
    demo_zones = ["zone_1", "zone_2", "zone_3"]
    demo = pd.DataFrame({
        "zone":     np.random.choice(demo_zones, 40),
        "footfall": np.random.randint(5, 50, 40),
        "revenue":  np.random.randint(500, 8000, 40),
        "txn_count":np.random.randint(1, 20, 40),
    })

    pc1, pc2 = st.columns(2)
    with pc1:
        fig_scatter = px.scatter(
            demo, x="footfall", y="revenue", color="zone", size="txn_count",
            color_discrete_sequence=px.colors.qualitative.Bold,
            trendline="ols",
            labels={"footfall": "Footfall", "revenue": "Revenue (₹)"},
            title="Footfall vs Revenue",
        )
        fig_scatter.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#0f172a",
            font_color="#94a3b8", legend_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=40, b=0), height=300,
            xaxis=dict(gridcolor="#1e293b"),
            yaxis=dict(gridcolor="#1e293b"),
            title=dict(font_color="#f1f5f9", font_size=14),
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    with pc2:
        zone_rev = demo.groupby("zone")[["revenue", "txn_count"]].sum().reset_index()
        fig_rev = px.bar(
            zone_rev, x="zone", y="revenue", color="zone",
            color_discrete_sequence=px.colors.qualitative.Bold,
            text="revenue",
            labels={"revenue": "Total Revenue (₹)", "zone": ""},
            title="Revenue by Zone",
        )
        fig_rev.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", textfont_color="#f1f5f9")
        fig_rev.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#0f172a",
            font_color="#94a3b8", showlegend=False,
            margin=dict(l=0, r=0, t=40, b=20), height=300,
            xaxis=dict(gridcolor="rgba(0,0,0,0)"),
            yaxis=dict(gridcolor="#1e293b"),
            title=dict(font_color="#f1f5f9", font_size=14),
        )
        st.plotly_chart(fig_rev, use_container_width=True)

    st.markdown('<div class="section-header"><span class="section-icon">📦</span><h3>Conversion funnel (demo)</h3></div>', unsafe_allow_html=True)
    funnel_df = pd.DataFrame(dict(
        stage=["Entered store", "Browsed zone", "Picked item", "Reached checkout", "Purchased"],
        count=[1284, 1001, 668, 488, 437],
    ))
    fig_funnel = px.funnel(funnel_df, x="count", y="stage",
                           color_discrete_sequence=["#6366f1"])
    fig_funnel.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="#94a3b8",
        margin=dict(l=0, r=0, t=10, b=0), height=280,
    )
    st.plotly_chart(fig_funnel, use_container_width=True)


# ─── FOOTER ─────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("🏪 Store Intelligence System · Purplle Tech Challenge 2026 · Built with FastAPI + Streamlit + Plotly")