"""Halaman 2: Distribusi per Kabupaten"""
import streamlit as st
import polars as pl
import plotly.express as px
import json
from utils.loader import load_otsus_kabupaten, tampilkan_catatan_sumber, get_tahun_list
from utils.ui_components import PREMIUM_CSS, page_header

st.set_page_config(page_title="Distribusi Kabupaten | Aceh Otsus Watch", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Distribusi Dana Otsus per Kabupaten/Kota", "Alokasi dana otsus untuk 23 Kabupaten/Kota di Provinsi Aceh"), unsafe_allow_html=True)

df = load_otsus_kabupaten()

if df.is_empty():
    st.warning("Data Otsus per kabupaten belum tersedia.")
    st.stop()


# ── Sidebar Filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Pengaturan")
    tahun_list = get_tahun_list()
    tahun_list.insert(0, "Total Kumulatif (2008-2020)")
    sel_tahun = st.selectbox("Pilih Tahun:", tahun_list)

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
        color_continuous_scale=["#0A84FF", "#FF9F0A", "#FF375F"],
        labels={"dana_otsus_miliar": "Miliar Rupiah", "kabupaten": ""},
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
        height=700,
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=0, r=20, t=10, b=10),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("#### Peta Distribusi")
    try:
        with open("data/raw/aceh_kabupaten.geojson", "r", encoding="utf-8") as f:
            aceh_geojson = json.load(f)
            
        map_df = df_filtered.to_pandas()
        
        map_fig = px.choropleth(
            map_df,
            geojson=aceh_geojson,
            locations="kabupaten",
            featureidkey="properties.NAME_2",
            color="dana_otsus_miliar",
            hover_name="kabupaten",
            hover_data={"dana_otsus_miliar": ":.1f", "kabupaten": False},
            color_continuous_scale=["#111111", "#0A84FF", "#FF375F"], 
            labels={"dana_otsus_miliar": "Dana (Miliar Rp)"}
        )
        map_fig.update_geos(
            fitbounds="locations",
            visible=False,
            bgcolor="rgba(0,0,0,0)"
        )
        map_fig.update_traces(
            marker_line_width=1, 
            marker_line_color="rgba(255,255,255,0.2)",
            hovertemplate="<b>%{hovertext}</b><br>Dana Otsus = Rp %{customdata[0]} Miliar<extra></extra>"
        )
        map_fig.update_layout(
            margin={"r":0,"t":0,"l":0,"b":0},
            paper_bgcolor="#111111", 
            plot_bgcolor="#111111",
            showlegend=False,
            coloraxis_showscale=False,
            hoverlabel=dict(
                bgcolor="#000000",
                font_size=14,
                font_family="Inter",
                font_color="white"
            ),
            height=450
        )
        
        st.markdown('<div class="glass-card" style="padding: 10px; border-radius: 16px;">', unsafe_allow_html=True)
        st.plotly_chart(map_fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Add legend below map
        st.markdown("""
        <div style="display: flex; justify-content: center; gap: 20px; font-size: 0.85rem; margin-top: -5px; color: rgba(255,255,255,0.7);">
            <div style="display: flex; align-items: center; gap: 5px;"><div style="width: 12px; height: 12px; background: #111111; border: 1px solid rgba(255,255,255,0.2); border-radius: 2px;"></div> Rendah</div>
            <div style="display: flex; align-items: center; gap: 5px;"><div style="width: 12px; height: 12px; background: #0A84FF; border-radius: 2px;"></div> Sedang</div>
            <div style="display: flex; align-items: center; gap: 5px;"><div style="width: 12px; height: 12px; background: #FF375F; border-radius: 2px;"></div> Tinggi</div>
        </div>
        """, unsafe_allow_html=True)
        
    except Exception as e:
        st.info(f"Peta belum tersedia. Error: {e}")

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
st.markdown("#### Tabel Data")
st.dataframe(df_filtered.to_pandas(), width="stretch")

# Download CSV
csv = df_filtered.to_pandas().to_csv(index=False).encode('utf-8')
st.download_button(
    label="⬇️ Download Data as CSV",
    data=csv,
    file_name=f'otsus_kabupaten_{sel_tahun}.csv',
    mime='text/csv',
)

tampilkan_catatan_sumber()
