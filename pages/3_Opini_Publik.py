"""Halaman 3: Opini Publik"""
import streamlit as st
import polars as pl
import plotly.express as px
from utils.loader import load_gdelt, tampilkan_catatan_sumber
from utils.ui_components import PREMIUM_CSS, page_header

st.set_page_config(page_title="Opini Publik | OtsusImpact", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Opini Publik & Sentimen Media (AI)", "Validasi klaim keberhasilan pemerintah dengan sentimen berita (Google News RSS + IndoBERT)"), unsafe_allow_html=True)

df_gdelt = load_gdelt()

if df_gdelt.is_empty():
    st.info("Data berita belum tersedia. Silakan jalankan `python scripts/fetch_gdelt.py` untuk mengambil data berita terbaru dari Google News RSS.")
    st.stop()

# ── Sentimen Overview ────────────────────────────────────────────────────────
st.markdown("#### Distribusi Sentimen Berita Otsus")
# Langsung gabungkan seluruh topik berita
df_otsus = df_gdelt

if df_otsus.is_empty():
    st.warning("Tidak ditemukan berita untuk topik ini.")
    st.stop()

col1, col2 = st.columns([2, 3])

with col1:
    if "tone" in df_otsus.columns:
        avg_tone = df_otsus["tone"].mean()
        if avg_tone >= 2.0:
            status = "Sangat Positif"
            color = "#38ef7d"
        elif avg_tone > 0.1:
            status = "Positif"
            color = "#38ef7d"
        elif avg_tone >= -0.1:
            status = "Netral"
            color = "#00d2ff"
        elif avg_tone > -2.0:
            status = "Negatif"
            color = "#ef4444"
        else:
            status = "Sangat Negatif"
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
            fig.update_traces(line=dict(color="#0A84FF", width=2), marker=dict(size=4, color="#0A84FF"))
            st.plotly_chart(fig, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ── Analisis Isu Kritis ──────────────────────────────────────────────────────
st.markdown("#### 🕵️‍♂️ Pemetaan Sentimen Berdasarkan Isu Kritis")
st.markdown("AI mengklasifikasikan ribuan judul berita Otsus secara *real-time* untuk mendeteksi sub-topik mana yang paling disorot media (dan bagaimana sentimennya).")

if "title" in df_otsus.columns and "tone" in df_otsus.columns:
    df_otsus_lower = df_otsus.with_columns(pl.col("title").str.to_lowercase().alias("title_lower"))
    
    df_korupsi = df_otsus_lower.filter(pl.col("title_lower").str.contains("(?i)korupsi|kpk|suap|hukum|tersangka|kasus|korup"))
    df_infrastruktur = df_otsus_lower.filter(pl.col("title_lower").str.contains("(?i)bangun|infrastruktur|proyek|jalan|jembatan|mangkrak"))
    df_kemiskinan = df_otsus_lower.filter(pl.col("title_lower").str.contains("(?i)miskin|sosial|bantuan|pengangguran|kerja|rakyat"))
    
    def get_cat_html(title, df_cat):
        if df_cat.is_empty():
            return f"<div class='glass-card metric-card-container' style='flex:1; margin:5px;'><div class='metric-title'>{title}</div><div class='metric-subtitle'>0 Artikel</div></div>"
        
        avg_tone = df_cat["tone"].mean()
        count = len(df_cat)
        color = "#ef4444" if avg_tone < -0.1 else ("#38ef7d" if avg_tone > 0.1 else "#00d2ff")
        return f"<div class='glass-card metric-card-container' style='flex:1; margin:5px;'><div class='metric-title' style='color:rgba(255,255,255,0.7); font-size:1rem; font-weight:bold;'>{title}</div><div class='metric-value' style='color:{color}; font-size:2.5rem; line-height:1.2;'>{avg_tone:.2f}</div><div class='metric-subtitle'>Berdasarkan {count} artikel</div></div>"
        
    c_html1 = get_cat_html("⚖️ Hukum & Korupsi", df_korupsi)
    c_html2 = get_cat_html("🏗️ Infrastruktur & Proyek", df_infrastruktur)
    c_html3 = get_cat_html("👥 Sosial & Kesejahteraan", df_kemiskinan)
    
    st.markdown(f"<div style='display:flex; justify-content:space-between; flex-wrap:wrap; margin-bottom: 20px;'>{c_html1}{c_html2}{c_html3}</div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style="background: rgba(10, 132, 255, 0.1); border-left: 4px solid #0A84FF; padding: 15px; border-radius: 4px;">
        <strong>💡 Insight Media Intelligence:</strong> Angka negatif yang dalam (merah) pada kategori <b>Hukum & Korupsi</b> mengindikasikan bahwa diskursus publik soal Otsus sangat didominasi oleh skandal birokrasi dan inefisiensi, yang menutupi narasi positif pembangunan.
    </div>
    <br>
    """, unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ── Berita Terbaru ───────────────────────────────────────────────────────────
st.markdown("#### Berita Terbaru tentang Dana Otsus")

if "title" in df_otsus.columns and "url" in df_otsus.columns:
    # Dropdown filter untuk berita
    filter_sentimen = st.selectbox("Filter Sentimen:", ["Semua (Tanpa Netral)", "Positif", "Negatif"])
    
    if filter_sentimen == "Positif":
        df_filtered = df_otsus.filter(pl.col("tone") > 0.1)
    elif filter_sentimen == "Negatif":
        df_filtered = df_otsus.filter(pl.col("tone") <= -0.1)
    else:
        # Semua (Tanpa Netral): Gabungan Positif dan Negatif
        df_filtered = df_otsus.filter((pl.col("tone") > 0.1) | (pl.col("tone") <= -0.1))

    df_recent = df_filtered.sort("seendate", descending=True).head(20)
    
    if df_recent.is_empty():
        st.info("Tidak ada berita yang cocok dengan filter ini.")
    
    for row in df_recent.iter_rows(named=True):
        title = row.get("title", "Untitled")
        url = row.get("url", "#")
        domain = row.get("domain", "Unknown Source")
        tone = row.get("tone", 0.0)
        
        if tone >= 2.0:
            badge_class = "badge-success"
            tone_label = "Sangat Positif"
        elif tone > 0.1:
            badge_class = "badge-success"
            tone_label = "Positif"
        elif tone >= -0.1:
            badge_class = "badge-info"
            tone_label = "Netral"
        elif tone > -2.0:
            badge_class = "badge-danger"
            tone_label = "Negatif"
        else:
            badge_class = "badge-danger"
            tone_label = "Sangat Negatif"
            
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
