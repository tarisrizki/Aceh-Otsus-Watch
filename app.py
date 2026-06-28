"""
Aceh Otsus Watch
Home Page — Premium Modern Dashboard
"""
import streamlit as st
from utils.ui_components import apple_metric_card, PREMIUM_CSS, page_header

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="OtsusImpact | Aceh Fiscal Intelligence",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown("""
<style>
/* ── Hero Section ── */
.hero-container {
    text-align: center;
    padding: 3rem 1rem 2rem;
    animation: fadeInDown 0.8s ease-out;
}
.hero-title {
    font-size: 3.5rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 0.5rem;
    letter-spacing: -0.02em;
}
.hero-subtitle {
    font-size: 1.3rem;
    color: #8e8e93;
    font-weight: 400;
    letter-spacing: 0.02em;
}
.hero-badge {
    display: inline-block;
    background: rgba(10, 132, 255, 0.15);
    border: 1px solid rgba(10, 132, 255, 0.3);
    color: #0A84FF;
    padding: 0.4rem 1rem;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
    margin-top: 1.5rem;
    letter-spacing: 0.05em;
}

/* ── Metric Cards ── */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 1.2rem;
    margin: 2rem 0;
}
.metric-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.5rem;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 3px;
    border-radius: 16px 16px 0 0;
}
.metric-card:hover {
    transform: translateY(-4px);
    border-color: rgba(255,255,255,0.15);
    box-shadow: 0 20px 40px rgba(0,0,0,0.3);
}
.metric-card.gold::before { background: linear-gradient(90deg, #ffd200, #f7971e); }
.metric-card.red::before { background: linear-gradient(90deg, #ff6b9d, #ef4444); }
.metric-card.emerald::before { background: linear-gradient(90deg, #11998e, #38ef7d); }
.metric-card.blue::before { background: linear-gradient(90deg, #00d2ff, #3a7bd5); }

.metric-icon {
    font-size: 2rem;
    margin-bottom: 0.5rem;
}
.metric-value {
    font-size: 2.2rem;
    font-weight: 700;
    color: #fff;
    line-height: 1.1;
}
.metric-label {
    font-size: 0.85rem;
    color: rgba(255,255,255,0.6);
    font-weight: 400;
    margin-top: 0.5rem;
}
.metric-delta {
    font-size: 0.8rem;
    margin-top: 0.3rem;
    font-weight: 500;
}
.delta-down { color: #ef4444; }
.delta-up { color: #38ef7d; }

/* ── Feature Cards ── */
.feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 1.2rem;
    margin: 2rem 0;
}
.feature-card {
    background: rgba(255,255,255,0.03);
    backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 1.8rem;
    transition: all 0.3s ease;
}
.feature-card:hover {
    background: rgba(255,255,255,0.06);
    border-color: rgba(255,255,255,0.12);
    transform: translateY(-2px);
}
.feature-icon {
    font-size: 1.8rem;
    margin-bottom: 0.8rem;
}
.feature-title {
    font-size: 1.1rem;
    font-weight: 600;
    color: #fff;
    margin-bottom: 0.4rem;
}
.feature-desc {
    font-size: 0.85rem;
    color: rgba(255,255,255,0.45);
    line-height: 1.5;
}

/* ── Info Box ── */
.info-box {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 16px;
    padding: 1.5rem 2rem;
    margin: 2rem 0;
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
}
.info-box h4 {
    color: #ffffff !important;
    margin-top: 0 !important;
    margin-bottom: 0.5rem !important;
}

/* ── Section Headers ── */
.section-header {
    font-size: 1.3rem;
    font-weight: 600;
    color: rgba(255,255,255,0.85);
    margin: 2.5rem 0 0.5rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.section-line {
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(255,255,255,0.15), transparent);
}

/* ── Footer ── */
.footer {
    text-align: center;
    padding: 2rem 0;
    color: rgba(255,255,255,0.25);
    font-size: 0.78rem;
    border-top: 1px solid rgba(255,255,255,0.05);
    margin-top: 3rem;
}

/* ── Animations ── */
@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-20px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Fix Streamlit defaults for dark theme */
.stMarkdown, .stText, p, span, label {
    color: rgba(255,255,255,0.8) !important;
}
h1, h2, h3 {
    color: #fff !important;
}
</style>
""", unsafe_allow_html=True)


