"""Halaman 1: Total Dana Otsus Aceh"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils.loader import load_otsus_total, tampilkan_catatan_sumber
from utils.ui_components import PREMIUM_CSS, page_header, apple_metric_card
import polars as pl
from streamlit_echarts import st_echarts

st.set_page_config(page_title="Total Otsus | Aceh Otsus Watch", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Total Dana Otsus Aceh 2008–2026", "Tren penerimaan Dana Otonomi Khusus Aceh dari APBN"), unsafe_allow_html=True)

df = load_otsus_total()

if df.is_empty():
    st.warning("Data Otsus belum tersedia. Jalankan script build_parquet.py.")
    st.stop()

# ── Metrics ──────────────────────────────────────────────────────────────────
total_otsus_triliun = df["total_otsus_triliun"].sum()

cols = st.columns(2)
with cols[0]:
    st.markdown(apple_metric_card("Total Otsus Diterima", f"Rp {total_otsus_triliun:.2f} Triliun", "Akumulasi 2008-2026"), unsafe_allow_html=True)
with cols[1]:
    st.markdown(apple_metric_card("Sisa Waktu", "1 Tahun", "Dana Otsus berakhir permanen pada 2027"), unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ── Tren Line Chart ──────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.markdown("#### Tren Penerimaan per Tahun")
    # Pre-process data for ECharts
    df_pd = df.to_pandas()
    tahun_list = df_pd["tahun"].astype(str).tolist()
    otsus_list = df_pd["total_otsus_triliun"].tolist()

    # ECharts configuration
    options = {
        "backgroundColor": "transparent",
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {"type": "cross", "label": {"backgroundColor": "#6a7985"}},
            "backgroundColor": "#111111",
            "borderColor": "rgba(255,255,255,0.1)",
            "textStyle": {"color": "#fff", "fontFamily": "Inter"},
            "formatter": "{b} <br/>Dana: Rp {c} Triliun"
        },
        "grid": {"left": "3%", "right": "4%", "bottom": "3%", "top": "15%", "containLabel": True},
        "xAxis": [
            {
                "type": "category",
                "boundaryGap": False,
                "data": tahun_list,
                "axisLine": {"lineStyle": {"color": "rgba(255,255,255,0.2)"}},
                "axisLabel": {"color": "rgba(255,255,255,0.7)", "fontFamily": "Inter"}
            }
        ],
        "yAxis": [
            {
                "type": "value",
                "splitLine": {"lineStyle": {"color": "rgba(255,255,255,0.05)"}},
                "axisLabel": {"color": "rgba(255,255,255,0.7)", "fontFamily": "Inter"}
            }
        ],
        "series": [
            {
                "name": "Dana Otsus",
                "type": "line",
                "smooth": True,
                "lineStyle": {"width": 4, "color": "#0A84FF", "shadowColor": "rgba(10, 132, 255, 0.5)", "shadowBlur": 10},
                "showSymbol": False,
                "areaStyle": {
                    "opacity": 0.8,
                    "color": {
                        "type": "linear", "x": 0, "y": 0, "x2": 0, "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": "rgba(10, 132, 255, 0.5)"},
                            {"offset": 1, "color": "rgba(10, 132, 255, 0.0)"}
                        ]
                    }
                },
                "data": otsus_list,
                "markLine": {
                    "symbol": "none",
                    "label": {"position": "insideEndTop", "color": "#FF9F0A"},
                    "lineStyle": {"color": "#FF9F0A", "type": "dashed", "width": 2},
                    "data": [
                        {"xAxis": "2022", "name": "Akhir Periode 2% DAU"}
                    ]
                }
            }
        ]
    }
    
    st_echarts(options=options, height="500px")

with col2:
    st.markdown("#### Total per Periode")
    df_periode = df.group_by("periode").agg(
        pl.col("total_otsus_triliun").sum().alias("total_triliun")
    ).sort("total_triliun", descending=True)
    
    fig2 = px.bar(
        df_periode.to_pandas(), x="periode", y="total_triliun",
        color="periode",
        color_discrete_sequence=["#0A84FF", "#FF9F0A"],
        labels={"total_triliun": "Rupiah (Triliun)", "periode": "Periode"},
    )
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", size=12, color="rgba(255,255,255,0.8)"),
        height=500,
        showlegend=False,
        margin=dict(l=0, r=20, t=10, b=10),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
    )
    st.plotly_chart(fig2, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
st.markdown("#### Tabel Data Lengkap")
st.dataframe(df.to_pandas(), width="stretch")

tampilkan_catatan_sumber()
