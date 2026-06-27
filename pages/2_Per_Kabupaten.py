"""Halaman 2: Distribusi per Kabupaten"""
import streamlit as st
import polars as pl
import plotly.express as px
from utils.loader import load_otsus_kabupaten, tampilkan_catatan_sumber, get_tahun_list
from utils.ui_components import PREMIUM_CSS, page_header
from utils.geo_utils import create_choropleth_map

st.set_page_config(page_title="Distribusi Kabupaten | Aceh Otsus Watch", page_icon="🗺️", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Distribusi Dana Otsus per Kabupaten/Kota", "Alokasi dana otsus untuk 23 Kabupaten/Kota di Provinsi Aceh", "🗺️"), unsafe_allow_html=True)

df = load_otsus_kabupaten()

if df.is_empty():
    st.warning("Data Otsus per kabupaten belum tersedia.")
    st.stop()

# ── Info Note ────────────────────────────────────────────────────────────────
st.info("💡 Data detail per kabupaten tersedia 2008-2020. Untuk 2021-2026 hanya tersedia data total provinsi.")

# ── Filter ───────────────────────────────────────────────────────────────────
tahun_list = get_tahun_list()
tahun_list.insert(0, "Total Kumulatif (2008-2020)")

sel_tahun = st.selectbox("Pilih Tahun", tahun_list)

if sel_tahun == "Total Kumulatif (2008-2020)":
    df_filtered = df.group_by("kabupaten").agg(
        pl.col("dana_otsus_miliar").sum().alias("dana_otsus_miliar")
    ).sort("dana_otsus_miliar", descending=True)
    title_suffix = "Total Kumulatif 2008-2020"
else:
    df_filtered = df.filter(pl.col("tahun") == sel_tahun).sort("dana_otsus_miliar", descending=True)
    title_suffix = f"Tahun {sel_tahun}"

col1, col2 = st.columns([3, 2])

with col1:
    st.markdown(f"#### Peringkat Penerimaan Otsus ({title_suffix})")
    fig = px.bar(
        df_filtered.to_pandas(), x="dana_otsus_miliar", y="kabupaten",
        orientation="h",
        color="dana_otsus_miliar",
        color_continuous_scale=["#38ef7d", "#ffd200", "#ff6b9d"],
        labels={"dana_otsus_miliar": "Miliar Rupiah", "kabupaten": ""},
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter"),
        height=700,
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=0, r=20, t=10, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("#### Peta Distribusi")
    # Using streamlit_folium to display map
    from streamlit_folium import st_folium
    
    m = create_choropleth_map(
        data_df=df_filtered,
        value_col="dana_otsus_miliar",
        title=f"Distribusi Dana Otsus ({title_suffix}) - Miliar Rp",
        color_scale="YlOrRd"
    )
    
    if m:
        st_folium(m, width=400, height=500, use_container_width=True)
    else:
        st.info("Peta belum tersedia (data GeoJSON tidak ditemukan).")

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
st.markdown("#### Tabel Data")
st.dataframe(df_filtered.to_pandas(), use_container_width=True)

# Download CSV
csv = df_filtered.to_pandas().to_csv(index=False).encode('utf-8')
st.download_button(
    label="⬇️ Download Data as CSV",
    data=csv,
    file_name=f'otsus_kabupaten_{sel_tahun}.csv',
    mime='text/csv',
)

tampilkan_catatan_sumber()
