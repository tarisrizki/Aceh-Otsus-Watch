"""Halaman 1: Total Dana Otsus Aceh"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils.loader import load_otsus_total, tampilkan_catatan_sumber
from utils.ui_components import PREMIUM_CSS, page_header, mini_metric_card
import polars as pl

st.set_page_config(page_title="Total Otsus | Aceh Otsus Watch", page_icon="💰", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Total Dana Otsus Aceh 2008–2026", "Tren penerimaan Dana Otonomi Khusus Aceh dari APBN", "💰"), unsafe_allow_html=True)

df = load_otsus_total()

if df.is_empty():
    st.warning("Data Otsus belum tersedia. Jalankan script build_parquet.py.")
    st.stop()

# ── Metrics ──────────────────────────────────────────────────────────────────
total_otsus_triliun = df["total_otsus_triliun"].sum()

cols = st.columns(2)
with cols[0]:
    st.metric("Total Otsus Diterima", f"Rp {total_otsus_triliun:.2f} Triliun", help="Akumulasi 2008-2026")
with cols[1]:
    st.metric("Sisa Waktu", "1 Tahun", delta="-1 tahun lagi", delta_color="inverse", help="Dana Otsus berakhir permanen pada 2027")

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ── Tren Line Chart ──────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.markdown("#### Tren Penerimaan per Tahun")
    fig = px.line(
        df.to_pandas(), x="tahun", y="total_otsus_triliun",
        markers=True,
        labels={"total_otsus_triliun": "Rupiah (Triliun)", "tahun": "Tahun"},
        title="Dana Otsus Aceh (2008-2026)"
    )
    
    fig.add_vline(x=2022, line_dash="dash", line_color="orange", annotation_text="Akhir Periode 2% DAU (2022)")
    fig.add_vline(x=2027, line_dash="solid", line_color="red", annotation_text="Dana Otsus BERAKHIR (2027)")
    
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", size=12),
        height=500,
        margin=dict(l=0, r=20, t=30, b=10),
    )
    fig.update_traces(line=dict(color="#00d2ff", width=3), marker=dict(size=8, color="#7b2ff7"))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("#### Total per Periode")
    df_periode = df.group_by("periode").agg(
        pl.col("total_otsus_triliun").sum().alias("total_triliun")
    ).sort("total_triliun", descending=True)
    
    fig2 = px.bar(
        df_periode.to_pandas(), x="periode", y="total_triliun",
        color="periode",
        color_discrete_sequence=["#7b2ff7", "#ff6b9d"],
        labels={"total_triliun": "Rupiah (Triliun)", "periode": "Periode"},
    )
    fig2.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", size=12),
        height=500,
        showlegend=False,
        margin=dict(l=0, r=20, t=10, b=10),
    )
    st.plotly_chart(fig2, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
st.markdown("#### Tabel Data Lengkap")
st.dataframe(df.to_pandas(), use_container_width=True)

tampilkan_catatan_sumber()
