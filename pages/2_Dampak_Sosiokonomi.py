"""Halaman 2: Dampak Sosiokonomi"""
import streamlit as st
import polars as pl
import pandas as pd
import numpy as np
import plotly.express as px
from streamlit_echarts import st_echarts
from utils.loader import load_otsus_total, load_otsus_kabupaten, load_kemiskinan_kabupaten, load_kemiskinan_provinsi, load_ipm_kabupaten, tampilkan_catatan_sumber
from utils.ui_components import PREMIUM_CSS, page_header

st.set_page_config(page_title="Dampak Sosiokonomi | OtsusImpact", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Dampak Sosiokonomi: Kemiskinan & IPM", "Evaluasi efektivitas Dana Otonomi Khusus terhadap kesejahteraan masyarakat Aceh"), unsafe_allow_html=True)

df_otsus_total = load_otsus_total()
df_otsus_kab = load_otsus_kabupaten()
df_kemiskinan = load_kemiskinan_kabupaten()
df_ipm = load_ipm_kabupaten()

if df_otsus_total.is_empty():
    st.warning("Data Otsus belum tersedia.")
    st.stop()

# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📉 Kemiskinan vs Nasional", "📈 Efektivitas IPM", "🗺️ Peta Kemiskinan", "⚖️ Ketimpangan (Gini)", "💼 Pengangguran (TPT)"])

# =============================================================================
# TAB 1: Kemiskinan
# =============================================================================
with tab1:
    st.markdown("""
    <div class="glass-card">
        <h3 style='color: #ff6b9d; margin-bottom: 0.2rem; text-align: center;'>Tingkat Kemiskinan Aceh (Provinsi)</h3>
        <h1 style='font-size: 3rem; margin: 0.5rem 0; text-align: center; color: #fff;'>23,55% (2008) &nbsp; ➔ &nbsp; 12,64% (2024)</h1>
        <p style='text-align: center; color: rgba(255,255,255,0.8);'>Walaupun menerima lebih dari <strong>Rp 104 Triliun</strong> Dana Otsus, Aceh masih menjadi provinsi termiskin di Pulau Sumatera.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### Tren Otsus vs Penurunan Kemiskinan (Aceh vs Nasional)")
    
    from utils.constants import KEMISKINAN_NASIONAL_TAHUNAN, KEMISKINAN_SUMUT_TAHUNAN
    df_k_prov_raw = load_kemiskinan_provinsi()
    if not df_k_prov_raw.is_empty():
        df_k_prov = df_k_prov_raw.to_pandas()
        df_k_prov = df_k_prov.rename(columns={"persentase_kemiskinan": "pct_aceh"})
        # Map nasional dan sumut dari dictionary
        df_k_prov["pct_nas"] = df_k_prov["tahun"].map(KEMISKINAN_NASIONAL_TAHUNAN)
        df_k_prov["pct_sumut"] = df_k_prov["tahun"].map(KEMISKINAN_SUMUT_TAHUNAN)
    else:
        df_k_prov = pd.DataFrame({"tahun": [], "pct_aceh": [], "pct_nas": [], "pct_sumut": []})
    df_merged_k = pd.merge(df_otsus_total.to_pandas(), df_k_prov, on="tahun", how="left")

    tahun_list = df_merged_k["tahun"].astype(str).tolist()
    otsus_list = df_merged_k["total_otsus_triliun"].tolist()
    aceh_k_list = [None if pd.isna(x) else x for x in df_merged_k["pct_aceh"].round(2).tolist()]
    nasional_k_list = [None if pd.isna(x) else x for x in df_merged_k["pct_nas"].round(2).tolist()]
    sumut_k_list = [None if pd.isna(x) else x for x in df_merged_k["pct_sumut"].round(2).tolist()]
    gap_k_list = [round(a - n, 2) if a is not None and n is not None else None for a, n in zip(aceh_k_list, nasional_k_list)]

    options = {
        "backgroundColor": "transparent",
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "cross"}, "backgroundColor": "#111111", "textStyle": {"color": "#fff"}},
        "legend": {"data": ["Dana Otsus (Triliun Rp)", "Kemiskinan Aceh (%)", "Kemiskinan Nasional (%)", "Kemiskinan Sumut (%)", "Gap (Aceh - Nasional)"], "bottom": 0, "textStyle": {"color": "rgba(255,255,255,0.7)"}},
        "grid": {"left": "3%", "right": "4%", "bottom": "15%", "top": "5%", "containLabel": True},
        "xAxis": [{"type": "category", "data": tahun_list, "axisLabel": {"color": "rgba(255,255,255,0.7)", "margin": 10}}],
        "yAxis": [
            {"type": "value", "name": "Otsus (Triliun)", "nameTextStyle": {"color": "#0A84FF"}, "axisLabel": {"color": "#0A84FF"}},
            {"type": "value", "name": "Kemiskinan (%)", "nameTextStyle": {"color": "#FF375F"}, "splitLine": {"show": False}, "axisLabel": {"formatter": "{value} %", "color": "#FF375F"}}
        ],
        "series": [
            {"name": "Dana Otsus (Triliun Rp)", "type": "bar", "itemStyle": {"color": "#0A84FF"}, "data": otsus_list},
            {"name": "Kemiskinan Aceh (%)", "type": "line", "yAxisIndex": 1, "smooth": True, "itemStyle": {"color": "#FF375F"}, "lineStyle": {"width": 3, "shadowColor": "rgba(255, 55, 95, 0.5)", "shadowBlur": 10}, "data": aceh_k_list},
            {"name": "Kemiskinan Nasional (%)", "type": "line", "yAxisIndex": 1, "smooth": True, "itemStyle": {"color": "#30D158"}, "lineStyle": {"width": 2, "type": "dashed"}, "data": nasional_k_list},
            {"name": "Kemiskinan Sumut (%)", "type": "line", "yAxisIndex": 1, "smooth": True, "itemStyle": {"color": "#FF9F0A"}, "lineStyle": {"width": 2, "type": "dashed"}, "data": sumut_k_list},
            {"name": "Gap (Aceh - Nasional)", "type": "bar", "yAxisIndex": 1, "itemStyle": {"color": "rgba(255, 55, 95, 0.2)"}, "data": gap_k_list}
        ]
    }
    st_echarts(options=options, height="500px")
    
    def get_latest_valid(lst):
        valid_vals = [x for x in lst if x is not None and not (isinstance(x, float) and __import__('math').isnan(x))]
        return valid_vals[-1] if valid_vals else 0.0

    kemiskinan_aceh_terbaru = get_latest_valid(aceh_k_list)
    kemiskinan_nas_terbaru = get_latest_valid(nasional_k_list)
    kemiskinan_sumut_terbaru = get_latest_valid(sumut_k_list)
    
    # get latest year where aceh has data
    df_pd_k = df_merged_k.to_pandas()
    tahun_terbaru_k = df_pd_k.dropna(subset=['pct_aceh'])['tahun'].max()

    st.markdown(f"""
    <div class="glass-card">
        <h4 style="margin-top:0;">🔍 Insight Kritis: Anomali Aceh vs Sumatera Utara</h4>
        <p style="color:rgba(255,255,255,0.8); line-height:1.8;">
        Jika kita melihat garis oranye (Provinsi Sumatera Utara), terlihat jelas bahwa <b>meskipun Sumut tidak menerima sepeser pun Dana Otsus</b>, angka kemiskinan mereka ({kemiskinan_sumut_terbaru:.2f}%) jauh lebih baik dan bahkan berada di bawah rata-rata nasional ({kemiskinan_nas_terbaru:.2f}%). 
        Di sisi lain, Aceh (garis merah) yang disuntik dana triliunan rupiah tiap tahunnya masih terjebak di angka {kemiskinan_aceh_terbaru:.2f}% (Tahun {tahun_terbaru_k}). Hal ini membuktikan bahwa <b>dana besar (Otsus) tidak secara otomatis diterjemahkan menjadi pengentasan kemiskinan</b> jika tidak diiringi dengan tata kelola birokrasi dan eksekusi program yang efektif.
        </p>
    </div>
    """, unsafe_allow_html=True)

# =============================================================================
# TAB 2: IPM
# =============================================================================
with tab2:
    if not df_ipm.is_empty():
        df_otsus_total_kab = df_otsus_kab.group_by("kabupaten").agg(pl.col("dana_otsus_miliar").sum().alias("total_otsus_miliar"))
        min_tahun_ipm = df_ipm["tahun"].min()
        max_tahun_ipm = df_ipm["tahun"].max()
        
        ipm_awal = df_ipm.filter(pl.col("tahun") == min_tahun_ipm).select(["kabupaten", "ipm"]).rename({"ipm": "ipm_awal"})
        ipm_akhir = df_ipm.filter(pl.col("tahun") == max_tahun_ipm).select(["kabupaten", "ipm"]).rename({"ipm": "ipm_akhir"})
        
        df_delta = ipm_awal.join(ipm_akhir, on="kabupaten", how="inner").with_columns((pl.col("ipm_akhir") - pl.col("ipm_awal")).alias("delta_ipm"))
        df_merged_ipm = df_otsus_total_kab.join(df_delta, on="kabupaten", how="inner").with_columns(
            (pl.col("delta_ipm") / pl.col("total_otsus_miliar") * 1000).alias("efisiensi")
        ).sort("efisiensi", descending=False)

        col_ipm1, col_ipm2 = st.columns([3, 2])
        
        with col_ipm1:
            st.markdown(f"#### Peringkat Efektivitas Otsus terhadap IPM ({min_tahun_ipm}-{max_tahun_ipm})")
            fig = px.bar(
                df_merged_ipm.to_pandas(), x="efisiensi", y="kabupaten", orientation="h",
                color="efisiensi", color_continuous_scale=["#FF375F", "#FF9F0A", "#30D158"],
                labels={"efisiensi": "Skor Efektivitas (Kenaikan per Miliar Rp)", "kabupaten": ""}
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="rgba(255,255,255,0.8)"), height=600,
                margin=dict(l=0, r=20, t=10, b=10), xaxis=dict(showgrid=False), yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
            )
            st.plotly_chart(fig, use_container_width=True)

        with col_ipm2:
            st.markdown("#### Insight Otomatis")
            most_efficient = df_merged_ipm.sort("efisiensi", descending=True).row(0, named=True)
            least_efficient = df_merged_ipm.sort("efisiensi", descending=False).row(0, named=True)
            
            # Hitung Biaya Miliar per 1 poin IPM
            cost_per_ipm_best = most_efficient['total_otsus_miliar'] / most_efficient['delta_ipm'] if most_efficient['delta_ipm'] > 0 else 0
            cost_per_ipm_worst = least_efficient['total_otsus_miliar'] / least_efficient['delta_ipm'] if least_efficient['delta_ipm'] > 0 else 0
            
            st.markdown(f"""
            <div class="glass-card">
                <h4 style="color: #30D158; margin-top:0;">🌟 Paling Efisien</h4>
                <p style="color:rgba(255,255,255,0.8);"><strong>{most_efficient['kabupaten']}</strong> menghasilkan kenaikan IPM terbesar 
                (+{most_efficient['delta_ipm']:.2f} poin).<br>
                <span style="font-size:0.9em; color:#30D158;">Biaya per 1 poin IPM: <b>Rp {cost_per_ipm_best:,.0f} Miliar</b></span></p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="glass-card" style="margin-top: 15px; border-left: 4px solid #FF375F;">
                <h4 style="color: #FF375F; margin-top:0;">🚨 Pemborosan Ekstrem</h4>
                <p style="color:rgba(255,255,255,0.8);"><strong>{least_efficient['kabupaten']}</strong> memiliki efisiensi konversi terburuk. 
                Hanya naik +{least_efficient['delta_ipm']:.2f} poin IPM meskipun diguyur dana fantastis.<br>
                <span style="font-size:0.95em; color:#FF375F;">Biaya per 1 poin IPM: <b>Rp {cost_per_ipm_worst:,.0f} Miliar</b></span></p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div style="background: rgba(255, 55, 95, 0.1); padding: 15px; margin-top: 15px; border-radius: 4px;">
                <strong>💡 Logika Kritis:</strong> Angka "Biaya per 1 Poin IPM" menunjukkan harga riil sebuah capaian. Jika satu kabupaten harus "membakar" ratusan miliar lebih mahal dari kabupaten lain hanya untuk mencetak 1 poin IPM yang sama, itu adalah definisi definitif dari inefisiensi anggaran dan proyek bocor.
            </div>
            """, unsafe_allow_html=True)


# =============================================================================
# TAB 3: PETA KEMISKINAN
# =============================================================================
with tab3:
    import json
    st.markdown("#### Peta Zona Merah Kemiskinan Kabupaten (Tahun Terakhir)")
    st.markdown("Identifikasi kabupaten dengan tingkat kemiskinan tertinggi di Aceh. Bandingkan secara visual dengan peta distribusi dana Otsus di Halaman 1.")
    
    if not df_kemiskinan.is_empty():
        # Ambil data tahun terakhir
        max_year = df_kemiskinan.select(pl.col("tahun").max()).item()
        df_k_latest = df_kemiskinan.filter(pl.col("tahun") == max_year).to_pandas()
        
        try:
            with open("data/raw/aceh_kabupaten.geojson", "r", encoding="utf-8") as f:
                aceh_geojson = json.load(f)
                
            map_fig_k = px.choropleth(
                df_k_latest, geojson=aceh_geojson, locations="kabupaten",
                featureidkey="properties.NAME_2", color="persentase_kemiskinan",
                hover_name="kabupaten", hover_data={"persentase_kemiskinan": ":.2f", "kabupaten": False},
                color_continuous_scale=["#30D158", "#FF9F0A", "#FF375F"], # Hijau ke Merah
                labels={"persentase_kemiskinan": "Kemiskinan (%)"}
            )
            map_fig_k.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
            map_fig_k.update_traces(
                marker_line_width=1, marker_line_color="rgba(255,255,255,0.2)",
                hovertemplate="<b>%{hovertext}</b><br>Kemiskinan: %{customdata[0]}%<extra></extra>"
            )
            map_fig_k.update_layout(
                margin={"r":0,"t":0,"l":0,"b":0}, paper_bgcolor="#111111", plot_bgcolor="#111111",
                showlegend=False, coloraxis_showscale=False, height=500,
                hoverlabel=dict(bgcolor="#000000", font_size=14, font_family="Inter", font_color="white")
            )
            
            st.markdown('<div class="glass-card" style="padding: 10px; border-radius: 16px;">', unsafe_allow_html=True)
            st.plotly_chart(map_fig_k, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Analisis Otomatis
            df_sorted = df_k_latest.sort_values(by="persentase_kemiskinan", ascending=False)
            highest = df_sorted.iloc[0]
            second = df_sorted.iloc[1]
            lowest = df_sorted.iloc[-1]
            
            st.markdown(f"""
            <div class="glass-card" style="margin-top: 1.5rem;">
                <h4 style="margin-top:0;">🔍 Ringkasan Zona Merah ({max_year})</h4>
                <p style="color:rgba(255,255,255,0.8); line-height:1.8;">
                Pemetaan wilayah di atas secara visual menegaskan disparitas yang tajam. Kabupaten <b>{highest['kabupaten']}</b> menjadi wilayah paling tertinggal dengan tingkat kemiskinan menyentuh <b style="color:#FF375F;">{highest['persentase_kemiskinan']:.2f}%</b>, disusul oleh <b>{second['kabupaten']}</b> (<b style="color:#FF375F;">{second['persentase_kemiskinan']:.2f}%</b>). 
                </p>
                <p style="color:rgba(255,255,255,0.8); line-height:1.8;">
                Di sisi spektrum lainnya, <b>{lowest['kabupaten']}</b> memiliki persentase kemiskinan terendah di angka <b style="color:#30D158;">{lowest['persentase_kemiskinan']:.2f}%</b>. Lebarnya jurang perbedaan antar wilayah ini (hampir 3x lipat) membuktikan bahwa aliran Dana Otsus cenderung gagal menyeimbangkan pembangunan secara merata, memperkuat premis ketimpangan struktural yang kita lihat di grafik Gini Ratio.
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # --- TAMBAHAN KANALITIK KEDUA: KUADRAN INEFISIENSI ---
            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
            st.markdown("#### 🎯 Kuadran Inefisiensi Ekstrem (Alokasi vs Kemiskinan)")
            st.markdown("Setiap titik mewakili satu kabupaten/kota. Analisis ini melacak apakah besarnya kucuran Dana Otsus Kumulatif berbanding lurus dengan turunnya kemiskinan.")
            
            df_otsus_cum = df_otsus_kab.group_by("kabupaten").agg(
                pl.col("dana_otsus_miliar").sum().alias("total_otsus_miliar")
            ).to_pandas()
            
            df_scatter = pd.merge(df_k_latest, df_otsus_cum, on="kabupaten", how="inner")
            avg_kemiskinan = df_scatter["persentase_kemiskinan"].mean()
            avg_otsus = df_scatter["total_otsus_miliar"].mean()
            
            fig_scatter = px.scatter(
                df_scatter, x="total_otsus_miliar", y="persentase_kemiskinan",
                text="kabupaten", size="total_otsus_miliar", color="persentase_kemiskinan",
                color_continuous_scale=["#30D158", "#FF9F0A", "#FF375F"],
                labels={"total_otsus_miliar": "Total Otsus Kumulatif (Miliar Rp)", "persentase_kemiskinan": f"Kemiskinan {max_year} (%)"}
            )
            fig_scatter.update_traces(textposition='top center', textfont=dict(color="rgba(255,255,255,0.8)", size=11))
            
            fig_scatter.add_vline(x=avg_otsus, line_dash="dash", line_color="rgba(255,255,255,0.3)")
            fig_scatter.add_hline(y=avg_kemiskinan, line_dash="dash", line_color="rgba(255,255,255,0.3)")
            
            fig_scatter.add_annotation(
                x=df_scatter["total_otsus_miliar"].max() * 0.85, 
                y=df_scatter["persentase_kemiskinan"].max() * 0.95, 
                text="⚠️ ZONA INEFISIENSI<br>(Otsus Besar, Tetap Miskin)", 
                showarrow=False, font=dict(color="#FF375F", size=13),
                bgcolor="rgba(255, 55, 95, 0.1)", bordercolor="#FF375F", borderpad=6
            )
            
            fig_scatter.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
                height=500, margin=dict(l=0, r=20, t=20, b=10),
                xaxis=dict(showgrid=False, zeroline=False),
                yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False),
                coloraxis_showscale=False
            )
            
            st.plotly_chart(fig_scatter, use_container_width=True)
            
            st.markdown("""
            <div style="background: rgba(255, 55, 95, 0.1); border-left: 4px solid #FF375F; padding: 15px; margin-top: 15px; border-radius: 4px;">
                <strong>💡 Insight Evaluasi Ekstrem:</strong> Kabupaten/Kota yang terperangkap di <b>Kuadran Kanan Atas</b> adalah "Tersangka Utama" inefisiensi anggaran. Mereka adalah daerah yang menikmati suntikan Dana Otsus secara masif (di atas rata-rata), namun secara paradoks, rakyatnya masih mencatatkan rekor kemiskinan terburuk. Ini menjadi bukti matematis kegagalan tata kelola di level daerah.
            </div>
            """, unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"Gagal memuat peta: {e}")
    else:
        st.info("Data kemiskinan kabupaten belum tersedia.")

