"""
Aceh Otsus Watch
Home Page — Premium Modern Dashboard
"""
import streamlit as st
import polars as pl
from pathlib import Path

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Aceh Otsus Watch",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Premium CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #1a1a2e 40%, #16213e 100%);
}
.stSidebar > div:first-child {
    background: linear-gradient(180deg, #0f0c29 0%, #1a1a2e 100%);
    border-right: 1px solid rgba(255,255,255,0.05);
}

/* ── Hero Section ── */
.hero-container {
    text-align: center;
    padding: 3rem 1rem 2rem;
    animation: fadeInDown 0.8s ease-out;
}
.hero-title {
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #ffd200, #ff6b9d);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.5rem;
    letter-spacing: -0.02em;
}
.hero-subtitle {
    font-size: 1.3rem;
    color: rgba(255,255,255,0.7);
    font-weight: 400;
    letter-spacing: 0.02em;
}
.hero-badge {
    display: inline-block;
    background: rgba(255,210,0,0.15);
    border: 1px solid rgba(255,210,0,0.3);
    color: #ffd200;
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
    background: rgba(0, 210, 255, 0.05);
    border: 1px solid rgba(0, 210, 255, 0.2);
    border-radius: 16px;
    padding: 1.5rem 2rem;
    margin: 2rem 0;
}
.info-box h4 {
    color: #00d2ff !important;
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
    <div class="hero-title">🏛️ Aceh Otsus Watch</div>
    <div class="hero-subtitle">Rp104 Triliun. 16 Tahun. Hasilnya Apa?</div>
    <div class="hero-badge">EVALUASI DANA OTONOMI KHUSUS ACEH 2008–2026</div>
</div>
""", unsafe_allow_html=True)

# ── Metric Cards ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="metric-grid">
    <div class="metric-card gold">
        <div class="metric-icon">💰</div>
        <div class="metric-value">Rp 104,23 T</div>
        <div class="metric-label">Total Dana Otsus Diterima</div>
        <div class="metric-delta">Akumulasi 2008–2024</div>
    </div>
    <div class="metric-card red">
        <div class="metric-icon">⏳</div>
        <div class="metric-value">2027</div>
        <div class="metric-label">Tahun Berakhir</div>
        <div class="metric-delta delta-down">↓ 1 tahun lagi</div>
    </div>
    <div class="metric-card emerald">
        <div class="metric-icon">📉</div>
        <div class="metric-value">12,64%</div>
        <div class="metric-label">Kemiskinan Aceh (2024)</div>
        <div class="metric-delta delta-up">Turun dari 23,55% (2008)</div>
    </div>
    <div class="metric-card blue">
        <div class="metric-icon">🏛️</div>
        <div class="metric-value">23</div>
        <div class="metric-label">Kabupaten/Kota Dianalisis</div>
        <div class="metric-delta">Provinsi Aceh</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Info Box ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="info-box">
    <h4>Mengapa platform ini dibuat?</h4>
    <p>Aceh menerima dana khusus senilai <strong>Rp 104 triliun lebih</strong> sejak 2008. 
    Namun hingga 2024, Aceh masih menjadi <strong>provinsi termiskin di Sumatera</strong>. 
    Dana Otsus berakhir permanen di <strong>2027</strong> — tinggal satu tahun lagi.</p>
    <p style="margin-bottom: 0;">Platform ini menyajikan analisis data untuk menjawab satu pertanyaan kritis:<br>
    <em>uang sebesar itu sudah dipakai untuk apa, dan apa dampaknya terhadap rakyat Aceh?</em></p>
</div>
""", unsafe_allow_html=True)

# ── Section: Features ────────────────────────────────────────────────────────
st.markdown("""
<div class="section-header">
    Navigasi Platform
    <div class="section-line"></div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="feature-grid">
    <div class="feature-card">
        <div class="feature-icon">💰</div>
        <div class="feature-title">Total Dana Otsus</div>
        <div class="feature-desc">Tren penerimaan Dana Otsus Aceh dari APBN 2008-2026. Periode 2% DAU vs 1% DAU.</div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">🗺️</div>
        <div class="feature-title">Distribusi per Kabupaten</div>
        <div class="feature-desc">Melihat kabupaten mana yang paling banyak menerima dana Otsus (2008-2020).</div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">📊</div>
        <div class="feature-title">Efektivitas IPM</div>
        <div class="feature-desc">Menganalisis seberapa efisien konversi Dana Otsus menjadi peningkatan Indeks Pembangunan Manusia.</div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">📉</div>
        <div class="feature-title">Otsus vs Kemiskinan</div>
        <div class="feature-desc">Membandingkan kucuran triliunan rupiah dengan tren kemiskinan per kabupaten.</div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">📰</div>
        <div class="feature-title">Validasi Media</div>
        <div class="feature-desc">Sentimen GDELT. Apakah klaim sukses pemerintah sesuai dengan realita yang dilaporkan media?</div>
    </div>
    <div class="feature-card">
        <div class="feature-icon">🤖</div>
        <div class="feature-title">Tanya Otsus (AI)</div>
        <div class="feature-desc">Tanyakan data langsung kepada AI. Contoh: "Kabupaten mana yang paling efisien?"</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Footer ───────────────────────────────────────────────────────────────────
from utils.loader import tampilkan_catatan_sumber
st.markdown("<br><br>", unsafe_allow_html=True)
tampilkan_catatan_sumber()

st.markdown("""
<div class="footer">
    Aceh Otsus Watch • Dibangun dengan data terbuka 100% gratis<br>
    OpenData Aceh • BPKA Aceh • GDELT • Groq AI
</div>
""", unsafe_allow_html=True)