# ── Hero Section ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-container">
    <div class="hero-title">OtsusImpact</div>
    <div class="hero-subtitle">Aceh Fiscal Intelligence Platform</div>
    <div class="hero-badge">EVALUASI DANA OTONOMI KHUSUS ACEH 2008–2026</div>
</div>
""", unsafe_allow_html=True)

# ── Metric Cards ─────────────────────────────────────────────────────────────
from utils.loader import load_otsus_total
df_otsus_total_raw = load_otsus_total()
if not df_otsus_total_raw.is_empty():
    df_otsus = df_otsus_total_raw.to_pandas()
    total_otsus_triliun = df_otsus["total_otsus_triliun"].sum()
    min_year = df_otsus["tahun"].min()
    max_year = df_otsus["tahun"].max()
    metric_title = f"Rp {total_otsus_triliun:.2f} T"
    metric_sub = f"Akumulasi {min_year}–{max_year}"
else:
    metric_title = "Data Kosong"
    metric_sub = "-"

cols = st.columns(4)
with cols[0]:
    st.markdown(apple_metric_card("Total Dana Otsus", metric_title, metric_sub), unsafe_allow_html=True)
with cols[1]:
    st.markdown(apple_metric_card("Tahun Berakhir", "2027", "↓ 1 tahun lagi"), unsafe_allow_html=True)
with cols[2]:
    st.markdown(apple_metric_card("Kemiskinan Aceh (2024)", "12,64%", "Turun dari 23,55% (2008)"), unsafe_allow_html=True)
with cols[3]:
    st.markdown(apple_metric_card("Kabupaten/Kota Dianalisis", "23", "Provinsi Aceh"), unsafe_allow_html=True)


# ── Section: Features ────────────────────────────────────────────────────────
st.markdown("""
<div class="section-header">
    Navigasi Platform
    <div class="section-line"></div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("""
    <div class="glass-card">
        <h4 style="margin-top:0;">1. Alokasi & Distribusi</h4>
        <p style="font-size: 0.9rem; color: #8e8e93;">Tren penerimaan Dana Otsus Aceh dan Ketergantungan Fiskal (Otsus vs PAD).</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("""
    <div class="glass-card">
        <h4 style="margin-top:0;">4. Forecasting 2027 (ML)</h4>
        <p style="font-size: 0.9rem; color: #8e8e93;">Proyeksi Machine Learning untuk kemiskinan dan IPM pasca berakhirnya Otsus.</p>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown("""
    <div class="glass-card">
        <h4 style="margin-top:0;">2. Dampak Sosiokonomi</h4>
        <p style="font-size: 0.9rem; color: #8e8e93;">Membandingkan efektivitas pengentasan kemiskinan dan IPM Aceh vs Rata-rata Nasional.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("""
    <div class="glass-card">
        <h4 style="margin-top:0;">5. AI & Laporan PDF</h4>
        <p style="font-size: 0.9rem; color: #8e8e93;">Tanya data langsung kepada AI Groq LLM atau unduh ringkasan eksekutif PDF.</p>
    </div>
    """, unsafe_allow_html=True)
with c3:
    st.markdown("""
    <div class="glass-card">
        <h4 style="margin-top:0;">3. Opini Publik (NLP)</h4>
        <p style="font-size: 0.9rem; color: #8e8e93;">Analisis sentimen Media menggunakan IndoBERT. Menangkap realita opini masyarakat.</p>
    </div>
    """, unsafe_allow_html=True)

# ── Footer ───────────────────────────────────────────────────────────────────
from utils.loader import tampilkan_catatan_sumber
st.markdown("<br><br>", unsafe_allow_html=True)
tampilkan_catatan_sumber()

st.markdown("""
<div class="footer">
    OtsusImpact • Dibangun dengan data terbuka 100% gratis<br>
    OpenData Aceh • BPKA Aceh • Google News RSS • Groq AI
</div>
""", unsafe_allow_html=True)