# =============================================================================
# TAB 4: KETIMPANGAN (GINI RATIO)
# =============================================================================
with tab4:
    from utils.constants import GINI_RATIO_ACEH_TAHUNAN
    
    st.markdown("#### Tren Ketimpangan Sosial (Gini Ratio)")
    st.markdown("""
    *Gini Ratio* mengukur tingkat ketimpangan pengeluaran. Nilai 0 berarti pemerataan sempurna, sedangkan 1 berarti ketimpangan sempurna. 
    Jika kemiskinan turun namun Gini Ratio naik, artinya kekayaan hanya terkonsentrasi di segelintir kelompok elit.
    """)
    
    tahun_gini = sorted(GINI_RATIO_ACEH_TAHUNAN.keys())
    gini_values = [GINI_RATIO_ACEH_TAHUNAN[t] for t in tahun_gini]
    avg_gini = sum(gini_values) / len(gini_values)
    
    # Sinkronisasi Data Otsus untuk Grafik Dual Axis
    otsus_pd = df_otsus_total.to_pandas()
    otsus_values = []
    for t in tahun_gini:
        val = otsus_pd.loc[otsus_pd['tahun'] == t, 'total_otsus_triliun']
        otsus_values.append(float(val.values[0]) if not val.empty else 0)
    
    options_gini = {
        "backgroundColor": "transparent",
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "cross"}, "backgroundColor": "#111111", "textStyle": {"color": "#fff"}},
        "grid": {"left": "3%", "right": "4%", "bottom": "3%", "top": "10%", "containLabel": True},
        "legend": {"data": ["Gini Ratio", "Dana Otsus (Triliun)"], "textStyle": {"color": "rgba(255,255,255,0.8)"}},
        "xAxis": [{"type": "category", "data": [str(t) for t in tahun_gini], "axisLabel": {"color": "rgba(255,255,255,0.7)", "margin": 20}}],
        "yAxis": [
            {
                "type": "value", "min": 0.25, "max": 0.40, 
                "name": "Gini Ratio", "nameTextStyle": {"color": "#BF5AF2"}, 
                "splitLine": {"lineStyle": {"color": "rgba(255,255,255,0.05)"}}, 
                "axisLabel": {"color": "#BF5AF2"}
            },
            {
                "type": "value", 
                "name": "Otsus (Triliun)", "nameTextStyle": {"color": "rgba(10, 132, 255, 0.5)"}, 
                "splitLine": {"show": False}, 
                "axisLabel": {"color": "rgba(10, 132, 255, 0.5)"}
            }
        ],
        "series": [
            {
                "name": "Dana Otsus (Triliun)", "type": "bar", "yAxisIndex": 1,
                "itemStyle": {"color": "rgba(10, 132, 255, 0.2)", "borderRadius": [4, 4, 0, 0]},
                "data": otsus_values
            },
            {
                "name": "Gini Ratio", "type": "line", "yAxisIndex": 0, "smooth": True,
                "itemStyle": {"color": "#BF5AF2"},
                "lineStyle": {"width": 4, "shadowColor": "rgba(191, 90, 242, 0.5)", "shadowBlur": 10},
                "areaStyle": {
                    "color": {
                        "type": "linear", "x": 0, "y": 0, "x2": 0, "y2": 1,
                        "colorStops": [{"offset": 0, "color": "rgba(191, 90, 242, 0.5)"}, {"offset": 1, "color": "rgba(191, 90, 242, 0.05)"}]
                    }
                },
                "markLine": {
                    "data": [
                        {"yAxis": avg_gini, "name": "Rata-rata Historis", "label": {"formatter": "Avg: {c}", "position": "middle", "color": "#FF375F"}}
                    ],
                    "lineStyle": {"color": "#FF375F", "type": "dashed", "width": 2},
                    "symbol": ["none", "none"]
                },
                "data": gini_values
            }
        ]
    }
    st_echarts(options=options_gini, height="450px")
    
    st.markdown("""
    <div class="glass-card" style="border-left: 4px solid #BF5AF2;">
        <h4 style="margin-top:0; color:#BF5AF2;">🔍 Paradoks Ketimpangan Otsus</h4>
        <p style="color:rgba(255,255,255,0.8); line-height:1.8;">
        Perhatikan overlay grafik di atas. Batang biru di latar belakang adalah volume Triliunan Rupiah Dana Otsus, sedangkan garis ungu adalah tingkat ketimpangan (Gini). 
        </p>
        <p style="color:rgba(255,255,255,0.8); line-height:1.8;">
        Terjadi sebuah anomali brutal: Pada saat kucuran dana Otsus memuncak, Gini Ratio bukannya turun tajam, melainkan tertahan tinggi di atas 0,320 selama belasan tahun. Ini menimbulkan kesimpulan audit yang mematikan: <b>Uang Otsus tidak pernah sampai ke akar rumput ekonomi.</b> Dana tersebut hanya berputar di elit, kontraktor, dan vendor pemerintahan, yang secara langsung memperparah kesenjangan antara masyarakat kaya proyek dengan rakyat miskin yang hanya menjadi penonton.
        </p>
    </div>
    """, unsafe_allow_html=True)

