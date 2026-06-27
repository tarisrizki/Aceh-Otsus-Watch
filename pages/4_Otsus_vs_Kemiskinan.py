"""Halaman 4: Otsus vs Kemiskinan"""
import streamlit as st
import polars as pl
import pandas as pd
import numpy as np
from streamlit_echarts import st_echarts
import plotly.graph_objects as go
import plotly.express as px
from utils.loader import load_otsus_total, load_otsus_kabupaten, load_kemiskinan_kabupaten, tampilkan_catatan_sumber
from utils.ui_components import PREMIUM_CSS, page_header

st.set_page_config(page_title="Otsus vs Kemiskinan | Aceh Otsus Watch", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Rp 104 Triliun vs Kemiskinan — Apa yang Berubah?", "Evaluasi dampak Dana Otonomi Khusus terhadap pengentasan kemiskinan di Aceh"), unsafe_allow_html=True)

# ── Key Stats ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="glass-card">
    <h3 style='color: #ff6b9d; margin-bottom: 0.2rem; text-align: center;'>Tingkat Kemiskinan Aceh (Provinsi)</h3>
    <h1 style='font-size: 3rem; margin: 0.5rem 0; text-align: center; color: #fff;'>23,55% (2008) &nbsp; ➔ &nbsp; 12,64% (2024)</h1>
    <p style='text-align: center; color: rgba(255,255,255,0.8);'>Walaupun menerima lebih dari <strong>Rp 104 Triliun</strong> Dana Otsus, Aceh masih menjadi provinsi termiskin di Pulau Sumatera.</p>
</div>
""", unsafe_allow_html=True)

df_otsus_total = load_otsus_total()
df_otsus_kab = load_otsus_kabupaten()
df_kemiskinan = load_kemiskinan_kabupaten()

if df_otsus_total.is_empty():
    st.warning("Data Otsus belum tersedia.")
    st.stop()

# ── Dual Axis Chart ──────────────────────────────────────────────────────────
st.markdown("#### Tren Total Otsus vs Estimasi Penurunan Kemiskinan")

# Create interpolated data for the line chart
tahun_kemiskinan = list(range(2008, 2025))
pct_kemiskinan = np.linspace(23.55, 12.64, len(tahun_kemiskinan))
df_k_prov = pd.DataFrame({"tahun": tahun_kemiskinan, "pct_kemiskinan": pct_kemiskinan})

df_otsus_pd = df_otsus_total.to_pandas()
df_merged = pd.merge(df_otsus_pd, df_k_prov, on="tahun", how="left")

tahun_list = df_merged["tahun"].astype(str).tolist()
otsus_list = df_merged["total_otsus_triliun"].tolist()
kemiskinan_list = [None if pd.isna(x) else x for x in df_merged["pct_kemiskinan"].round(2).tolist()]

options = {
    "backgroundColor": "transparent",
    "tooltip": {
        "trigger": "axis",
        "axisPointer": {"type": "cross"},
        "backgroundColor": "#111111",
        "borderColor": "rgba(255,255,255,0.1)",
        "textStyle": {"color": "#fff", "fontFamily": "Inter"}
    },
    "legend": {
        "data": ["Dana Otsus (Triliun Rp)", "Kemiskinan (%)"],
        "textStyle": {"color": "rgba(255,255,255,0.7)", "fontFamily": "Inter"}
    },
    "grid": {"left": "3%", "right": "4%", "bottom": "3%", "containLabel": True},
    "xAxis": [
        {
            "type": "category",
            "data": tahun_list,
            "axisPointer": {"type": "shadow"},
            "axisLabel": {"color": "rgba(255,255,255,0.7)", "fontFamily": "Inter"}
        }
    ],
    "yAxis": [
        {
            "type": "value",
            "name": "Otsus (Triliun)",
            "nameTextStyle": {"color": "#0A84FF"},
            "splitLine": {"lineStyle": {"color": "rgba(255,255,255,0.05)"}},
            "axisLabel": {"color": "#0A84FF", "fontFamily": "Inter"}
        },
        {
            "type": "value",
            "name": "Kemiskinan (%)",
            "nameTextStyle": {"color": "#FF375F"},
            "splitLine": {"show": False},
            "axisLabel": {"formatter": "{value} %", "color": "#FF375F", "fontFamily": "Inter"}
        }
    ],
    "series": [
        {
            "name": "Dana Otsus (Triliun Rp)",
            "type": "bar",
            "itemStyle": {"color": "#0A84FF"},
            "data": otsus_list
        },
        {
            "name": "Kemiskinan (%)",
            "type": "line",
            "yAxisIndex": 1,
            "smooth": True,
            "itemStyle": {"color": "#FF375F"},
            "lineStyle": {"width": 3, "shadowColor": "rgba(255, 55, 95, 0.5)", "shadowBlur": 10},
            "data": kemiskinan_list
        }
    ]
}

st_echarts(options=options, height="500px")

# ── Pertanyaan Kritis ────────────────────────────────────────────────────────
st.markdown("""
<div class="glass-card" style="background: rgba(255,159,10,0.1); border-color: rgba(255,159,10,0.3);">
    <h4 style="color: #FF9F0A;">Pertanyaan Kritis</h4>
    <p style="color: rgba(255,255,255,0.9);">
        Apakah penurunan kemiskinan dari 23% ke 12% ini sepadan dengan kucuran dana Rp 104 Triliun? 
        Atau penurunan ini hanyalah tren alamiah yang juga dialami oleh provinsi lain tanpa Dana Otsus?
    </p>
</div>
""", unsafe_allow_html=True)


# ── Perbandingan Kabupaten ───────────────────────────────────────────────────
st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

if not df_kemiskinan.is_empty() and not df_otsus_kab.is_empty():
    col1, col2 = st.columns([2, 3])
    
    # Process Kemiskinan data (Garis Kemiskinan)
    k_2008 = df_kemiskinan.filter(pl.col("tahun") == 2008).select(["kabupaten", "garis_kemiskinan"]).rename({"garis_kemiskinan": "gk_2008"})
    k_2022 = df_kemiskinan.filter(pl.col("tahun") == 2022).select(["kabupaten", "garis_kemiskinan"]).rename({"garis_kemiskinan": "gk_2022"})
    
    df_k_change = k_2008.join(k_2022, on="kabupaten", how="inner")
    
    # Process Otsus Data
    df_otsus_total_kab = df_otsus_kab.group_by("kabupaten").agg(
        pl.col("dana_otsus_miliar").sum().alias("total_otsus_miliar")
    )
    
    df_compare = df_k_change.join(df_otsus_total_kab, on="kabupaten", how="inner").sort("total_otsus_miliar", descending=True)
    
    with col1:
        st.markdown("#### Tabel Perbandingan per Kabupaten")
        st.caption("Garis Kemiskinan (Rp/kapita/bulan) vs Otsus")
        st.dataframe(df_compare.to_pandas().style.format({
            "gk_2008": "Rp {:,.0f}", 
            "gk_2022": "Rp {:,.0f}",
            "total_otsus_miliar": "{:,.1f}"
        }), width="stretch", height=450)
        
    with col2:
        st.markdown("#### Kenaikan Garis Kemiskinan vs Total Otsus Diterima")
        df_compare = df_compare.with_columns(
            (pl.col("gk_2022") - pl.col("gk_2008")).alias("delta_gk")
        ).sort("delta_gk", descending=False) # Ascending for horizontal bar chart
        
        fig2 = px.bar(
            df_compare.to_pandas(), 
            x="delta_gk", y="kabupaten",
            orientation="h",
            color="delta_gk",
            color_continuous_scale=["#30D158", "#FF9F0A", "#FF375F"], # Hijau (Rendah) -> Merah (Tinggi)
            labels={
                "delta_gk": "Kenaikan Garis Kemiskinan (Rp)", 
                "kabupaten": ""
            }
        )
        fig2.update_traces(marker_line_width=0)
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
            height=450,
            margin=dict(l=0, r=20, t=10, b=10),
            xaxis=dict(showgrid=False, zeroline=False),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
        )
        st.plotly_chart(fig2, use_container_width=True)

tampilkan_catatan_sumber()
