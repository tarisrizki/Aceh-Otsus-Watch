"""Halaman 5: Validasi Media"""
import streamlit as st
import polars as pl
import plotly.express as px
from utils.loader import load_gdelt, tampilkan_catatan_sumber
from utils.ui_components import PREMIUM_CSS, page_header

st.set_page_config(page_title="Validasi Media | Aceh Otsus Watch", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Apa Kata Media tentang Dana Otsus?", "Analisis sentimen berita (via Google News RSS) dan liputan lokal terkait efektivitas dana otonomi khusus"), unsafe_allow_html=True)

df_gdelt = load_gdelt()

if df_gdelt.is_empty():
    st.info("Data berita belum tersedia. Silakan jalankan `python scripts/fetch_gdelt.py` untuk mengambil data berita terbaru dari Google News RSS.")
    st.stop()

# ── Sentimen Overview ────────────────────────────────────────────────────────
st.markdown("#### Distribusi Sentimen Berita Otsus")
# Assume we have tone in the dataset. If we fetched for multiple topics, filter by 'otsus' if 'topic' exists, else use all.
if "topic" in df_gdelt.columns:
    df_otsus = df_gdelt.filter(pl.col("topic") == "otsus")
else:
    df_otsus = df_gdelt

if df_otsus.is_empty():
    st.warning("Tidak ditemukan berita dengan topik 'otsus'. Pastikan `ACEH_KEYWORDS_GDELT` dikonfigurasi dan script dijalankan.")
    st.stop()

col1, col2 = st.columns([2, 3])

with col1:
    if "tone" in df_otsus.columns:
        avg_tone = df_otsus["tone"].mean()
        if avg_tone > 0:
            status = "Positif"
            color = "#38ef7d"
        elif avg_tone > -2:
            status = "Netral"
            color = "#00d2ff"
        else:
            status = "Negatif"
            color = "#ef4444"
            
        st.markdown(f"""
        <div class="glass-card">
            <div style='text-align: center; font-size: 1.1rem; color: rgba(255,255,255,0.7);'>Rata-rata Sentimen Media</div>
            <div style='text-align: center; font-size: 3.5rem; font-weight: bold; color: {color};'>{avg_tone:.2f}</div>
            <div style='text-align: center; font-size: 1.5rem; color: {color};'>{status}</div>
            <div style='text-align: center; font-size: 0.85rem; margin-top: 1rem; color: rgba(255,255,255,0.4);'>Berdasarkan {len(df_otsus)} artikel berita</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.write("")
        st.markdown("""
        <div class="glass-card">
            <h4 style="margin-top: 0;">Data Resmi vs Sentimen Media</h4>
            <p style="color: rgba(255,255,255,0.8); font-size: 0.95rem;">Pemerintah sering merilis data bahwa Dana Otsus berhasil membangun infrastruktur dan menekan angka kemiskinan. Namun, validasi media di atas menunjukkan bagaimana realita di lapangan ditangkap oleh pemberitaan.</p>
        </div>
        """, unsafe_allow_html=True)

with col2:
    if "seendate" in df_otsus.columns and "tone" in df_otsus.columns:
        df_plot = df_otsus.with_columns(
            pl.col("seendate").str.strptime(pl.Datetime, "%Y%m%dT%H%M%SZ", strict=False).dt.date().alias("tanggal")
        ).drop_nulls("tanggal")
        
        if not df_plot.is_empty():
            df_trend = df_plot.group_by("tanggal").agg(
                pl.col("tone").mean().alias("avg_tone")
            ).sort("tanggal")
            
            fig = px.line(
                df_trend.to_pandas(), x="tanggal", y="avg_tone",
                markers=True,
                labels={"avg_tone": "Skor Tone", "tanggal": "Tanggal"},
                title="Timeline Sentimen Berita Otsus"
            )
            # Add zero line
            fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.2)")
            
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
                height=350, margin=dict(l=0, r=20, t=40, b=10),
                xaxis=dict(showgrid=False, zeroline=False),
                yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
            )
            fig.update_traces(line=dict(color="#0A84FF", width=3, shape="spline"), marker=dict(size=8, color="#0A84FF"))
            st.plotly_chart(fig, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ── Berita Terbaru ───────────────────────────────────────────────────────────
st.markdown("#### Berita Terbaru tentang Dana Otsus")

if "title" in df_otsus.columns and "url" in df_otsus.columns:
    df_recent = df_otsus.sort("seendate", descending=True).head(20)
    for row in df_recent.iter_rows(named=True):
        title = row.get("title", "Untitled")
        url = row.get("url", "#")
        domain = row.get("domain", "Unknown Source")
        tone = row.get("tone", 0.0)
        
        if tone > 0:
            badge_class = "badge-success"
            tone_label = "Positif"
        elif tone > -2:
            badge_class = "badge-info"
            tone_label = "Netral"
        else:
            badge_class = "badge-danger"
            tone_label = "Negatif"
            
        st.markdown(f"""
        <div style="padding: 1rem; border-bottom: 1px solid rgba(255,255,255,0.1);">
            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                    <a href="{url}" target="_blank" style="color: #00d2ff; text-decoration: none; font-weight: 600; font-size: 1.05rem;">{title}</a>
                    <div style="color: rgba(255,255,255,0.5); font-size: 0.85rem; margin-top: 0.3rem;">Sumber: {domain}</div>
                </div>
                <div class="badge {badge_class}" style="min-width: 80px; text-align: center;">{tone_label} ({tone:.1f})</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
tampilkan_catatan_sumber()