# =============================================================================
# TAB 5: PENGANGGURAN (TPT)
# =============================================================================
with tab5:
    from utils.constants import TPT_ACEH_TAHUNAN
    
    st.markdown("#### Tren Tingkat Pengangguran Terbuka (TPT) vs Dana Otsus")
    st.markdown("Menganalisis apakah triliunan proyek infrastruktur dan program daerah mampu membuka lapangan pekerjaan berkelanjutan bagi masyarakat.")
    
    df_otsus = load_otsus_total().to_pandas()
    tahun_tpt = sorted(TPT_ACEH_TAHUNAN.keys())
    
    df_tpt = pd.DataFrame({
        "tahun": tahun_tpt,
        "tpt": [TPT_ACEH_TAHUNAN[t] for t in tahun_tpt]
    })
    
    df_merged_tpt = pd.merge(df_otsus, df_tpt, on="tahun", how="left")
    
    t_list = df_merged_tpt["tahun"].astype(str).tolist()
    o_list = df_merged_tpt["total_otsus_triliun"].tolist()
    p_list = [None if pd.isna(x) else x for x in df_merged_tpt["tpt"].round(2).tolist()]
    
    options_tpt = {
        "backgroundColor": "transparent",
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "cross"}, "backgroundColor": "#111111", "textStyle": {"color": "#fff"}},
        "legend": {"data": ["Dana Otsus (Triliun Rp)", "Pengangguran Terbuka (%)"], "bottom": 0, "textStyle": {"color": "rgba(255,255,255,0.7)"}},
        "grid": {"left": "3%", "right": "4%", "bottom": "15%", "top": "5%", "containLabel": True},
        "xAxis": [{"type": "category", "data": t_list, "axisLabel": {"color": "rgba(255,255,255,0.7)", "margin": 10}}],
        "yAxis": [
            {"type": "value", "name": "Otsus (Triliun)", "nameTextStyle": {"color": "#0A84FF"}, "axisLabel": {"color": "#0A84FF"}},
            {"type": "value", "name": "Pengangguran (%)", "nameTextStyle": {"color": "#FFD60A"}, "splitLine": {"show": False}, "axisLabel": {"formatter": "{value} %", "color": "#FFD60A"}}
        ],
        "series": [
            {"name": "Dana Otsus (Triliun Rp)", "type": "bar", "itemStyle": {"color": "#0A84FF"}, "data": o_list},
            {"name": "Pengangguran Terbuka (%)", "type": "line", "yAxisIndex": 1, "smooth": True, "itemStyle": {"color": "#FFD60A"}, "lineStyle": {"width": 3, "shadowColor": "rgba(255, 214, 10, 0.5)", "shadowBlur": 10}, "data": p_list}
        ]
    }
    st_echarts(options=options_tpt, height="450px")
    
    # Hitung Korelasi Pearson
    corr_value = df_merged_tpt["total_otsus_triliun"].corr(df_merged_tpt["tpt"])
    
    # Hitung Cost of Job Creation
    tpt_clean = df_merged_tpt.dropna(subset=["tpt"])
    if not tpt_clean.empty:
        tpt_start = tpt_clean["tpt"].iloc[0]
        tpt_end = tpt_clean["tpt"].iloc[-1]
        total_otsus_tpt = tpt_clean["total_otsus_triliun"].sum()
        delta_tpt = tpt_start - tpt_end
        
        if delta_tpt > 0:
            cost_per_tpt = total_otsus_tpt / delta_tpt
            cost_html = f"<strong style='color:#FF375F; font-size:1.5em;'>Rp {cost_per_tpt:.2f} Triliun</strong> per 1% penurunan pengangguran."
        else:
            cost_html = f"<strong style='color:#FF375F; font-size:1.5em;'>GAGAL (Pengangguran Justru Naik/Stagnan)</strong> meski diguyur <b>Rp {total_otsus_tpt:.2f} Triliun</b>."
            
    st.markdown(f"""
    <div style="display:flex; justify-content:space-between; flex-wrap:wrap; margin-top: 1rem;">
        <div class="glass-card" style="flex:1; margin:5px; border-left: 4px solid #FFD60A;">
            <h4 style="margin-top:0;">📊 Uji Korelasi Statistik (Pearson)</h4>
            <p style="color:rgba(255,255,255,0.8); margin-bottom: 0;">
            Koefisien Korelasi Otsus vs Pengangguran: <strong style="color: #FFD60A; font-size: 1.2em;">{corr_value:.2f}</strong><br>
            <i>(Angka positif atau mendekati nol mengonfirmasi bahwa triliunan proyek Otsus <b>gagal</b> membuka lapangan kerja permanen, hanya menyerap tenaga kerja kontrak sementara untuk proyek fisik/konstruksi).</i>
            </p>
        </div>
        <div class="glass-card" style="flex:1; margin:5px; border-left: 4px solid #FF375F;">
            <h4 style="margin-top:0;">💸 Harga Penurunan Pengangguran (Cost of Job Creation)</h4>
            <p style="color:rgba(255,255,255,0.8); margin-bottom: 0;">
            Secara absolut, untuk menekan Tingkat Pengangguran Terbuka (TPT), pemerintah Aceh harus membakar uang sebesar:<br><br>
            {cost_html}
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
tampilkan_catatan_sumber()
