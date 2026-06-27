"""Halaman 3: Efektivitas IPM"""
import streamlit as st
import polars as pl
import plotly.express as px
from utils.loader import load_otsus_kabupaten, load_ipm_kabupaten, tampilkan_catatan_sumber
from utils.ui_components import PREMIUM_CSS, page_header

st.set_page_config(page_title="Efektivitas IPM | Aceh Otsus Watch", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Efektivitas: Berapa IPM yang Didapat per Miliar Otsus?", "Analisis korelasi antara total dana yang diterima dengan peningkatan Indeks Pembangunan Manusia (IPM)"), unsafe_allow_html=True)

df_otsus = load_otsus_kabupaten()
df_ipm = load_ipm_kabupaten()

if df_otsus.is_empty() or df_ipm.is_empty():
    st.warning("Data Otsus atau IPM belum tersedia.")
    st.stop()

# ── Hitung Efisiensi ─────────────────────────────────────────────────────────
# Total Otsus 2008-2020
df_otsus_total = df_otsus.group_by("kabupaten").agg(
    pl.col("dana_otsus_miliar").sum().alias("total_otsus_miliar")
)

# Delta IPM (2010 vs 2023)
# Note: Kolom ipm ada di df_ipm (kabupaten, tahun, ipm, kategori)
ipm_2010 = df_ipm.filter(pl.col("tahun") == 2010).select(["kabupaten", "ipm"]).rename({"ipm": "ipm_2010"})
ipm_2023 = df_ipm.filter(pl.col("tahun") == 2023).select(["kabupaten", "ipm"]).rename({"ipm": "ipm_2023"})

df_delta = ipm_2010.join(ipm_2023, on="kabupaten", how="inner")
df_delta = df_delta.with_columns(
    (pl.col("ipm_2023") - pl.col("ipm_2010")).alias("delta_ipm")
)

# Join Otsus and IPM
df_merged = df_otsus_total.join(df_delta, on="kabupaten", how="inner")

# Hitung Efisiensi
df_merged = df_merged.with_columns([
    (pl.col("delta_ipm") / pl.col("total_otsus_miliar") * 1000).alias("efisiensi"),  # dikali 1000 agar angkanya enak dibaca
]).sort("efisiensi", descending=False) # Ascending so highest is at the top in horizontal bar chart

# ── Visualisasi ──────────────────────────────────────────────────────────────

col1, col2 = st.columns([3, 2])

with col1:
    st.markdown("#### Peringkat Efektivitas Otsus terhadap IPM (2008-2020)")
    fig = px.bar(
        df_merged.to_pandas(), 
        x="efisiensi", y="kabupaten",
        orientation="h",
        color="efisiensi",
        color_continuous_scale=["#FF375F", "#FF9F0A", "#30D158"],  # Merah (rendah) -> Hijau (tinggi)
        labels={
            "efisiensi": "Skor Efektivitas (Kenaikan per Miliar Rp)", 
            "kabupaten": ""
        }
    )
    fig.update_traces(marker_line_width=0)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
        height=600,
        coloraxis_colorbar=dict(title="Skor Efisiensi"),
        margin=dict(l=0, r=20, t=10, b=10),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("#### Insight Otomatis")
    if not df_merged.is_empty():
        # Kabupaten paling efisien
        most_efficient = df_merged.sort("efisiensi", descending=True).row(0, named=True)
        # Kabupaten paling tidak efisien
        least_efficient = df_merged.sort("efisiensi", descending=False).row(0, named=True)
        # Kabupaten penerima otsus terbanyak
        max_otsus = df_merged.sort("total_otsus_miliar", descending=True).row(0, named=True)
        
        st.markdown(f"""
        <div class="glass-card">
            <h4 style="color: #30D158;">Paling Efisien</h4>
            <p><strong>{most_efficient['kabupaten']}</strong> menghasilkan kenaikan IPM terbesar 
            (+{most_efficient['delta_ipm']:.2f}) relatif terhadap dana Otsus yang diterima 
            (Rp {most_efficient['total_otsus_miliar']:,.0f} miliar).</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="glass-card">
            <h4 style="color: #FF375F;">Perlu Perhatian</h4>
            <p><strong>{least_efficient['kabupaten']}</strong> memiliki efisiensi konversi terendah. 
            Hanya naik +{least_efficient['delta_ipm']:.2f} poin IPM meskipun menerima 
            Rp {least_efficient['total_otsus_miliar']:,.0f} miliar.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="glass-card">
            <h4 style="color: #0A84FF;">Dana Terbesar</h4>
            <p><strong>{max_otsus['kabupaten']}</strong> menerima Otsus terbesar (Rp {max_otsus['total_otsus_miliar']:,.0f} miliar).
            IPM-nya naik +{max_otsus['delta_ipm']:.2f} poin. Efisiensi konversinya 
            berada di peringkat {df_merged.select(pl.arg_where(pl.col("kabupaten") == max_otsus['kabupaten'])).item() + 1} dari {len(df_merged)} kabupaten.</p>
        </div>
        """, unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
st.markdown("#### Tabel Data Efisiensi")
st.dataframe(df_merged.to_pandas().style.format({"total_otsus_miliar": "{:,.2f}", "efisiensi": "{:.4f}"}), width="stretch")

tampilkan_catatan_sumber()
