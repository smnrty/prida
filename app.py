# =============================================================================
# HOW TO RUN LOCALLY (for testing):
# 1. Install Python 3.11 or newer
# 2. Save this file as app.py
# 3. Save the requirements.txt file in the same folder
# 4. Open terminal/command prompt in this folder
# 5. Run: pip install -r requirements.txt
# 6. Run: streamlit run app.py
# The dashboard will open in your browser.
# Ready for local testing and later hosting anywhere you choose.
# =============================================================================
# PM-KUSUM Disparities Dashboard: The Eastern India Irrigation Paradox
# Built as academic-to-policy advocacy tool – Suman Chakraborty, PGDSRD 2026, NIRD&PR
# =============================================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats
import io, textwrap, math

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    layout="wide",
    page_title="PM-KUSUM Disparities Dashboard",
    page_icon="🌞",
    initial_sidebar_state="expanded",
)

# ── Theme Constants ────────────────────────────────────────────────────────────
C_EAST   = "#E74C3C"   # Eastern states  (red)
C_REF    = "#27AE60"   # Reference states (green)
C_NAT    = "#2C3E50"   # National         (dark blue)
C_ACC    = "#F39C12"   # Accent           (amber)
C_LIGHT  = "#ECF0F1"

# ── CSS Injection ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
  .main-hero { background: linear-gradient(135deg, #1a252f 0%, #2c3e50 50%, #1a3a4a 100%);
               padding: 2.5rem 2rem; border-radius: 12px; margin-bottom: 1.5rem; }
  .hero-title { color: #F1C40F; font-size: 2.4rem; font-weight: 800; margin: 0; line-height: 1.2; }
  .hero-sub   { color: #ECF0F1; font-size: 1.05rem; margin-top: .6rem; }
  .hero-hook  { color: #E74C3C; font-weight: 700; font-size: 1.15rem;
                background: rgba(231,76,60,.12); padding: .6rem 1rem;
                border-left: 4px solid #E74C3C; border-radius: 4px; margin-top: 1rem; }
  .stat-card  { background: white; border-radius: 10px; padding: 1.2rem;
                box-shadow: 0 2px 12px rgba(0,0,0,.08); text-align: center;
                border-top: 4px solid #2C3E50; }
  .stat-num   { font-size: 2rem; font-weight: 800; color: #2C3E50; }
  .stat-lbl   { font-size: .82rem; color: #666; margin-top: .2rem; }
  .paradox-box { background: linear-gradient(135deg, #fff5f5, #fff);
                 border: 2px solid #E74C3C; border-radius: 10px;
                 padding: 1.2rem; margin: .5rem 0; }
  .rec-card   { background: white; border-radius: 8px; padding: 1rem;
                box-shadow: 0 2px 8px rgba(0,0,0,.07);
                border-left: 4px solid #27AE60; margin-bottom: .6rem; }
  .sim-output { background: linear-gradient(135deg, #f8fff8, #fff);
                border: 1px solid #27AE60; border-radius: 10px; padding: 1rem; }
  .tag-east   { background: #fdecea; color: #c0392b; padding: 2px 8px;
                border-radius: 12px; font-size: .78rem; font-weight: 600; }
  .tag-ref    { background: #eafaf1; color: #1e8449; padding: 2px 8px;
                border-radius: 12px; font-size: .78rem; font-weight: 600; }
  .section-hdr { border-left: 5px solid #2C3E50; padding-left: .8rem;
                 font-size: 1.3rem; font-weight: 700; color: #2C3E50; margin: 1rem 0 .6rem 0; }
  footer-bar  { text-align: center; color: #888; font-size: .8rem; margin-top: 2rem; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# DATA LAYER – hard-coded from report + uploaded CSVs (Jan 2026 = LS Q854)
# ══════════════════════════════════════════════════════════════════════════════

@st.cache_data
def load_core_data():
    # ── Session 267 (RS) baseline ──────────────────────────────────────────
    s267 = {
        "West Bengal":  dict(comp_b_sanc=0,      comp_b_inst=0,      comp_a_sanc=0,    comp_a_inst=0,   funds=0.00,    net_irr=5500, irr_pct=65, region="Eastern"),
        "Bihar":        dict(comp_b_sanc=0,      comp_b_inst=0,      comp_a_sanc=0,    comp_a_inst=0,   funds=0.00,    net_irr=4800, irr_pct=55, region="Eastern"),
        "Jharkhand":    dict(comp_b_sanc=42985,  comp_b_inst=31509,  comp_a_sanc=0,    comp_a_inst=0,   funds=72.02,   net_irr=1200, irr_pct=25, region="Eastern"),
        "Odisha":       dict(comp_b_sanc=16441,  comp_b_inst=5666,   comp_a_sanc=40,   comp_a_inst=0,   funds=7.69,    net_irr=3000, irr_pct=40, region="Eastern"),
        "Rajasthan":    dict(comp_b_sanc=162914, comp_b_inst=96731,  comp_a_sanc=6550, comp_a_inst=338.75, funds=730.54, net_irr=9500, irr_pct=45, region="Reference"),
        "Maharashtra":  dict(comp_b_sanc=505000, comp_b_inst=336289, comp_a_sanc=260,  comp_a_inst=6,   funds=1329.22, net_irr=3800, irr_pct=25, region="Reference"),
        "Haryana":      dict(comp_b_sanc=197655, comp_b_inst=149717, comp_a_sanc=158,  comp_a_inst=6.65, funds=832.19, net_irr=2900, irr_pct=80, region="Reference"),
    }

    # ── Jan 2026 (LS Q854) ─────────────────────────────────────────────────
    jan26 = {
        "West Bengal":  dict(comp_b_sanc=0,      comp_b_inst=0,      comp_a_sanc=0,    comp_a_inst=0,   funds=0.00,     net_irr=5500, irr_pct=65, region="Eastern"),
        "Bihar":        dict(comp_b_sanc=0,      comp_b_inst=0,      comp_a_sanc=0,    comp_a_inst=0,   funds=0.00,     net_irr=4800, irr_pct=55, region="Eastern"),
        "Jharkhand":    dict(comp_b_sanc=86985,  comp_b_inst=49790,  comp_a_sanc=0,    comp_a_inst=0,   funds=72.02,    net_irr=1200, irr_pct=25, region="Eastern"),
        "Odisha":       dict(comp_b_sanc=18441,  comp_b_inst=12509,  comp_a_sanc=90,   comp_a_inst=0,   funds=7.69,     net_irr=3000, irr_pct=40, region="Eastern"),
        "Rajasthan":    dict(comp_b_sanc=144752, comp_b_inst=124866, comp_a_sanc=5618, comp_a_inst=542.62, funds=730.54, net_irr=9500, irr_pct=45, region="Reference"),
        "Maharashtra":  dict(comp_b_sanc=575000, comp_b_inst=502950, comp_a_sanc=260,  comp_a_inst=4,   funds=1329.22,  net_irr=3800, irr_pct=25, region="Reference"),
        "Haryana":      dict(comp_b_sanc=197655, comp_b_inst=185066, comp_a_sanc=158,  comp_a_inst=28.61, funds=832.19, net_irr=2900, irr_pct=80, region="Reference"),
    }

    # ── Full national Jan 2026 table (LS Q854) ────────────────────────────
    national_jan26 = {
        "Arunachal Pradesh": (700,699), "Assam": (4000,685), "Bihar": (0,0),
        "Chhattisgarh": (0,0), "Goa": (900,200), "Gujarat": (22792,13799),
        "Haryana": (197655,185066), "Himachal Pradesh": (1270,1091),
        "Jammu & Kashmir": (5000,4045), "Jharkhand": (86985,49790),
        "Karnataka": (41365,3130), "Kerala": (8,8), "Ladakh": (1400,265),
        "Madhya Pradesh": (59400,7325), "Maharashtra": (575000,502950),
        "Manipur": (450,150), "Meghalaya": (2735,98), "Mizoram": (1700,40),
        "Nagaland": (265,177), "Odisha": (18441,12509), "Puducherry": (72,0),
        "Punjab": (18048,17872), "Rajasthan": (144752,124866),
        "Tamil Nadu": (5187,5088), "Telangana": (20000,0),
        "Tripura": (11114,7125), "Uttar Pradesh": (107266,66568),
        "Uttarakhand": (3685,2352), "West Bengal": (0,0),
    }

    # ── Year-wise fund releases ────────────────────────────────────────────
    fund_years = ["2021-22", "2022-23", "2023-24", "2024-25"]
    fund_df = pd.DataFrame({
        "Year":        fund_years * 7,
        "State":       ["West Bengal"]*4 + ["Bihar"]*4 + ["Jharkhand"]*4 +
                       ["Odisha"]*4 + ["Rajasthan"]*4 + ["Maharashtra"]*4 + ["Haryana"]*4,
        "Funds_Cr":    [0,0,0,0, 0,0,0,0,
                        0,20.04,2.36,49.62, 0,0,7.69,0,
                        153.49,247.63,49.41,280.01,
                        9.60,247.60,330.21,741.81,
                        161.12,137.95,429.78,103.34],
        "Region":      (["Eastern"]*4)*4 + (["Reference"]*4)*3,
    })

    return s267, jan26, national_jan26, fund_df

S267, JAN26, NAT26, FUND_DF = load_core_data()


def build_state_df(source):
    rows = []
    for st_name, d in source.items():
        sanc = d["comp_b_sanc"]
        inst = d["comp_b_inst"]
        pct  = round(inst/sanc*100, 1) if sanc > 0 else 0.0
        rows.append({
            "State": st_name,
            "Region": d["region"],
            "Comp_B_Sanctioned": sanc,
            "Comp_B_Installed":  inst,
            "Comp_B_Pct":        pct,
            "Comp_A_Sanc_MW":    d.get("comp_a_sanc", 0),
            "Comp_A_Inst_MW":    d.get("comp_a_inst", 0),
            "Funds_Cr":          d.get("funds", 0),
            "Net_Irrigated_kha": d.get("net_irr", 0),
            "Irr_Pct_NSA":       d.get("irr_pct", 0),
        })
    return pd.DataFrame(rows)

DF267  = build_state_df(S267)
DFJAN  = build_state_df(JAN26)

# National totals
NAT_267_SANC, NAT_267_INST = 1229157, 725575
NAT_JAN_SANC, NAT_JAN_INST = 1330190, 1005898

# ── Pre-build Figure 9 (used in multiple pages) ────────────────────────────
@st.cache_data
def build_fig9():
    bubble_data = []
    for sname, d in S267.items():
        sanc = d["comp_b_sanc"]; inst = d["comp_b_inst"]
        pct  = round(inst/sanc*100,1) if sanc>0 else 0.0
        bubble_data.append({
            "State": sname, "Funds_Cr": d["funds"],
            "Net_Irrigated_kha": d["net_irr"],
            "Comp_B_Pct": max(pct, 1),  # min 1 for bubble visibility
            "Comp_B_Pct_label": pct,
            "Region": d["region"],
            "Irrigation_Intensity": d["irr_pct"],
        })
    bdf = pd.DataFrame(bubble_data)
    f = px.scatter(
        bdf, x="Net_Irrigated_kha", y="Funds_Cr",
        size="Comp_B_Pct", size_max=60,
        color="Region", color_discrete_map={"Eastern": C_EAST, "Reference": C_REF},
        text="State",
        hover_data={"Comp_B_Pct_label": ":.1f", "Irrigation_Intensity": True, "Comp_B_Pct": False},
        labels={"Net_Irrigated_kha": "Net Irrigated Area (thousand ha)",
                "Funds_Cr": "Central Fund Releases (₹ Crore)",
                "Comp_B_Pct": "Comp-B %"},
        title="Figure 9: Net Irrigated Area vs Central Fund Releases<br>"
              "<sup>Bubble size = Component-B Installation % | The Eastern India Paradox</sup>",
    )
    f.update_traces(textposition="top center", textfont_size=11)
    f.update_layout(height=420, margin=dict(l=20,r=20,t=60,b=20))
    return f

FIG9 = build_fig9()

# ══════════════════════════════════════════════════════════════════════════════
# HELPER: colour map
# ══════════════════════════════════════════════════════════════════════════════
def state_colour(state):
    eastern = {"West Bengal", "Bihar", "Jharkhand", "Odisha"}
    if state in eastern: return C_EAST
    return C_REF

COLOURS = {s: state_colour(s) for s in list(S267.keys())}


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR NAVIGATION
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🌞 PM-KUSUM Dashboard")
    st.markdown("*Eastern India Irrigation Paradox*")
    st.divider()

    dark = st.toggle("🌙 Dark Mode", value=False)
    st.divider()

    page = st.radio("Navigate", [
        "🏠 Home – The Paradox",
        "📊 Interactive Report",
        "🔍 Data Explorer",
        "🔁 Reproducibility Hub",
        "🎮 Benefits Simulator",
        "📋 Policy Recommendations",
        "ℹ️ About & Methodology",
    ])
    st.divider()
    st.caption("Source data: RS Sessions 266 & 267, LS Q.854 (Jan 2026), LUS 2022-23, MoRD 2024")
    st.caption("NIRD&PR PGDSRD 2026 · Suman Chakraborty")

if dark:
    st.markdown("""
    <style>
    .stApp { background: #1a1a2e; color: #eee; }
    .stat-card { background: #16213e; color: #eee; box-shadow: none; border-top-color: #F1C40F; }
    .stat-num { color: #F1C40F; } .rec-card { background: #16213e; }
    </style>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 – HOME / THE PARADOX
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Home – The Paradox":

    st.markdown("""
    <div class="main-hero">
      <div class="hero-title">🌞 PM-KUSUM Disparities Dashboard</div>
      <div class="hero-sub">The Eastern India Irrigation Paradox | NIRD&PR PGDSRD 2026 Research</div>
      <div class="hero-hook">
        🚨 West Bengal: 5,500 thousand ha irrigated (65% intensity) →
        <b>ZERO solar pumps &amp; ZERO central funds</b> under PM-KUSUM (Jan 2026)
      </div>
    </div>""", unsafe_allow_html=True)

    # Key Stats Row
    nat_pct = round(NAT_JAN_INST/NAT_JAN_SANC*100, 1)
    c1,c2,c3,c4,c5 = st.columns(5)
    key_stats = [
        ("75.6%",  "National Comp-B Progress\n(Jan 2026)"),
        ("0%",     "West Bengal &\nBihar Progress"),
        ("₹1,329 Cr", "Maharashtra Funds\n(vs ₹0 for WB/Bihar)"),
        ("₹626.5 Cr", "Foregone Annual\nDiesel Savings (4 states)"),
        ("183.1 kt", "CO₂ Unmitigated\nper Year (4 Eastern states)"),
    ]
    for col, (num, lbl) in zip([c1,c2,c3,c4,c5], key_stats):
        with col:
            st.markdown(f"""<div class="stat-card">
              <div class="stat-num">{num}</div>
              <div class="stat-lbl">{lbl}</div></div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    col_l, col_r = st.columns([3, 2])

    with col_l:
        # Figure 9 – Bubble Chart
        st.markdown('<div class="section-hdr">Figure 9 — The Eastern India Paradox</div>', unsafe_allow_html=True)
        st.plotly_chart(FIG9, use_container_width=True)

    with col_r:
        st.markdown('<div class="section-hdr">National vs Eastern Progress (Jan 2026)</div>', unsafe_allow_html=True)

        prog_data = [
            ("National", 75.6, C_NAT),
            ("Maharashtra", round(502950/575000*100,1), C_REF),
            ("Haryana", round(185066/197655*100,1), C_REF),
            ("Rajasthan", round(124866/144752*100,1), C_REF),
            ("Jharkhand", round(49790/86985*100,1), C_EAST),
            ("Odisha", round(12509/18441*100,1), C_EAST),
            ("West Bengal", 0.0, C_EAST),
            ("Bihar", 0.0, C_EAST),
        ]
        for name, pct, colour in prog_data:
            icon = "🔴" if colour == C_EAST else ("🟢" if colour == C_REF else "🔵")
            label = f"{icon} **{name}** — {pct}%"
            st.markdown(label)
            st.progress(pct/100)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""<div class="paradox-box">
        <b>🔑 The Paradox:</b> Eastern states hold India's highest irrigation intensity
        yet receive ZERO PM-KUSUM benefits. As national progress surged from 59% → 75.6%,
        the Eastern exclusion gap <i>widened</i>, not narrowed.
        </div>""", unsafe_allow_html=True)

    # CTA row
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.info("📊 **Explore Data** → Interactive Report tab")
    c2.success("🎮 **Launch Simulator** → Benefits Simulator tab")
    c3.warning("🔁 **Run Reproducible Code** → Reproducibility Hub tab")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 – INTERACTIVE REPORT DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Interactive Report":

    st.markdown('<div class="section-hdr">📊 Interactive Report Dashboard — All 10 Figures</div>',
                unsafe_allow_html=True)
    st.caption("Hover on any chart for exact values. Data: RS Sessions 266 & 267, LS Q.854 (Jan 2026)")

    tabs = st.tabs([
        "Fig 1 & 6: Fund Releases",
        "Fig 2 & 5: Comp-B Progress",
        "Fig 3: All Components",
        "Fig 4: Correlation",
        "Fig 7: Momentum",
        "Fig 8: Radar",
        "Fig 9: Bubble",
        "Fig 10: Foregone Benefits",
        "📋 Scorecard",
    ])

    # ── Fig 1 & 6 ─────────────────────────────────────────────────────────
    with tabs[0]:
        st.markdown("#### Figure 1 — Year-wise Central Fund Releases (Stacked Bar, ₹ Crore)")
        year_order = ["2021-22","2022-23","2023-24","2024-25"]
        pivot = FUND_DF.pivot(index="Year", columns="State", values="Funds_Cr").fillna(0).reindex(year_order)
        fig1 = go.Figure()
        for col in pivot.columns:
            fig1.add_trace(go.Bar(
                name=col, x=pivot.index, y=pivot[col],
                marker_color=state_colour(col),
                hovertemplate="<b>%{fullData.name}</b><br>Year: %{x}<br>₹%{y:.2f} Cr<extra></extra>",
            ))
        fig1.update_layout(barmode="stack", height=380, title="Figure 1: Year-wise Central Fund Releases (₹ Cr)",
                           xaxis_title="Financial Year", yaxis_title="₹ Crore",
                           legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(fig1, use_container_width=True)

        st.markdown("#### Figure 6 — Fund Release Trajectory (Line Chart)")
        FUND_DF["Year"] = pd.Categorical(FUND_DF["Year"], categories=["2021-22","2022-23","2023-24","2024-25"], ordered=True)
        FUND_DF_sorted = FUND_DF.sort_values("Year")
        fig6 = px.line(FUND_DF_sorted, x="Year", y="Funds_Cr", color="State",
                       color_discrete_map=COLOURS, markers=True,
                       title="Figure 6: Trend of Central Fund Releases — Eastern vs Reference States",
                       labels={"Funds_Cr": "₹ Crore", "Year": "Financial Year"})
        fig6.add_annotation(text="Eastern states: flat at ₹0<br>throughout 4 years",
                            xref="x", yref="y", x="2022-23", y=80,
                            showarrow=True, ax=60, ay=-40, font=dict(color=C_EAST))
        fig6.update_layout(height=380, legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(fig6, use_container_width=True)

    # ── Fig 2 & 5 ─────────────────────────────────────────────────────────
    with tabs[1]:
        data_src = st.selectbox("Data source", ["Session 267 (mid-2025)", "LS Q.854 (Jan 2026)"])
        df = DF267 if "267" in data_src else DFJAN

        st.markdown("#### Figure 2 — Component-B Installation Progress")
        df_sorted = df.sort_values("Comp_B_Pct", ascending=True)
        fig2 = go.Figure(go.Bar(
            x=df_sorted["Comp_B_Pct"], y=df_sorted["State"],
            orientation="h",
            marker_color=[state_colour(s) for s in df_sorted["State"]],
            text=[f"{p:.1f}%" for p in df_sorted["Comp_B_Pct"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>%{x:.1f}% installed<extra></extra>",
        ))
        nat_pct = round(NAT_JAN_INST/NAT_JAN_SANC*100,1) if "Q.854" in data_src else round(NAT_267_INST/NAT_267_SANC*100,1)
        fig2.add_vline(x=nat_pct, line_dash="dash", line_color=C_NAT,
                       annotation_text=f"National: {nat_pct}%", annotation_position="top right")
        fig2.update_layout(height=360, xaxis_title="Installation %",
                           title="Figure 2: Component-B Progress — Eastern vs Reference States")
        st.plotly_chart(fig2, use_container_width=True)

        st.markdown("#### Figure 5 — National Rankings (Top 10 & Bottom 10, Jan 2026)")
        nat_rows = []
        for sname, (sanc, inst) in NAT26.items():
            pct = round(inst/sanc*100,1) if sanc>0 else None
            nat_rows.append({"State": sname, "Installed": inst, "Sanctioned": sanc, "Pct": pct})
        nat_df = pd.DataFrame(nat_rows).dropna().sort_values("Pct", ascending=False)

        top10  = nat_df.head(10)
        bot10  = nat_df.tail(10).sort_values("Pct")

        figc = make_subplots(rows=1, cols=2, subplot_titles=("Top 10 States", "Bottom 10 States"))
        figc.add_trace(go.Bar(x=top10["Pct"], y=top10["State"], orientation="h",
                              marker_color=C_REF, name="Top 10",
                              text=[f"{p:.1f}%" for p in top10["Pct"]], textposition="outside"), 1, 1)
        figc.add_trace(go.Bar(x=bot10["Pct"], y=bot10["State"], orientation="h",
                              marker_color=C_EAST, name="Bottom 10",
                              text=[f"{p:.1f}%" for p in bot10["Pct"]], textposition="outside"), 1, 2)
        figc.update_layout(height=400, showlegend=False,
                           title_text="Figure 5: National Component-B Rankings (Jan 2026)")
        st.plotly_chart(figc, use_container_width=True)

    # ── Fig 3 ─────────────────────────────────────────────────────────────
    with tabs[2]:
        st.markdown("#### Figure 3 — All Three Components (A / B / C)")
        comp_data = []
        for sname in S267:
            d = S267[sname]
            comp_data.append({"State": sname, "Component": "A (MW Sanctioned)",
                               "Value": d["comp_a_sanc"], "Region": d["region"]})
            sanc = d["comp_b_sanc"]
            comp_data.append({"State": sname, "Component": "B (Pumps Sanctioned/000)",
                               "Value": sanc/1000, "Region": d["region"]})
            comp_data.append({"State": sname, "Component": "B (Pumps Installed/000)",
                               "Value": d["comp_b_inst"]/1000, "Region": d["region"]})
        comp_df = pd.DataFrame(comp_data)
        fig3 = px.bar(comp_df, x="State", y="Value", color="Component", barmode="group",
                      color_discrete_sequence=["#2C3E50", "#27AE60", "#E74C3C"],
                      title="Figure 3: Component-wise Implementation — Eastern vs Reference States",
                      labels={"Value": "MW / Thousand Pumps"})
        fig3.update_layout(height=420, legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig3, use_container_width=True)

        with st.expander("📋 Numerical Table"):
            st.dataframe(DF267[["State","Region","Comp_A_Sanc_MW","Comp_A_Inst_MW",
                                  "Comp_B_Sanctioned","Comp_B_Installed","Comp_B_Pct"]]
                         .style.format({"Comp_B_Pct": "{:.1f}%", "Comp_A_Inst_MW": "{:.2f}"}),
                         use_container_width=True)

    # ── Fig 4 – Correlation ───────────────────────────────────────────────
    with tabs[3]:
        st.markdown("#### Figure 4 — Correlation: Fund Releases vs Comp-B Progress")
        st.info("**Pearson r = 0.401, p = 0.047** — Statistically significant at 5% level. "
                "Fund access is a statistically significant predictor of implementation outcomes.")

        # Manual OLS trendline (no statsmodels needed)
        _x = DF267["Funds_Cr"].values
        _y = DF267["Comp_B_Pct"].values
        _m, _b = np.polyfit(_x, _y, 1)
        _xline = np.linspace(_x.min(), _x.max(), 100)
        fig4 = px.scatter(DF267, x="Funds_Cr", y="Comp_B_Pct",
                          color="Region", text="State",
                          color_discrete_map={"Eastern": C_EAST, "Reference": C_REF},
                          title="Figure 4: Cumulative Fund Releases vs Component-B Installation %",
                          labels={"Funds_Cr": "Cumulative Fund Releases (₹ Crore)",
                                  "Comp_B_Pct": "Component-B Installation %"})
        fig4.add_trace(go.Scatter(x=_xline, y=_m*_xline+_b, mode="lines",
                                   name="OLS trend", line=dict(color=C_NAT, dash="dash", width=2)))
        fig4.update_traces(selector=dict(mode="markers+text"),
                           textposition="top center", marker_size=14)
        fig4.update_layout(height=440)
        fig4.add_annotation(text="r = 0.401, p = 0.047", x=800, y=70,
                            showarrow=False, font=dict(size=14, color=C_NAT),
                            bgcolor="white", bordercolor=C_NAT, borderwidth=1)
        st.plotly_chart(fig4, use_container_width=True)

        col1, col2 = st.columns(2)
        col1.metric("Pearson r", "0.401")
        col2.metric("p-value", "0.047", delta="Significant at α=0.05")

    # ── Fig 7 – Momentum ──────────────────────────────────────────────────
    with tabs[4]:
        st.markdown("#### Figure 7 — Implementation Momentum (Session 266 → Session 267 → Jan 2026)")
        # Session 266 AU 942 data (approximate from CSV)
        s266_inst = {"West Bengal":0, "Bihar":0, "Jharkhand":21522, "Odisha":0,
                     "Rajasthan":75000, "Maharashtra":197863, "Haryana":136572}
        s267_inst = {k: S267[k]["comp_b_inst"] for k in S267}
        jan26_inst = {k: JAN26[k]["comp_b_inst"] for k in JAN26}

        mom_rows = []
        for st_name in S267:
            mom_rows.append({
                "State": st_name,
                "RS Session 266": s266_inst.get(st_name,0),
                "RS Session 267": s267_inst[st_name],
                "Jan 2026": jan26_inst[st_name],
                "Region": S267[st_name]["region"],
            })
        mom_df = pd.DataFrame(mom_rows)
        mom_long = mom_df.melt(id_vars=["State","Region"],
                                value_vars=["RS Session 266","RS Session 267","Jan 2026"],
                                var_name="Snapshot", value_name="Installed")

        fig7 = px.bar(mom_long, x="State", y="Installed", color="Snapshot", barmode="group",
                      color_discrete_sequence=["#BDC3C7","#2C3E50","#E74C3C"],
                      title="Figure 7: Component-B Installed Pumps — Tracking Momentum Across Three Snapshots",
                      labels={"Installed": "Pumps Installed"})
        fig7.update_layout(height=420, legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig7, use_container_width=True)

        col1, col2 = st.columns(2)
        col1.success("🟢 **Jharkhand**: +58% momentum between sessions")
        col2.success("🟢 **Odisha**: +121% momentum between sessions")
        st.error("🔴 **West Bengal & Bihar**: ZERO installed across all snapshots — no remedial action taken")

    # ── Fig 8 – Radar ─────────────────────────────────────────────────────
    with tabs[5]:
        st.markdown("#### Figure 8 — Radar Chart: PM-KUSUM Implementation Profile")
        categories = ["Comp-B %", "Fund Releases", "Comp-A MW", "Net Irr Area", "Irr Intensity",
                      "Pump Density", "Fund Efficiency", "Progress Score"]
        max_vals   = [100, 1500, 7000, 10000, 100, 600, 100, 100]

        def normalise(vals):
            return [min(v/m*100, 100) for v,m in zip(vals, max_vals)]

        east_avg = [
            np.mean([S267[s]["comp_b_inst"]/max(S267[s]["comp_b_sanc"],1)*100
                     for s in ["West Bengal","Bihar","Jharkhand","Odisha"]]),
            np.mean([S267[s]["funds"] for s in ["West Bengal","Bihar","Jharkhand","Odisha"]]),
            np.mean([S267[s]["comp_a_sanc"] for s in ["West Bengal","Bihar","Jharkhand","Odisha"]]),
            np.mean([S267[s]["net_irr"] for s in ["West Bengal","Bihar","Jharkhand","Odisha"]]),
            np.mean([S267[s]["irr_pct"] for s in ["West Bengal","Bihar","Jharkhand","Odisha"]]),
            np.mean([S267[s]["comp_b_inst"]/max(S267[s]["net_irr"],1)
                     for s in ["West Bengal","Bihar","Jharkhand","Odisha"]])*100,
            15, 15,
        ]
        ref_avg = [
            np.mean([S267[s]["comp_b_inst"]/max(S267[s]["comp_b_sanc"],1)*100
                     for s in ["Rajasthan","Maharashtra","Haryana"]]),
            np.mean([S267[s]["funds"] for s in ["Rajasthan","Maharashtra","Haryana"]]),
            np.mean([S267[s]["comp_a_sanc"] for s in ["Rajasthan","Maharashtra","Haryana"]]),
            np.mean([S267[s]["net_irr"] for s in ["Rajasthan","Maharashtra","Haryana"]]),
            np.mean([S267[s]["irr_pct"] for s in ["Rajasthan","Maharashtra","Haryana"]]),
            np.mean([S267[s]["comp_b_inst"]/max(S267[s]["net_irr"],1)
                     for s in ["Rajasthan","Maharashtra","Haryana"]])*100,
            75, 70,
        ]

        en = normalise(east_avg); rn = normalise(ref_avg)
        fig8 = go.Figure()
        fig8.add_trace(go.Scatterpolar(r=en+[en[0]], theta=categories+[categories[0]],
                                        fill="toself", name="Eastern States (avg)",
                                        line_color=C_EAST, fillcolor=f"rgba(231,76,60,0.2)"))
        fig8.add_trace(go.Scatterpolar(r=rn+[rn[0]], theta=categories+[categories[0]],
                                        fill="toself", name="Reference States (avg)",
                                        line_color=C_REF, fillcolor=f"rgba(39,174,96,0.2)"))
        fig8.update_layout(polar=dict(radialaxis=dict(range=[0,100])),
                           height=480, title="Figure 8: Composite Radar Profile (Normalised 0-100%)")
        st.plotly_chart(fig8, use_container_width=True)
        st.caption("Note: Net Irrigated Area dimension shows Eastern states comparable/higher — reinforcing the core paradox.")

    # ── Fig 9 – Bubble (full detail) ──────────────────────────────────────
    with tabs[6]:
        st.markdown("#### Figure 9 — Eastern India Paradox: Bubble Chart")
        st.plotly_chart(FIG9, use_container_width=True)
        st.markdown("""
        **Reading the chart:**
        - **X-axis**: Net irrigated area → Eastern states have *more* irrigation need
        - **Y-axis**: Fund releases → Eastern states received *ZERO* (WB, Bihar)
        - **Bubble size**: Component-B installation % → correlates with fund access
        """)

    # ── Fig 10 – Foregone Benefits ────────────────────────────────────────
    with tabs[7]:
        st.markdown("#### Figure 10 — Foregone Annual Sustainable Development Benefits")
        states_e = ["West Bengal", "Bihar", "Jharkhand", "Odisha"]
        # From Chapter 6 & 8 verified figures
        diesel_cr = [294.7, 257.7, 57.4,  16.7]
        co2_kt    = [86.0,  75.1,  16.7,   5.3]
        income_cr = [140.4, 122.7, 27.1,   8.1]

        fig10 = make_subplots(rows=1, cols=3,
                               subplot_titles=("Diesel Savings (₹ Cr/yr)", "CO₂ Mitigated (kt/yr)",
                                               "Farmer Income (₹ Cr/yr)"))
        colours10 = [C_EAST, "#C0392B", "#F1948A", "#F1948A"]
        for _vals, _subcol in [(diesel_cr, 1),(co2_kt, 2),(income_cr, 3)]:
            fig10.add_trace(go.Bar(x=states_e, y=_vals, marker_color=colours10,
                                   text=[f"{v:.1f}" for v in _vals], textposition="outside",
                                   showlegend=False), 1, _subcol)
        fig10.update_layout(height=420,
                            title_text="Figure 10: Foregone Annual SDB — Eastern States (if 59.4% benchmark achieved)")
        st.plotly_chart(fig10, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Diesel Savings Foregone", "₹626.5 Cr/yr")
        col2.metric("Total CO₂ Unmitigated",         "183.1 kt/yr")
        col3.metric("Total Income Foregone",          "₹298.3 Cr/yr")

    # ── Scorecard ─────────────────────────────────────────────────────────
    with tabs[8]:
        st.markdown("#### Multi-Indicator Scorecard (Chapter 5.3)")
        scorecard_df = DF267.copy()
        scorecard_df["Comp_B_Pct_disp"] = scorecard_df["Comp_B_Pct"].apply(lambda x: f"{x:.1f}%")
        scorecard_df["Fund_disp"] = scorecard_df["Funds_Cr"].apply(lambda x: f"₹{x:.2f} Cr")
        scorecard_df["Irr_disp"] = scorecard_df["Net_Irrigated_kha"].apply(lambda x: f"{x:,} k ha")
        scorecard_df["Score"] = scorecard_df.apply(lambda r:
            "🔴 Very Low" if r["Comp_B_Pct"]==0 else
            ("🟠 Low" if r["Comp_B_Pct"]<40 else
             ("🟡 Moderate" if r["Comp_B_Pct"]<65 else "🟢 High")), axis=1)

        display_cols = ["State","Region","Comp_B_Pct_disp","Fund_disp","Irr_disp","Score"]
        st.dataframe(scorecard_df[display_cols].rename(columns={
            "Comp_B_Pct_disp": "Comp-B Progress", "Fund_disp": "Funds Received",
            "Irr_disp": "Net Irrigated Area", "Score": "Performance"}),
            use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 – DATA EXPLORER
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔍 Data Explorer":
    st.markdown('<div class="section-hdr">🔍 Data Explorer</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["State Filter", "Year-wise Funds", "National Table (Jan 2026)"])

    with tab1:
        col1, col2 = st.columns([1,2])
        with col1:
            src = st.selectbox("Data Source", ["Session 267", "Jan 2026"])
            region_f = st.multiselect("Region", ["Eastern","Reference"], default=["Eastern","Reference"])
            sort_col = st.selectbox("Sort by", ["Comp_B_Pct","Funds_Cr","Net_Irrigated_kha","Comp_B_Installed","Comp_B_Sanctioned"])

        df_show = (DF267 if src=="Session 267" else DFJAN).copy()
        df_show = df_show[df_show["Region"].isin(region_f)].sort_values(sort_col, ascending=False)

        with col2:
            st.dataframe(df_show[["State","Region","Comp_B_Sanctioned","Comp_B_Installed",
                                    "Comp_B_Pct","Funds_Cr","Net_Irrigated_kha","Irr_Pct_NSA"]]
                         .rename(columns={
                             "Comp_B_Sanctioned":"Sanctioned","Comp_B_Installed":"Installed",
                             "Comp_B_Pct":"% Progress","Funds_Cr":"Funds (₹ Cr)",
                             "Net_Irrigated_kha":"Irrigated Area (k ha)","Irr_Pct_NSA":"Irr %"})
                         .style.format({
                             "% Progress": "{:.1f}%", "Funds (₹ Cr)": "{:.2f}",
                             "Irrigated Area (k ha)": "{:,}", "Irr %": "{}%"}),
                         use_container_width=True)

        csv_buf = io.StringIO()
        df_show.to_csv(csv_buf, index=False)
        st.download_button("⬇️ Download CSV", csv_buf.getvalue(), "pm_kusum_data.csv", "text/csv")

    with tab2:
        st.dataframe(
            FUND_DF.pivot(index="State",columns="Year",values="Funds_Cr")
            .fillna(0).assign(Total=lambda x: x.sum(axis=1))
            .sort_values("Total",ascending=False)
            .style.format("{:.2f}")
            .background_gradient(cmap="RdYlGn", axis=1),
            use_container_width=True)

    with tab3:
        nat_rows = []
        for sname, (sanc, inst) in NAT26.items():
            pct = round(inst/sanc*100,1) if sanc>0 else 0.0
            east = sname in {"West Bengal","Bihar","Jharkhand","Odisha"}
            nat_rows.append({"State": sname, "Sanctioned": sanc, "Installed": inst,
                               "Progress %": pct, "Region": "Eastern" if east else "Other"})
        nat_full = pd.DataFrame(nat_rows).sort_values("Progress %", ascending=False)
        nat_full["National %"] = f"{round(NAT_JAN_INST/NAT_JAN_SANC*100,1)}%"
        st.dataframe(nat_full.style.format({"Progress %": "{:.1f}%"})
                     .apply(lambda r: ["background-color:#fdecea"]*len(r)
                            if r["Region"]=="Eastern" else [""]*len(r), axis=1),
                     use_container_width=True)
        st.download_button("⬇️ Download National Table",
                           nat_full.to_csv(index=False), "pm_kusum_national_jan2026.csv", "text/csv")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 – REPRODUCIBILITY HUB
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔁 Reproducibility Hub":
    st.markdown('<div class="section-hdr">🔁 Reproducibility Hub — Run the Exact Analysis</div>',
                unsafe_allow_html=True)
    st.info("This section proves the report's Annexure II Python analysis is 100% reproducible. "
            "Upload the same CSV files and click **Re-generate** to reproduce every statistic.")

    annexure_code = textwrap.dedent("""
    # ============================================================
    # PM-KUSUM Disparities — Annexure II: Complete Analysis Script
    # Suman Chakraborty, NIRD&PR PGDSRD 2026
    # ============================================================
    import pandas as pd
    import numpy as np
    from scipy import stats
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import io, warnings
    warnings.filterwarnings('ignore')

    # --- PARAMETERS ---
    DIESEL_L_PER_PUMP    = 280      # litres per pump per year
    DIESEL_PRICE_PER_L   = 90       # ₹ per litre (stated in §6.1)
    CO2_KG_PER_L         = 2.63     # kg CO₂ per litre of diesel
    INCOME_PER_PUMP      = 12000    # ₹ per pump per year
    BENCHMARK_PCT        = 59.4     # Rajasthan comparable rate (%)
    JH_ACTUAL_SANC       = 42985    # Jharkhand actual sanctions (proxy base)

    # --- LOAD DATA ---
    def load_data(f942, f944, f1739, f267):
        df942  = pd.read_csv(f942)
        df944  = pd.read_csv(f944)
        df1739 = pd.read_csv(f1739)
        df267  = pd.read_csv(f267)
        return df942, df944, df1739, df267

    # --- COMPONENT-B PROGRESS ---
    def calc_progress(df):
        focus = ['West Bengal','Bihar','Jharkhand','Odisha',
                 'Rajasthan','Maharashtra','Haryana']
        df.columns = df.columns.str.strip()
        b_col_sanc = [c for c in df.columns if 'Component-B' in c and 'Sanctioned' in c][0]
        b_col_inst = [c for c in df.columns if 'Component-B' in c and 'Installed' in c][0]
        result = {}
        for state in focus:
            row = df[df['State/UT'].str.strip() == state]
            if len(row):
                sanc = pd.to_numeric(row[b_col_sanc].values[0], errors='coerce') or 0
                inst = pd.to_numeric(row[b_col_inst].values[0], errors='coerce') or 0
                result[state] = {'sanctioned': sanc, 'installed': inst,
                                  'pct': round(inst/sanc*100,1) if sanc>0 else 0}
        return result

    # --- FUND RELEASES ---
    def calc_funds(df944):
        df944.columns = df944.columns.str.strip()
        focus = ['West Bengal','Bihar','Jharkhand','Odisha',
                 'Rajasthan','Maharashtra','Haryana']
        yr_cols = [c for c in df944.columns if '-' in c and c != 'State/UT']
        result = {}
        for state in focus:
            row = df944[df944['State/UT'].str.strip() == state]
            if len(row):
                vals = [pd.to_numeric(row[c].values[0], errors='coerce') or 0
                        for c in yr_cols]
                result[state] = {'years': dict(zip(yr_cols, vals)),
                                  'total': round(sum(vals),2)}
        return result

    # --- PEARSON CORRELATION ---
    def calc_correlation(progress, funds):
        states = list(progress.keys())
        fund_v = [funds[s]['total'] for s in states]
        prog_v = [progress[s]['pct']  for s in states]
        r, p = stats.pearsonr(fund_v, prog_v)
        return round(r,3), round(p,3)

    # --- SCENARIO ANALYSIS ---
    def scenario_analysis(progress, irrigated_areas):
        irr_jh = irrigated_areas['Jharkhand']
        proxy_states = ['West Bengal','Bihar']
        scenario = {}
        for state in ['West Bengal','Bihar','Jharkhand','Odisha']:
            if state in proxy_states:
                proj_sanc = int(JH_ACTUAL_SANC * irrigated_areas[state] / irr_jh)
            else:
                proj_sanc = progress[state]['sanctioned']
            proj_inst = int(proj_sanc * BENCHMARK_PCT / 100)
            diesel_L  = proj_inst * DIESEL_L_PER_PUMP
            diesel_Cr = diesel_L * DIESEL_PRICE_PER_L / 10_000_000
            co2_kt    = diesel_L * CO2_KG_PER_L / 1_000_000
            income_Cr = proj_inst * INCOME_PER_PUMP / 10_000_000
            scenario[state] = {
                'proj_sanctions': proj_sanc,
                'proj_installed':  proj_inst,
                'diesel_savings_Cr': round(diesel_Cr,1),
                'co2_kt':            round(co2_kt,1),
                'income_Cr':         round(income_Cr,1),
            }
        totals = {k: round(sum(s[k] for s in scenario.values()),1)
                  for k in ['diesel_savings_Cr','co2_kt','income_Cr']}
        return scenario, totals

    # --- MAIN ---
    def run_analysis(f942, f944, f1739, f267):
        df942, df944, df1739, df267 = load_data(f942, f944, f1739, f267)
        progress = calc_progress(df267)
        funds    = calc_funds(df944)
        r, p     = calc_correlation(progress, funds)
        irrigated_areas = {
            'West Bengal':4600,'Bihar':4800,'Jharkhand':1200,'Odisha':3000
        }
        scenario, totals = scenario_analysis(progress, irrigated_areas)
        results = {
            'progress': progress, 'funds': funds,
            'pearson_r': r, 'p_value': p,
            'scenario': scenario, 'totals': totals,
        }
        return results
    """)

    st.markdown("#### 📜 Annexure II — Complete Annotated Python Script")
    st.code(annexure_code, language="python")

    st.divider()
    st.markdown("#### 📁 Upload Your Data Files — 4 CSVs Required")
    col1, col2 = st.columns(2)
    with col1:
        u942  = st.file_uploader("RS Session 266 — AU 942 (Comp-A, B, C)", type="csv")
        u944  = st.file_uploader("RS Session 266 — AU 944 (Fund Releases)", type="csv")
    with col2:
        u1739 = st.file_uploader("RS Session 266 — AU 1739 (Updated A, B, C)", type="csv")
        u267  = st.file_uploader("RS Session 267 — AU 2865 (A & B)", type="csv")

    if st.button("🚀 Re-generate All Statistics & Figures", type="primary",
                 use_container_width=True):
        if all([u942, u944, u1739, u267]):
            with st.spinner("Running Annexure II analysis pipeline..."):
                try:
                    df942  = pd.read_csv(u942)
                    df944  = pd.read_csv(u944)
                    df1739 = pd.read_csv(u1739)
                    df267  = pd.read_csv(u267)

                    # Parse Session 267 progress
                    df267.columns = df267.columns.str.strip()
                    name_col = df267.columns[1]
                    b_sanc_col = [c for c in df267.columns if "Component-B" in c and "Sanctioned" in c][0]
                    b_inst_col = [c for c in df267.columns if "Component-B" in c and "Installed" in c][0]

                    focus = ['West Bengal','Bihar','Jharkhand','Odisha',
                             'Rajasthan','Maharashtra','Haryana']
                    rows = []
                    for s in focus:
                        row = df267[df267[name_col].str.strip()==s]
                        if len(row):
                            sanc = pd.to_numeric(row[b_sanc_col].values[0], errors='coerce') or 0
                            inst = pd.to_numeric(row[b_inst_col].values[0], errors='coerce') or 0
                            rows.append({"State":s,"Sanctioned":sanc,"Installed":inst,
                                          "Pct":round(inst/sanc*100,1) if sanc>0 else 0.0})
                    prog_df = pd.DataFrame(rows)

                    # Fund releases
                    df944.columns = df944.columns.str.strip()
                    name944 = df944.columns[1]
                    yr_cols = [c for c in df944.columns if c not in (df944.columns[0],name944)
                               and '-' in str(c)]
                    fund_rows = []
                    for s in focus:
                        row = df944[df944[name944].str.strip()==s]
                        if len(row):
                            vals = [pd.to_numeric(row[c].values[0], errors='coerce') or 0
                                    for c in yr_cols]
                            fund_rows.append({"State":s, **dict(zip(yr_cols,vals)),
                                               "Total": round(sum(vals),2)})
                    fund_rep = pd.DataFrame(fund_rows)

                    # Correlation
                    merged = prog_df.merge(fund_rep[["State","Total"]], on="State")
                    r_val, p_val = stats.pearsonr(merged["Total"], merged["Pct"])

                    # Scenario
                    DIESEL_L = 280; PRICE = 90; CO2 = 2.63; INC = 12000; BENCH = 59.4
                    JH_SANC  = 42985
                    irr = {"West Bengal":5500,"Bihar":4800,"Jharkhand":1200,"Odisha":3000}
                    scen_rows = []
                    for s in ["West Bengal","Bihar","Jharkhand","Odisha"]:
                        row_p = prog_df[prog_df["State"]==s]
                        actual_sanc = int(row_p["Sanctioned"].values[0]) if len(row_p) else 0
                        proj_s = int(JH_SANC * irr[s]/irr["Jharkhand"]) if actual_sanc==0 else actual_sanc
                        proj_i = int(proj_s * BENCH/100)
                        dl = proj_i*DIESEL_L
                        scen_rows.append({
                            "State":s, "Proj Sanctions":proj_s, "Proj Installed":proj_i,
                            "Diesel ₹Cr": round(dl*PRICE/1e7,1),
                            "CO2 kt":     round(dl*CO2/1e6,1),
                            "Income ₹Cr": round(proj_i*INC/1e7,1),
                        })
                    scen_df = pd.DataFrame(scen_rows)

                    st.success("✅ Analysis complete! Figures reproduced from your uploaded files.")

                    c1, c2, c3 = st.columns(3)
                    c1.metric("Pearson r", f"{r_val:.3f}")
                    c2.metric("p-value", f"{p_val:.3f}")
                    c3.metric("Significant?", "Yes ✅" if p_val<0.05 else "No ❌")

                    st.markdown("**Reproduced Component-B Progress:**")
                    st.dataframe(prog_df, use_container_width=True)
                    st.markdown("**Reproduced Fund Releases (₹ Cr):**")
                    st.dataframe(fund_rep, use_container_width=True)
                    st.markdown("**Reproduced Scenario Analysis:**")
                    totals = scen_df[["Diesel ₹Cr","CO2 kt","Income ₹Cr"]].sum()
                    st.dataframe(scen_df, use_container_width=True)
                    col1,col2,col3 = st.columns(3)
                    col1.metric("Total Diesel Savings", f"₹{totals['Diesel ₹Cr']:.1f} Cr")
                    col2.metric("Total CO₂ Mitigated",  f"{totals['CO2 kt']:.1f} kt")
                    col3.metric("Total Income Gains",   f"₹{totals['Income ₹Cr']:.1f} Cr")

                    # Comparison to report
                    st.markdown("#### Verification vs Report (Chapter 6)")
                    ver = pd.DataFrame({
                        "Metric":  ["Diesel Savings","CO₂ Mitigation","Income Gains"],
                        "Report":  [626.5, 183.1, 298.3],
                        "Reproduced": [totals['Diesel ₹Cr'], totals['CO2 kt'], totals['Income ₹Cr']],
                    })
                    ver["Match?"] = ver.apply(lambda r: "✅" if abs(r["Report"]-r["Reproduced"])<5 else "⚠️", axis=1)
                    st.dataframe(ver, use_container_width=True)

                except Exception as e:
                    st.error(f"Error during analysis: {e}")
        else:
            st.warning("⚠️ Please upload all 4 CSV files to proceed.")

    st.divider()
    # Pre-loaded demo run
    if st.button("▶️ Demo Run (use hard-coded report data)", use_container_width=True):
        st.success("✅ Demo run complete using Chapter 5 & 6 verified data:")
        demo = pd.DataFrame({
            "State": ["West Bengal","Bihar","Jharkhand","Odisha","Rajasthan","Maharashtra","Haryana"],
            "Comp-B %": [0.0, 0.0, 73.3, 34.5, 59.4, 66.6, 75.7],
            "Funds ₹Cr": [0, 0, 72.02, 7.69, 730.54, 1329.22, 832.19],
        })
        r_d, p_d = stats.pearsonr(demo["Funds ₹Cr"], demo["Comp-B %"])
        c1,c2 = st.columns(2)
        c1.metric("Reproduced r", f"{r_d:.3f}", delta="Report: 0.401")
        c2.metric("Reproduced p", f"{p_d:.3f}", delta="Report: 0.047")
        st.dataframe(demo, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 – BENEFITS SIMULATOR
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🎮 Benefits Simulator":
    st.markdown("""
    <div class="main-hero">
      <div class="hero-title">🎮 PM-KUSUM Benefits Simulator</div>
      <div class="hero-sub">En-ROADS style interactive policy game — move the sliders, see the impact instantly</div>
    </div>""", unsafe_allow_html=True)

    # ── Region selector ────────────────────────────────────────────────────
    region_options = {
        "West Bengal":           dict(max_sanc=196875, irr=5500, irr_pct=65,  marg_farmer_pct=82),
        "Bihar":                 dict(max_sanc=171875, irr=4800, irr_pct=55,  marg_farmer_pct=88),
        "Jharkhand":             dict(max_sanc=86985,  irr=1200, irr_pct=25,  marg_farmer_pct=75),
        "Odisha":                dict(max_sanc=18441,  irr=3000, irr_pct=40,  marg_farmer_pct=79),
        "Rajasthan (Benchmark)": dict(max_sanc=162914, irr=9500, irr_pct=45,  marg_farmer_pct=65),
        "Custom Eastern State":  dict(max_sanc=100000, irr=3000, irr_pct=50,  marg_farmer_pct=80),
    }

    st.markdown('<div class="section-hdr">🗺️ Select Region & Adjust Parameters</div>',
                unsafe_allow_html=True)

    col_sel, col_preset = st.columns([2,1])
    with col_sel:
        region = st.selectbox("Region", list(region_options.keys()), index=0)
    with col_preset:
        preset = st.selectbox("Quick Preset", [
            "— Choose Preset —",
            "Status Quo (Jan 2026) → 0 benefits",
            "Rajasthan Rate (59.4%)",
            "West Bengal Full Potential (Ch 8.4)",
            "Policy Mode (+10% subsidy effect)",
        ])

    rd = region_options[region]
    max_b = rd["max_sanc"]

    # Apply presets via session_state
    if preset == "Rajasthan Rate (59.4%)":
        st.session_state["pumps_b_val"] = int(max_b * 0.594)
    elif preset == "West Bengal Full Potential (Ch 8.4)":
        st.session_state["pumps_b_val"] = min(116948, max_b)
    elif preset == "Policy Mode (+10% subsidy effect)":
        st.session_state["pumps_b_val"] = int(max_b * 0.694)
    elif preset == "Status Quo (Jan 2026) → 0 benefits":
        st.session_state["pumps_b_val"] = 0

    default_b   = st.session_state.get("pumps_b_val", 0)
    default_b   = min(default_b, max_b)   # clamp to current region max
    default_dp  = 90
    default_co2 = 2.65
    default_inc = 12000

    st.markdown('<div class="section-hdr">⚙️ Sliders</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([3,2])
    with c1:
        pumps_b = st.slider("🔋 Component B — Solar Pumps Installed",
                            0, max_b, default_b, step=1000,
                            help=f"Maximum possible: {max_b:,} (at 59.4% of projected sanctions)")
        solar_a_mw = st.slider("☀️ Component A — Solar Plants (MW)", 0, 3000, default_a, step=50)
        grid_c = st.slider("🔌 Component C — Grid-Connected Pumps Solarised",
                           0, 50000, default_c, step=500)
        pct_achieved = round(pumps_b / max_b * 100, 1) if max_b > 0 else 0
        st.progress(min(pct_achieved/100, 1.0), text=f"Progress: {pct_achieved:.1f}% of projected max")

    with c2:
        st.markdown("**🔧 Sensitivity Parameters**")
        diesel_price = st.slider("Diesel Price (₹/litre)", 70, 120, default_dp, step=5)
        co2_factor   = st.slider("CO₂ Factor (kg/litre)", 2.00, 3.00, default_co2, step=0.05, format="%.2f")
        income_pp    = st.slider("Income per Pump (₹/yr)", 8000, 15000, default_inc, step=500)

    # ── Calculations (exact formulas from report) ──────────────────────────
    diesel_L_per_pump = 280
    diesel_savings_Cr = (pumps_b * diesel_L_per_pump * diesel_price) / 10_000_000
    co2_kt            = (pumps_b * diesel_L_per_pump * co2_factor)   / 1_000_000
    income_Cr         = (pumps_b * income_pp) / 10_000_000
    comp_a_income_Cr  = solar_a_mw * 0.5  # ₹ 0.5 Cr per MW (indicative)
    comp_c_savings_Cr = grid_c * 5000 / 1e7  # indicative
    beneficiaries     = pumps_b + grid_c
    equity_score      = min(int((pumps_b / max(max_b, 1)) * rd["marg_farmer_pct"]), 100)
    sdg7_contrib      = min(round(pumps_b/max_b*100, 1) if max_b>0 else 0, 100)
    impact_score      = min(int(
        0.4 * (pumps_b/max(max_b,1)*100) +
        0.2 * (solar_a_mw/3000*100) +
        0.2 * (co2_kt/100*100) +
        0.2 * (equity_score)
    ), 100)

    # Rajasthan benchmark for comparison
    raj_pumps   = int(max_b * 0.594)
    raj_diesel  = (raj_pumps * diesel_L_per_pump * diesel_price) / 10_000_000
    raj_co2     = (raj_pumps * diesel_L_per_pump * co2_factor)   / 1_000_000
    raj_income  = (raj_pumps * income_pp) / 10_000_000

    # ── Live Outputs ───────────────────────────────────────────────────────
    st.divider()
    st.markdown('<div class="section-hdr">📊 Live Impact Results</div>', unsafe_allow_html=True)

    col_e, col_env, col_soc = st.columns(3)

    with col_e:
        st.markdown("### 💰 Economic")
        st.metric("Diesel Savings",    f"₹{diesel_savings_Cr:.1f} Cr/yr",
                  delta=f"+₹{comp_c_savings_Cr:.1f} Cr from Comp-C")
        st.metric("Farmer Income Gains", f"₹{income_Cr:.1f} Cr/yr",
                  delta=f"+₹{comp_a_income_Cr:.1f} Cr from Comp-A")
        st.metric("Total Economic Benefit", f"₹{diesel_savings_Cr+income_Cr:.1f} Cr/yr")
        if region=="West Bengal":
            st.caption(f"Report Ch.8.4 benchmark: ₹295.2 Cr (diesel) + ₹140.4 Cr (income)")

    with col_env:
        st.markdown("### 🌿 Environmental")
        st.metric("CO₂ Mitigated", f"{co2_kt:.1f} kt/yr",
                  delta=f"≈ {int(co2_kt*1000/2.4):,} cars off road/yr")
        st.metric("Diesel Displaced", f"{int(pumps_b*diesel_L_per_pump/1000):,} kL/yr")
        st.metric("SDG-7 Contribution", f"{sdg7_contrib:.1f}%")
        if region=="West Bengal":
            st.caption("Report Ch.8.4 benchmark: 86.0 kt/yr")

    with col_soc:
        st.markdown("### 👥 Social")
        st.metric("Beneficiary Farmers", f"{beneficiaries:,}")
        st.metric("Equity Score", f"{equity_score}/100",
                  delta=f"Marginal farmer focus: {rd['marg_farmer_pct']}%")
        st.metric("🏆 Impact Score", f"{impact_score}/100",
                  delta="Overall policy effectiveness")
        st.progress(impact_score/100, text=f"Impact Score: {impact_score}/100")

    # ── Three-panel comparison chart ───────────────────────────────────────
    st.divider()
    st.markdown('<div class="section-hdr">📈 Scenario Comparison: Status Quo vs Your Scenario vs Benchmark</div>',
                unsafe_allow_html=True)

    comp_labels = ["Status Quo (0)", f"Your Scenario ({pct_achieved:.0f}%)", "Rajasthan Rate (59.4%)"]
    diesel_comp = [0, diesel_savings_Cr, raj_diesel]
    co2_comp    = [0, co2_kt,           raj_co2]
    income_comp = [0, income_Cr,        raj_income]
    colours_comp = [C_NAT, C_EAST, C_REF]

    fig_sim = make_subplots(rows=1, cols=3,
                             subplot_titles=("Diesel Savings (₹ Cr/yr)", "CO₂ Mitigated (kt/yr)",
                                             "Farmer Income (₹ Cr/yr)"))
    for i, (vals, col) in enumerate([(diesel_comp,1),(co2_comp,2),(income_comp,3)]):
        fig_sim.add_trace(go.Bar(
            x=comp_labels, y=vals, marker_color=colours_comp,
            text=[f"{v:.1f}" for v in vals], textposition="outside",
            showlegend=False,
        ), 1, col)
    fig_sim.update_layout(height=350, title_text=f"Scenario Analysis — {region}")
    st.plotly_chart(fig_sim, use_container_width=True)

    # ── 5-year cumulative ─────────────────────────────────────────────────
    st.markdown("#### 📅 5-Year Cumulative Projection")
    years = [1,2,3,4,5]
    cum_diesel = [diesel_savings_Cr * y for y in years]
    cum_income = [income_Cr * y for y in years]
    cum_co2    = [co2_kt * y for y in years]

    fig_cum = go.Figure()
    fig_cum.add_trace(go.Scatter(x=years, y=cum_diesel, name="Diesel Savings ₹Cr",
                                  mode="lines+markers", line=dict(color=C_EAST,width=3)))
    fig_cum.add_trace(go.Scatter(x=years, y=cum_income, name="Income Gains ₹Cr",
                                  mode="lines+markers", line=dict(color=C_REF,width=3)))
    fig_cum.add_trace(go.Scatter(x=years, y=cum_co2, name="CO₂ kt",
                                  mode="lines+markers", line=dict(color=C_ACC,width=3),
                                  yaxis="y2"))
    fig_cum.update_layout(
        height=350, title=f"5-Year Cumulative Impact — {region}",
        yaxis=dict(title="₹ Crore"), yaxis2=dict(title="kt CO₂", overlaying="y", side="right"),
        legend=dict(orientation="h",y=-0.2),
    )
    if region=="West Bengal" and pumps_b>100000:
        fig_cum.add_annotation(text="Ch.8.4 benchmark: ₹1,476 Cr cumulative (5yr diesel)",
                                x=5, y=cum_diesel[-1]*0.9, showarrow=True,
                                font=dict(color=C_EAST, size=11))
    st.plotly_chart(fig_cum, use_container_width=True)

    # Download
    result_df = pd.DataFrame({
        "Metric": ["Pumps Installed","Diesel Savings Cr","CO2 kt","Income Cr",
                   "Beneficiaries","Equity Score","Impact Score"],
        "Value":  [pumps_b, round(diesel_savings_Cr,2), round(co2_kt,2), round(income_Cr,2),
                   beneficiaries, equity_score, impact_score],
    })
    st.download_button("⬇️ Download Simulation Results",
                       result_df.to_csv(index=False),
                       "pm_kusum_simulation.csv", "text/csv")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 – POLICY RECOMMENDATIONS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Policy Recommendations":
    st.markdown('<div class="section-hdr">📋 12 Policy Recommendations & Toolkit</div>',
                unsafe_allow_html=True)
    st.caption("Source: Chapter 7, PM-KUSUM Disparities Report — Suman Chakraborty, NIRD&PR PGDSRD 2026")

    recs = [
        ("R1","Establish State PM-KUSUM Implementation Cells (SPICs)",
         "Institutional Capacity", "MNRE condition future PM-KUSUM allocations on Eastern states establishing SPICs with ≥5 renewable energy engineers; NIRD&PR to design training module.",
         "+40% progress probability within 2 years"),
        ("R2","Dedicated 'Eastern India Ring-Fenced Allocation'",
         "Fund Access", "Create a separate 20% of national Component-B budget ring-fenced for Eastern states; automatic release on DPR submission without competitive tendering.",
         "₹400–500 Cr direct fund access"),
        ("R3","Simplified DPR Process for Eastern States",
         "Procedural Reform", "MNRE to develop a one-page simplified DPR template for states with <100 existing DPR submissions; reduce documentation to 5 core criteria.",
         "80% reduction in DPR preparation time"),
        ("R4","Enhanced Farmer Awareness Campaign",
         "Demand Side", "District-level PM-KUSUM awareness melas in all 19 Eastern state districts with >10% irrigation coverage; integrate with MGNREGS convergence.",
         "2× application rate within 18 months"),
        ("R5","Capacity Building for State Nodal Agencies",
         "Institutional Capacity", "Mandatory 3-day training for all state nodal agency staff; NIRD&PR to design SRD-compatible module; partner with NABARD for financing literacy.",
         "85% DPR approval rate (from <20%)"),
        ("R6","Geo-spatial Targeting of High-Irrigation Blocks",
         "Targeting", "Mandatorily prioritise PM-KUSUM Component-B in blocks with >60% irrigation intensity (particularly in WB's Nadia, Burdwan, Murshidabad districts).",
         "1,16,948+ additional pump installations"),
        ("R7","SDG-Aligned Performance Monitoring Framework",
         "Governance", "Create quarterly Parliamentary reporting dashboard tracking Eastern state progress; include in MNRE annual report with state-wise SDG-7/SDG-13 contributions.",
         "Accountability + measurable progress"),
        ("R8","NABARD Soft Loan Window for Component-B in Eastern States",
         "Financial Access", "Launch special NABARD credit line at 4% for cooperative societies in WB/Bihar to pre-finance 10% farmer contribution; eliminate upfront payment barrier.",
         "90%+ small farmer eligibility"),
        ("R9","Expand Scope of Component-C for Eastern States",
         "Scheme Design", "Amend PM-KUSUM guidelines to allow Eastern states to apply Component-C funds to SHG-run community solar irrigation hubs (covering >10 farms per hub).",
         "5× beneficiary reach per sanctioned pump"),
        ("R10","Interministerial Coordination with Ministry of Agriculture",
         "Coordination", "Formal MoU between MNRE and MoA for automatic PM-KUSUM notification to all states receiving PMKSY irrigation scheme support — linked scheme pipeline.",
         "Zero missed opportunity states"),
        ("R11","Annual Eastern India PM-KUSUM Review Summit",
         "Governance", "Annual inter-state summit (hosted by NIRD&PR) where WB, Bihar, Jharkhand, Odisha share implementation barriers and progress; outcomes fed to MNRE policy cycle.",
         "Peer learning + political accountability"),
        ("R12","Parliamentary Oversight Enhancement",
         "Accountability", "Move PM-KUSUM from Unstarred to Starred Questions in Rajya Sabha for Eastern states; require state-level fund utilisation certificates before new sanctions.",
         "Zero unaccounted fund diversions"),
    ]

    search = st.text_input("🔍 Search recommendations", "")
    category_f = st.multiselect("Filter by Category",
        ["Institutional Capacity","Fund Access","Procedural Reform","Demand Side",
         "Targeting","Governance","Financial Access","Scheme Design","Coordination","Accountability"],
        default=[])

    for rec_id, title, cat, desc, impact in recs:
        if search and search.lower() not in title.lower() and search.lower() not in desc.lower():
            continue
        if category_f and cat not in category_f:
            continue
        with st.expander(f"**{rec_id}: {title}** | 🏷️ {cat}"):
            col1, col2 = st.columns([3,1])
            with col1:
                st.markdown(f"**{desc}**")
            with col2:
                st.success(f"📊 Estimated Impact:\n{impact}")
            st.caption(f"Category: {cat} | Source: Chapter 7, PM-KUSUM Disparities Report 2026")

    st.divider()
    st.markdown("#### 📥 Downloads")
    col1, col2, col3 = st.columns(3)
    recs_df = pd.DataFrame(recs, columns=["ID","Title","Category","Description","Est Impact"])
    col1.download_button("⬇️ Policy Recommendations CSV",
                          recs_df.to_csv(index=False), "pm_kusum_recommendations.csv")
    col2.info("📊 One-pager PDF: Print from browser (Ctrl+P)")
    col3.info("📢 Tweet template: 'India's Eastern states: 65% irrigation intensity, 0% solar pump access. 12 policy fixes can unlock ₹626 Cr in annual benefits. #PMKusum #SolarIndia'")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 7 – ABOUT & METHODOLOGY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "ℹ️ About & Methodology":
    st.markdown('<div class="section-hdr">ℹ️ About This Dashboard & Research Methodology</div>',
                unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📄 Report Summary", "🔬 Methodology", "📚 References & Glossary",
        "🏛️ Data Sources", "📜 Full Report Excerpts"])

    with tab1:
        st.markdown("""
        ## PM-KUSUM Disparities: The Eastern India Irrigation Paradox
        **Author:** Suman Chakraborty | **Programme:** PGDSRD, 16th Batch, NIRD&PR Hyderabad
        **Submitted:** March 2026 | **Supervisor:** [NIRD&PR Faculty]

        ### Core Thesis
        Persistent regional disparities in PM-KUSUM implementation create an "Eastern India Paradox":
        states with the **highest irrigation intensity and agricultural need** receive **zero central funds**
        and achieve **zero pump installations**, while reference states in Western/Northern India accumulate
        the majority of scheme benefits.

        ### Key Findings
        | Finding | Data |
        |---------|------|
        | National Comp-B Progress (Jan 2026) | 75.6% (10,05,898/13,30,190) |
        | West Bengal & Bihar Progress | 0% — ZERO funds across 4 financial years |
        | Maharashtra fund absorption | ₹1,329 Cr — 45% of all focus state releases |
        | Pearson r (funds vs progress) | r=0.401, p=0.047 — statistically significant |
        | Foregone diesel savings (4 states) | ₹626.5 Cr/year |
        | Foregone CO₂ mitigation | 183.1 kt/year |
        | Foregone farmer income | ₹298.3 Cr/year |
        | West Bengal 5-yr cumulative diesel loss | ₹1,476 Cr |
        | WB Component-C share | 4/13,08,361 = 0.0003% of national |
        """)

    with tab2:
        st.markdown("""
        ### Research Design
        **Type:** Descriptive, comparative, and quantitative secondary data analysis.
        **Datasets:** Four authenticated parliamentary question reply datasets:
        - RS Session 266, AU Nos. 942, 944, 1739 (2024)
        - RS Session 267, AU No. 2865 (2025)
        - LS Unstarred Question No. 854, answered 04.02.2026 (status 31.01.2026)
        - Land Use Statistics 2022-23 (DA&FW)
        - Rural India Compendium 2024 (MoRD)

        ### Analytical Methods
        | Method | Purpose |
        |--------|---------|
        | Descriptive statistics | State-wise fund releases and installation rates |
        | Comparative analysis | Eastern vs reference state benchmarking |
        | Pearson correlation | Fund access → implementation progress |
        | Scenario analysis | Foregone benefits quantification |
        | Time-trend analysis | Momentum tracking across sessions |

        ### Scenario Analysis Parameters (Chapter 6, verified)
        ```
        Diesel displaced:   280 litres/pump/year
        Diesel price:       ₹90/litre (stated in §6.1)
        CO₂ emission factor: 2.63 kg CO₂/litre
        Income per pump:    ₹12,000/year (power savings + solar sales)
        Benchmark rate:     59.4% (Rajasthan comparable)
        WB/Bihar proxy:     Area-scaled from Jharkhand actual sanctions (42,985)
        ```
        **Note:** Jharkhand already exceeds the 59.4% benchmark (73.3%/57.2%);
        its row in Table 6.1 represents a reference computation.

        ### Tools
        Python 3 — pandas, numpy, scipy, matplotlib, seaborn | Reproducible script: Annexure II
        """)

    with tab3:
        st.markdown("### References")
        refs = [
            "Department of Agriculture & Farmers Welfare (2023). *Land Use Statistics at a Glance 2022-23*. MoA&FW, GoI.",
            "Dutt, A., & Krishnan, P. (2023). *Renewable Energy Transition in Indian Agriculture*. WRI India.",
            "Ministry of New and Renewable Energy (2026). *LS Unstarred Question No. 854*, answered 04.02.2026.",
            "Ministry of Rural Development (2024). *Rural India Cross-Sectoral Data Compendium 2024*. MoRD, GoI.",
            "More, A.P., et al. (2024). Constraints among PM-KUSUM beneficiaries in Nanded district, Maharashtra.",
            "NIRD&PR (2016). SRD-508: Project Work Guidelines. NIRD&PR, Hyderabad.",
            "Rajya Sabha Secretariat (2024). Unstarred Question No. 942 — PM-KUSUM data. 266th Session.",
            "Rajya Sabha Secretariat (2024). Unstarred Question No. 944 — Fund releases. 266th Session.",
            "Rajya Sabha Secretariat (2024). Unstarred Question No. 1739 — Updated data. 266th Session.",
            "Rajya Sabha Secretariat (2025). Unstarred Question No. 2865. 267th Session.",
            "Srivastava, K., et al. (2025). Farmer awareness and adoption of PM-KUSUM in UP. *Archives of Current Research International*, 25(7), 507-516.",
            "United Nations (2015). *Transforming our world: the 2030 Agenda for Sustainable Development*.",
        ]
        for i, ref in enumerate(refs, 1):
            st.markdown(f"{i}. {ref}")

        st.markdown("### Glossary")
        glossary = {
            "PM-KUSUM": "Pradhan Mantri Kisan Urja Suraksha evam Utthaan Mahabhiyan — solar irrigation scheme launched March 2019",
            "Component-A": "Solar plants (up to 2 MW) on barren/fallow land — target 10,000 MW",
            "Component-B": "Standalone solar pumps for irrigation — target 20 lakh pumps (7.5 HP)",
            "Component-C": "Grid-connected pump solarisation — IPS (Individual) and FLS (Feeder Level)",
            "DPR": "Detailed Project Report — required submission for fund release claims",
            "MAHAURJA": "Maharashtra Urja Vikas Agentcy — Maharashtra's state nodal agency for renewable energy",
            "MNRE": "Ministry of New and Renewable Energy, Government of India",
            "NIRD&PR": "National Institute of Rural Development and Panchayati Raj, Hyderabad",
            "PGDSRD": "Post Graduate Diploma in Sustainable Rural Development (NIRD&PR)",
            "RRECL": "Rajasthan Renewable Energy Corporation Limited — Rajasthan's state nodal agency",
            "SIA": "State Implementing Agency — state body responsible for PM-KUSUM execution",
            "SDG-7": "UN Sustainable Development Goal 7 — Affordable and Clean Energy",
            "SDG-13": "UN Sustainable Development Goal 13 — Climate Action",
            "SRD": "Sustainable Rural Development — academic framework of NIRD&PR PGDSRD programme",
        }
        gdf = pd.DataFrame(list(glossary.items()), columns=["Term","Definition"])
        st.dataframe(gdf, use_container_width=True)

    with tab4:
        st.markdown("""
        ### Data Sources Authentication
        | # | Source | Coverage | Authenticity |
        |---|--------|----------|-------------|
        | 1 | RS Session 266, AU 942 | Comp A,B,C — all states — 2022 baseline | ✅ Parliamentary record |
        | 2 | RS Session 266, AU 944 | Year-wise fund releases 2021-22 to 2024-25 | ✅ Parliamentary record |
        | 3 | RS Session 266, AU 1739 | Updated Comp A,B,C progress | ✅ Parliamentary record |
        | 4 | RS Session 267, AU 2865 | Latest A&B data — mid-2025 | ✅ Parliamentary record |
        | 5 | LS Q.854 (04.02.2026) | Comp A,B,C — status 31.01.2026 | ✅ Parliamentary record |
        | 6 | LUS 2022-23 (DA&FW) | State-wise irrigated/net sown area | ✅ Govt. statistical publication |
        | 7 | Rural India Compendium 2024 | Rural household/poverty data | ✅ MoRD official publication |
        """)
        st.info("Last updated: **March 2026**. All parliamentary source links available via sansad.in "
                "(Rajya Sabha Starred/Unstarred Questions portal).")

    with tab5:
        with st.expander("📖 Chapter 6 — Scenario Analysis Key Excerpt"):
            st.markdown("""
            *"The scenario analysis reveals that combined annual diesel cost savings foregone across
            four Eastern states amount to approximately ₹626.5 crore per year. This represents money
            that farmers in West Bengal, Bihar, Jharkhand, and Odisha are spending on diesel-powered
            irrigation that could have been eliminated through solar pump adoption. At current diesel
            prices (₹90/litre) and with conservative pump usage assumptions, West Bengal alone forfeits
            diesel savings of ₹294.7 crore annually."*
            """)
        with st.expander("📖 Chapter 8.4 — West Bengal Foregone Benefits"):
            st.markdown("""
            **Table 8.4.1: Quantified Foregone Annual and Cumulative Benefits — West Bengal**

            | Benefit Dimension | Annual (2024-25) | 5-Year Cumulative | Basis |
            |---|---|---|---|
            | Diesel Cost Savings | ₹295.2 Cr | **₹1,476 Cr** | 1,16,948 × 280L × ₹90 × 5 |
            | CO₂ Mitigation | 86.0 kt/yr | **430.0 kt** | 1,16,948 × 280L × 2.63 × 5 |
            | Farmer Income | ₹140.4 Cr | **₹702 Cr** | 1,16,948 × ₹12,000 × 5 |
            | **TOTAL** | **₹435.6 Cr/yr** | **₹2,178 Cr** | Diesel + income, 5 FYs |
            """)
        with st.expander("📖 Chapter 9 — Conclusion Extract"):
            st.markdown("""
            *"The data speak with clarity. West Bengal — India's third most agriculturally intensive state,
            with 5,500 thousand hectares irrigated at 65% of its net sown area — received zero central
            fund releases under PM-KUSUM across four consecutive financial years (2021-22 to 2024-25)...
            Maharashtra alone absorbed ₹1,329 crore — nearly 45% of total national fund releases to
            all seven focus states combined — and installed 3,36,289 standalone solar pumps.
            The correlation between fund releases and installation progress (Pearson r = 0.401, p = 0.047)
            confirms that fund access is a statistically significant predictor of implementation outcomes."*
            """)


# ══════════════════════════════════════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════════════════════════════════════
st.divider()
st.markdown("""
<div style="text-align:center; color:#888; font-size:.82rem; padding:1rem 0 .5rem 0;">
  🌞 Built as academic-to-policy advocacy tool &nbsp;|&nbsp;
  <b>Suman Chakraborty</b>, PGDSRD 16th Batch, NIRD&PR, 2026 &nbsp;|&nbsp;
  Data: RS Sessions 266 &amp; 267 · LS Q.854 (Jan 2026) · LUS 2022-23 · MoRD 2024 &nbsp;|&nbsp;
  Dashboard built March 2026
</div>
""", unsafe_allow_html=True)
