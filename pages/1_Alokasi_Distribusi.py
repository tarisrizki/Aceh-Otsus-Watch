"""Halaman 1: Alokasi & Distribusi"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import polars as pl
import json
import numpy as np
from streamlit_echarts import st_echarts
from utils.loader import load_otsus_total, load_otsus_kabupaten, tampilkan_catatan_sumber, get_tahun_list
from utils.ui_components import PREMIUM_CSS, page_header, apple_metric_card

st.set_page_config(page_title="Alokasi & Distribusi | OtsusImpact", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Alokasi & Distribusi Dana Otsus", "Tren penerimaan provinsi dan penyaluran ke 23 Kabupaten/Kota di Aceh"), unsafe_allow_html=True)

df_total = load_otsus_total()
df_kab = load_otsus_kabupaten()

if df_total.is_empty() or df_kab.is_empty():
    st.warning("Data Otsus belum tersedia. Jalankan script build_parquet.py.")
    st.stop()

# ── Metrics ──────────────────────────────────────────────────────────────────
total_otsus_triliun = df_total["total_otsus_triliun"].sum()

min_tahun_otsus = df_total["tahun"].min()
max_tahun_otsus = df_total["tahun"].max()

cols = st.columns(2)
with cols[0]:
    st.markdown(apple_metric_card("Total Otsus Diterima", f"Rp {total_otsus_triliun:.2f} Triliun", f"Akumulasi {min_tahun_otsus}-{max_tahun_otsus}"), unsafe_allow_html=True)
with cols[1]:
    sisa_waktu = max(0, 2027 - max_tahun_otsus)
    st.markdown(apple_metric_card("Sisa Waktu", f"{sisa_waktu} Tahun", "Dana Otsus berakhir permanen pada 2027"), unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📈 Tren Penerimaan (Provinsi)", "🗺️ Distribusi (Kabupaten)", "⚖️ Ketergantungan Fiskal", "⚠️ Evaluasi SiLPA"])

# =============================================================================
# TAB 1: Tren Penerimaan
# =============================================================================
with tab1:
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown("#### Tren Penerimaan per Tahun")
        df_pd = df_total.to_pandas()
        tahun_list = df_pd["tahun"].astype(str).tolist()
        otsus_list = df_pd["total_otsus_triliun"].tolist()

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
                        "data": [{"xAxis": "2022", "name": "Akhir Periode 2% DAU"}]
                    }
                }
            ]
        }
        st_echarts(options=options, height="450px")

    with col2:
        st.markdown("#### Total per Periode")
        df_periode = df_total.group_by("periode").agg(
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
            height=450,
            showlegend=False,
            margin=dict(l=0, r=20, t=10, b=10),
            xaxis=dict(showgrid=False, zeroline=False),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
        )
        st.plotly_chart(fig2, use_container_width=True)

# =============================================================================
# TAB 2: Distribusi Kabupaten
# =============================================================================
with tab2:
    with st.container():
        st.markdown("### Pengaturan Data Kabupaten")
        opt_tahun = get_tahun_list()
        opt_tahun.insert(0, "Total Kumulatif (2008-2020)")
        sel_tahun = st.selectbox("Pilih Tahun:", opt_tahun)

    if sel_tahun == "Total Kumulatif (2008-2020)":
        df_filtered = df_kab.group_by("kabupaten").agg(
            pl.col("dana_otsus_miliar").sum().alias("dana_otsus_miliar")
        ).sort("dana_otsus_miliar", descending=True)
        title_suffix = "Total Kumulatif 2008-2020"
    else:
        df_filtered = df_kab.filter(pl.col("tahun") == sel_tahun).sort("dana_otsus_miliar", descending=True)
        title_suffix = f"Tahun {sel_tahun}"

    col_map1, col_map2 = st.columns([3, 2])

    with col_map1:
        st.markdown(f"#### Peringkat Penerimaan Otsus ({title_suffix})")
        fig = px.bar(
            df_filtered.to_pandas(), x="dana_otsus_miliar", y="kabupaten",
            orientation="h",
            color="dana_otsus_miliar",
            color_continuous_scale=["#0A84FF", "#FF9F0A", "#FF375F"],
            labels={"dana_otsus_miliar": "Miliar Rupiah", "kabupaten": ""},
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
            height=600, showlegend=False, coloraxis_showscale=False,
            margin=dict(l=0, r=20, t=10, b=10),
            xaxis=dict(showgrid=False, zeroline=False),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False)
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_map2:
        st.markdown("#### Peta Distribusi")
        try:
            with open("data/raw/aceh_kabupaten.geojson", "r", encoding="utf-8") as f:
                aceh_geojson = json.load(f)
                
            map_df = df_filtered.to_pandas()
            map_fig = px.choropleth(
                map_df, geojson=aceh_geojson, locations="kabupaten",
                featureidkey="properties.NAME_2", color="dana_otsus_miliar",
                hover_name="kabupaten", hover_data={"dana_otsus_miliar": ":.1f", "kabupaten": False},
                color_continuous_scale=["#111111", "#0A84FF", "#FF375F"], 
                labels={"dana_otsus_miliar": "Dana (Miliar Rp)"}
            )
            map_fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
            map_fig.update_traces(
                marker_line_width=1, marker_line_color="rgba(255,255,255,0.2)",
                hovertemplate="<b>%{hovertext}</b><br>Dana Otsus = Rp %{customdata[0]} Miliar<extra></extra>"
            )
            map_fig.update_layout(
                margin={"r":0,"t":0,"l":0,"b":0}, paper_bgcolor="#111111", plot_bgcolor="#111111",
                showlegend=False, coloraxis_showscale=False, height=450,
                hoverlabel=dict(bgcolor="#000000", font_size=14, font_family="Inter", font_color="white")
            )
            
            st.markdown('<div class="glass-card" style="padding: 10px; border-radius: 16px;">', unsafe_allow_html=True)
            st.plotly_chart(map_fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Hitung Ketimpangan Anggaran antar Kabupaten (Gini Alokasi)
            import numpy as np
            alokasi_array = map_df["dana_otsus_miliar"].to_numpy(dtype=np.float64)
            alokasi_sorted = np.sort(alokasi_array)
            n = len(alokasi_sorted)
            if n > 0 and np.sum(alokasi_sorted) > 0:
                idx = np.arange(1, n + 1)
                gini_alokasi = ((np.sum((2 * idx - n - 1) * alokasi_sorted)) / (n * np.sum(alokasi_sorted)))
            else:
                gini_alokasi = 0.0

            st.markdown(f"""
            <div class="glass-card" style="margin-top: 15px; border-left: 4px solid #FF9F0A;">
                <h4 style="margin-top:0; color:#FF9F0A;">⚖️ Indeks Favoritisme Politik (Gini Alokasi)</h4>
                <p style="color:rgba(255,255,255,0.8); line-height:1.6; margin-bottom:0;">
                Skor Ketimpangan Distribusi Otsus Antar-Kabupaten: <strong style="font-size:1.4em; color:#FF9F0A;">{gini_alokasi:.3f}</strong><br>
                <i>(Interpretasi: Angka di atas 0 menunjukkan ketidakmerataan. Metrik ini adalah "Sidik Jari" favoritisme. Alih-alih dibagi rata sesuai tingkat kemiskinan, dana Otsus sering disandera oleh tarik-menarik politik elit provinsi, membuat segelintir kabupaten panen proyek sementara wilayah pedalaman dibiarkan kekeringan anggaran).</i>
                </p>
            </div>
            """, unsafe_allow_html=True)
            
        except Exception as e:
            st.info(f"Peta belum tersedia. Error: {e}")

# =============================================================================
# TAB 3: Ketergantungan Fiskal
# =============================================================================
with tab3:
    import pandas as pd
    from utils.loader import load_pad_aceh
    df_pad_aceh = load_pad_aceh()

    if df_pad_aceh.is_empty():
        st.info("Data PAD (Pendapatan Asli Daerah) belum tersedia.")
    else:
        st.markdown("#### Ketergantungan APBA terhadap Dana Otsus")
        st.markdown("""
        Analisis ini membandingkan proporsi Dana Otonomi Khusus terhadap Pendapatan Asli Daerah (PAD) Aceh secara historis.
        Kemandirian fiskal suatu daerah idealnya terlihat dari PAD yang terus tumbuh melebihi dana transfer pusat.
        """)
        
        df_pad_pd = df_pad_aceh.to_pandas()
        df_otsus_pad = df_total.to_pandas()
        df_merged_pad = pd.merge(df_pad_pd, df_otsus_pad, on="tahun", how="inner")
        
        fig_pad = go.Figure()
        fig_pad.add_trace(go.Bar(
            x=df_merged_pad["tahun"].astype(str), y=df_merged_pad["pad_triliun"], 
            name="PAD Aceh", marker_color="#34C759"
        ))
        fig_pad.add_trace(go.Bar(
            x=df_merged_pad["tahun"].astype(str), y=df_merged_pad["total_otsus_triliun"], 
            name="Dana Otsus", marker_color="#0A84FF"
        ))
        fig_pad.update_layout(
            barmode='stack',
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            yaxis_title="Triliun Rupiah", xaxis_title=""
        )
        st.plotly_chart(fig_pad, use_container_width=True)
        
        # Hitung Rasio Ketergantungan Rata-rata
        total_otsus_all = df_merged_pad["total_otsus_triliun"].sum()
        total_pad_all = df_merged_pad["pad_triliun"].sum()
        rasio_ketergantungan = (total_otsus_all / (total_otsus_all + total_pad_all)) * 100 if (total_otsus_all + total_pad_all) > 0 else 0
        
        st.markdown(f"""
        <div class="glass-card" style="margin-top: 1rem; border-left: 4px solid #FF375F;">
            <h4 style="margin-top:0;">🚨 Tingkat Ketergantungan Kritis</h4>
            <p style="color:rgba(255,255,255,0.8); margin-bottom: 0;">
            Rata-rata Rasio Ketergantungan Fiskal Aceh terhadap Dana Otsus mencapai <strong style="color: #FF375F; font-size: 1.2em;">{rasio_ketergantungan:.1f}%</strong> dari total kapasitas fiskal intinya.<br>
            <i>(Interpretasi: Tanpa adanya dana transfer khusus ini, lebih dari separuh kapasitas pembangunan Aceh akan runtuh seketika. Ini merupakan ancaman serius yang disebut sebagai <b>Fiscal Cliff</b> yang akan terjadi pada tahun 2027).</i>
            </p>
        </div>
        """, unsafe_allow_html=True)

# =============================================================================
# TAB 4: Evaluasi SiLPA
# =============================================================================
with tab4:
    from utils.constants import SILPA_APBA_TAHUNAN
    
    st.markdown("""
    <div class="glass-card" style="margin-bottom: 2rem;">
        <h4 style="margin-top:0; color:#38ef7d;">Amanat Undang-Undang No. 11 Tahun 2006 (UUPA)</h4>
        <p style="color:rgba(255,255,255,0.8); line-height:1.6;">
        Sesuai dengan Pasal 183 UUPA, Dana Otonomi Khusus Aceh sejatinya diamanatkan untuk disalurkan ke sektor-sektor <i>long run</i> (jangka panjang) yang krusial, meliputi: 
        <b>Infrastruktur, Pemberdayaan Ekonomi Rakyat, Pengentasan Kemiskinan, serta Pendidikan dan Kesehatan.</b>
        </p>
        <p style="color:rgba(255,255,255,0.8); line-height:1.6;">
        Namun, niat baik dari alokasi tersebut sering kali kandas di tahap <b>eksekusi</b>. Penyakit kronis dari pengelolaan APBA dan Dana Otsus adalah lambatnya proses tender, lemahnya perencanaan teknis, dan rendahnya daya serap anggaran, yang berujung pada membengkaknya angka <b>SiLPA (Sisa Lebih Pembiayaan Anggaran)</b> di penghujung tahun.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### Tren Dana Menganggur (SiLPA APBA)")

    tahun_list = [str(k) for k in sorted(SILPA_APBA_TAHUNAN.keys())]
    silpa_list = [SILPA_APBA_TAHUNAN[int(k)] for k in tahun_list]
    total_silpa = sum(silpa_list)

    min_tahun_silpa = min(tahun_list)
    max_tahun_silpa = max(tahun_list)
    
    st.markdown(f"""
    <div style="background: rgba(255, 55, 95, 0.1); border: 1px solid rgba(255, 55, 95, 0.3); border-radius: 8px; padding: 15px; margin-bottom: 20px;">
        <h3 style="margin: 0; color: #FF375F; text-align: center;">Total Dana Menganggur ({min_tahun_silpa}-{max_tahun_silpa}): Rp {total_silpa:.2f} Triliun</h3>
        <p style="margin: 5px 0 0 0; color: rgba(255,255,255,0.8); text-align: center; font-size: 0.9em;">
        Uang sebesar ini gagal disalurkan ke rakyat setiap tahunnya karena lambatnya tender dan buruknya perencanaan birokrasi.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Opportunity Cost
    rs_count = int(total_silpa * 1000 / 200)
    sekolah_count = int(total_silpa * 1000 / 5)
    blt_kk = (total_silpa * 1_000_000_000_000) / (3_000_000 * 5) # subsidi 3 jt/tahun selama 5 tahun

    st.markdown(f"""
    <h4 style="margin-top:0;">🛑 Biaya Peluang (Opportunity Cost) SiLPA</h4>
    <p style="color:rgba(255,255,255,0.8); font-size:0.9rem;">Secara matematis, uang Rp {total_silpa:.2f} Triliun yang gagal terserap ini setara dengan kehilangan:</p>
    <div style="display:flex; justify-content:space-between; flex-wrap:wrap; margin-bottom:20px;">
        <div class="glass-card" style="flex:1; margin:5px; text-align:center; border-bottom:3px solid #0A84FF;">
            <div style="font-size:3rem;">🏥</div>
            <h3 style="margin:10px 0; color:#0A84FF;">{rs_count}</h3>
            <p style="font-size:0.85rem; color:rgba(255,255,255,0.7); margin:0;">RSUD Tipe B Baru<br>(@ Rp200 Miliar)</p>
        </div>
        <div class="glass-card" style="flex:1; margin:5px; text-align:center; border-bottom:3px solid #30D158;">
            <div style="font-size:3rem;">🏫</div>
            <h3 style="margin:10px 0; color:#30D158;">{sekolah_count:,}</h3>
            <p style="font-size:0.85rem; color:rgba(255,255,255,0.7); margin:0;">Gedung Sekolah & Lab<br>(@ Rp5 Miliar)</p>
        </div>
        <div class="glass-card" style="flex:1; margin:5px; text-align:center; border-bottom:3px solid #FF9F0A;">
            <div style="font-size:3rem;">💵</div>
            <h3 style="margin:10px 0; color:#FF9F0A;">{blt_kk/1_000_000:.1f} Juta KK</h3>
            <p style="font-size:0.85rem; color:rgba(255,255,255,0.7); margin:0;">Dientaskan dr Miskin<br>(BLT Rp3 Jt/Thn x 5 Thn)</p>
        </div>
    </div>
    """, unsafe_allow_html=True)


    options_silpa = {
        "backgroundColor": "transparent",
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {"type": "shadow"},
            "backgroundColor": "#111111",
            "textStyle": {"color": "#fff"},
            "formatter": "{b} <br/>SiLPA: Rp {c} Triliun"
        },
        "grid": {"left": "3%", "right": "4%", "bottom": "3%", "top": "10%", "containLabel": True},
        "xAxis": [
            {
                "type": "category",
                "data": tahun_list,
                "axisLine": {"lineStyle": {"color": "rgba(255,255,255,0.2)"}},
                "axisLabel": {"color": "rgba(255,255,255,0.7)", "fontFamily": "Inter"}
            }
        ],
        "yAxis": [
            {
                "type": "value",
                "name": "Triliun Rupiah",
                "nameTextStyle": {"color": "rgba(255,255,255,0.7)"},
                "splitLine": {"lineStyle": {"color": "rgba(255,255,255,0.05)"}},
                "axisLabel": {"color": "rgba(255,255,255,0.7)", "fontFamily": "Inter"}
            }
        ],
        "series": [
            {
                "name": "SiLPA (Triliun Rp)",
                "type": "bar",
                "barWidth": "50%",
                "itemStyle": {
                    "color": {
                        "type": "linear", "x": 0, "y": 0, "x2": 0, "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": "#FF375F"},
                            {"offset": 1, "color": "#FF9F0A"}
                        ]
                    },
                    "borderRadius": [8, 8, 0, 0]
                },
                "data": silpa_list
            }
        ]
    }

    col_chart, col_text = st.columns([3, 2])

    with col_chart:
        st_echarts(options=options_silpa, height="400px")

    with col_text:
        total_silpa_5th = sum(silpa_list)
        st.markdown(f"""
        <div class="glass-card" style="height: 100%; display: flex; flex-direction: column; justify-content: center;">
            <div style="color:rgba(255,255,255,0.6); font-size:0.85rem; margin-bottom:5px;">Total Uang Menganggur ({min_tahun_silpa}-{max_tahun_silpa})</div>
            <div style="font-size:3rem; font-weight:700; color:#FF375F; line-height:1;">Rp {total_silpa_5th:.2f} T</div>
            <div style="margin-top:20px; color:rgba(255,255,255,0.8); line-height:1.6; font-size: 0.95rem;">
                SiLPA bukanlah tabungan prestasi, melainkan indikator kegagalan birokrasi dalam menyalurkan stimulus ekonomi kepada rakyat. 
                Bayangkan berapa banyak sekolah yang bisa dibangun, jalan yang bisa diaspal, atau beasiswa yang bisa diberikan dengan dana sebesar <b>Rp {total_silpa_5th:.2f} Triliun</b> yang terpaksa mengendap di bank pemerintah setiap akhir tahun.
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)
tampilkan_catatan_sumber()
