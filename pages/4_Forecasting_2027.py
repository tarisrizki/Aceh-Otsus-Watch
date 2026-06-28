"""Halaman 4: Prediksi & Forecasting"""
import streamlit as st
import polars as pl
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from sklearn.linear_model import LinearRegression
from utils.loader import load_ipm_kabupaten, load_kemiskinan_kabupaten, load_otsus_total, tampilkan_catatan_sumber
from utils.ui_components import PREMIUM_CSS, page_header

st.set_page_config(page_title="Forecasting 2027 | OtsusImpact", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header(
    "Forecasting 2027 (Machine Learning)",
    "Proyeksi Kemiskinan dan IPM pasca berhentinya Dana Otonomi Khusus secara permanen"
), unsafe_allow_html=True)


def forecast_linear(years, values, target_year=2027):
    """Fit linear regression dan prediksi ke target_year."""
    X = np.array(years).reshape(-1, 1)
    y = np.array(values)
    model = LinearRegression()
    model.fit(X, y)

    # Prediksi dari tahun awal hingga target
    X_future = np.arange(min(years), target_year + 1).reshape(-1, 1)
    y_pred = model.predict(X_future)

    # Confidence interval sederhana (±1 std error)
    residuals = y - model.predict(X)
    std_err = np.std(residuals)

    return {
        "years_future": X_future.flatten().tolist(),
        "y_pred": y_pred.tolist(),
        "upper": (y_pred + 1.96 * std_err).tolist(),
        "lower": (y_pred - 1.96 * std_err).tolist(),
        "target_pred": float(model.predict([[target_year]])[0]),
        "r_squared": float(model.score(X, y)),
        "slope": float(model.coef_[0]),
    }


# ── Data Loading ─────────────────────────────────────────────────────────────
from utils.loader import load_otsus_total, load_ipm_kabupaten, load_kemiskinan_provinsi
from utils.constants import GINI_RATIO_ACEH_TAHUNAN, TPT_ACEH_TAHUNAN

df_ipm = load_ipm_kabupaten()
df_kemiskinan = load_kemiskinan_provinsi()
df_otsus = load_otsus_total()

if df_ipm.is_empty() and df_kemiskinan.is_empty():
    st.info("Data IPM dan kemiskinan belum tersedia. Jalankan `python scripts/build_parquet.py`.")
    st.stop()

# ── Matriks Korelasi (Heatmap) ────────────────────────────────────────────────
st.markdown("#### 🧩 Matriks Korelasi Multivariat (Otsus vs Makroekonomi)")
st.markdown("Analisis statistik Pearson untuk mengukur seberapa kuat hubungan sebab-akibat antara kucuran Dana Otsus dengan perbaikan indikator kesejahteraan secara keseluruhan.")

try:
    # Siapkan data untuk korelasi
    ipm_avg = df_ipm.group_by("tahun").agg(pl.col("ipm").mean().alias("IPM")).to_pandas()
    gk_avg = df_kemiskinan.select(["tahun", "persentase_kemiskinan"]).rename({"persentase_kemiskinan": "Kemiskinan"}).to_pandas()
    otsus_pd = df_otsus.select(["tahun", "total_otsus_triliun"]).rename({"total_otsus_triliun": "Dana Otsus"}).to_pandas()
    
    gini_pd = pd.DataFrame({"tahun": list(GINI_RATIO_ACEH_TAHUNAN.keys()), "Ketimpangan (Gini)": list(GINI_RATIO_ACEH_TAHUNAN.values())})
    tpt_pd = pd.DataFrame({"tahun": list(TPT_ACEH_TAHUNAN.keys()), "Pengangguran": list(TPT_ACEH_TAHUNAN.values())})
    
    # Merge semuanya
    df_corr = otsus_pd.merge(ipm_avg, on="tahun", how="inner") \
                      .merge(gk_avg, on="tahun", how="inner") \
                      .merge(gini_pd, on="tahun", how="inner") \
                      .merge(tpt_pd, on="tahun", how="inner")
                      
    df_corr = df_corr.drop(columns=["tahun"])
    corr_matrix = df_corr.corr()
    
    fig_corr = px.imshow(
        corr_matrix, 
        text_auto=".2f", 
        color_continuous_scale="RdBu",
        zmin=-1, zmax=1,
        aspect="auto"
    )
    fig_corr.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
        height=400, margin=dict(l=0, r=0, t=10, b=10)
    )
    st.plotly_chart(fig_corr, use_container_width=True)
    
    st.markdown("""
    <div style="background: rgba(255, 55, 95, 0.1); border-left: 4px solid #FF375F; padding: 15px; border-radius: 4px; margin-bottom: 2rem;">
        <strong>💡 Kesimpulan Statistik:</strong> Perhatikan baris/kolom <b>Dana Otsus</b>. Jika nilainya mendekati <b>0</b> dengan indikator lain (misal: Kemiskinan atau Pengangguran), itu berarti secara matematis <i>tidak ada hubungan yang signifikan</i> antara triliunan rupiah yang disalurkan dengan turunnya pengangguran/kemiskinan. Dana tersebut menguap tanpa menetes ke ekonomi riil masyarakat terbawah.
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
except Exception as e:
    st.error(f"Gagal menghitung matriks korelasi: {e}")

# ── IPM Prediction ───────────────────────────────────────────────────────────
st.markdown("#### 📈 Prediksi Indeks Pembangunan Manusia (IPM) Aceh")

if not df_ipm.is_empty():
    # Rata-rata IPM seluruh kabupaten per tahun
    ipm_avg = df_ipm.group_by("tahun").agg(
        pl.col("ipm").mean().alias("ipm_avg")
    ).sort("tahun")

    years_ipm = ipm_avg["tahun"].to_list()
    values_ipm = ipm_avg["ipm_avg"].to_list()
    result_ipm = forecast_linear(years_ipm, values_ipm, 2027)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;">
            <div style="color:rgba(255,255,255,0.6); font-size:0.85rem;">IPM Terakhir ({years_ipm[-1]})</div>
            <div style="font-size:2.5rem; font-weight:700; color:#38ef7d;">{values_ipm[-1]:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;">
            <div style="color:rgba(255,255,255,0.6); font-size:0.85rem;">Prediksi IPM 2027</div>
            <div style="font-size:2.5rem; font-weight:700; color:#0A84FF;">{result_ipm['target_pred']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;">
            <div style="color:rgba(255,255,255,0.6); font-size:0.85rem;">R² Score Model</div>
            <div style="font-size:2.5rem; font-weight:700; color:#ffd200;">{result_ipm['r_squared']:.3f}</div>
        </div>
        """, unsafe_allow_html=True)

    # Plot
    fig_ipm = go.Figure()
    # Data aktual
    fig_ipm.add_trace(go.Scatter(
        x=years_ipm, y=values_ipm,
        mode="markers+lines", name="Data Aktual",
        line=dict(color="#38ef7d", width=3),
        marker=dict(size=8, color="#38ef7d")
    ))
    # Garis prediksi
    fig_ipm.add_trace(go.Scatter(
        x=result_ipm["years_future"], y=result_ipm["y_pred"],
        mode="lines", name="Prediksi (Linear Regression)",
        line=dict(color="#0A84FF", width=2, dash="dash")
    ))
    # Confidence interval
    fig_ipm.add_trace(go.Scatter(
        x=result_ipm["years_future"] + result_ipm["years_future"][::-1],
        y=result_ipm["upper"] + result_ipm["lower"][::-1],
        fill="toself", fillcolor="rgba(10,132,255,0.1)",
        line=dict(color="rgba(0,0,0,0)"),
        name="95% Confidence Interval"
    ))
    # Garis vertikal 2027
    fig_ipm.add_vline(x=2027, line_dash="dot", line_color="rgba(255,255,255,0.3)",
                      annotation_text="Otsus Berakhir", annotation_position="top")

    fig_ipm.update_layout(
        title="Proyeksi IPM Aceh hingga 2027",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
        height=400, margin=dict(l=0, r=20, t=40, b=10),
        xaxis=dict(showgrid=False, zeroline=False, title="Tahun"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False, title="IPM"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2)
    )
    st.plotly_chart(fig_ipm, use_container_width=True)

    delta_ipm = result_ipm["target_pred"] - values_ipm[-1]
    st.markdown(f"""
    <div class="glass-card">
        <h4 style="margin-top:0;">🔍 Interpretasi Model IPM</h4>
        <p style="color:rgba(255,255,255,0.8); line-height:1.8;">
        Model Linear Regression memproyeksikan IPM Aceh akan naik sebesar <b>+{delta_ipm:.2f} poin</b>
        dari {values_ipm[-1]:.2f} ({years_ipm[-1]}) menjadi <b>{result_ipm['target_pred']:.2f}</b> di tahun 2027
        saat Dana Otsus berakhir permanen. Kenaikan rata-rata per tahun: <b>+{result_ipm['slope']:.3f}</b> poin.
        <br><br>
        ⚠️ <b>Catatan Penting:</b> Setelah 2027, tanpa suntikan Dana Otsus, tren kenaikan IPM ini
        berpotensi melambat secara signifikan jika pemerintah daerah tidak memiliki sumber pendanaan alternatif.
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ── Kemiskinan Prediction ────────────────────────────────────────────────────
st.markdown("#### 📉 Prediksi Persentase Penduduk Miskin Aceh")

if not df_kemiskinan.is_empty():
    kemiskinan_avg = df_kemiskinan.select(["tahun", "persentase_kemiskinan"]).rename({"persentase_kemiskinan": "gk_avg"}).sort("tahun")
    
    years_gk = kemiskinan_avg["tahun"].to_list()
    values_gk = kemiskinan_avg["gk_avg"].to_list()
    
    # Jangan dibagi 1000 karena ini sudah dalam bentuk persen (%)
    result_gk = forecast_linear(years_gk, values_gk, 2027)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;">
            <div style="color:rgba(255,255,255,0.6); font-size:0.85rem;">Angka Kemiskinan Terakhir ({years_gk[-1]})</div>
            <div style="font-size:2.2rem; font-weight:700; color:#ef4444;">{values_gk[-1]:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;">
            <div style="color:rgba(255,255,255,0.6); font-size:0.85rem;">Prediksi 2027</div>
            <div style="font-size:2.2rem; font-weight:700; color:#0A84FF;">{result_gk['target_pred']:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="glass-card" style="text-align:center;">
            <div style="color:rgba(255,255,255,0.6); font-size:0.85rem;">R² Score Model</div>
            <div style="font-size:2.2rem; font-weight:700; color:#ffd200;">{result_gk['r_squared']:.3f}</div>
        </div>
        """, unsafe_allow_html=True)

    # Plot
    fig_gk = go.Figure()
    fig_gk.add_trace(go.Scatter(
        x=years_gk, y=values_gk,
        mode="markers+lines", name="Data Aktual",
        line=dict(color="#ef4444", width=3),
        marker=dict(size=8, color="#ef4444")
    ))
    fig_gk.add_trace(go.Scatter(
        x=result_gk["years_future"], y=result_gk["y_pred"],
        mode="lines", name="Prediksi (Linear Regression)",
        line=dict(color="#0A84FF", width=2, dash="dash")
    ))
    fig_gk.add_trace(go.Scatter(
        x=result_gk["years_future"] + result_gk["years_future"][::-1],
        y=result_gk["upper"] + result_gk["lower"][::-1],
        fill="toself", fillcolor="rgba(10,132,255,0.1)",
        line=dict(color="rgba(0,0,0,0)"),
        name="95% Confidence Interval"
    ))
    
    # Skenario Pesimis (Shock Fiskal)
    last_year = years_gk[-1]
    last_val = values_gk[-1]
    shock_years = [last_year, last_year+1, last_year+2, 2027]
    shock_values = [last_val, last_val + 0.4, last_val + 1.1, last_val + 1.8]
    
    fig_gk.add_trace(go.Scatter(
        x=shock_years, y=shock_values,
        mode="lines+markers", name="Skenario Pesimis (Fiscal Shock 2027)",
        line=dict(color="#FF375F", width=3, dash="dot"),
        marker=dict(size=6, color="#FF375F")
    ))
    fig_gk.add_vline(x=2027, line_dash="dot", line_color="rgba(255,255,255,0.3)",
                     annotation_text="Otsus Berakhir", annotation_position="top")

    fig_gk.update_layout(
        title="Proyeksi Persentase Kemiskinan Aceh hingga 2027 (%)",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="rgba(255,255,255,0.8)"),
        height=400, margin=dict(l=0, r=20, t=40, b=10),
        xaxis=dict(showgrid=False, zeroline=False, title="Tahun"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zeroline=False, title="Persentase (%)"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2)
    )
    st.plotly_chart(fig_gk, use_container_width=True)

    st.markdown(f"""
    <div class="glass-card">
        <h4 style="margin-top:0;">🔍 Interpretasi Model Kemiskinan</h4>
        <p style="color:rgba(255,255,255,0.8); line-height:1.8;">
        Tingkat kemiskinan diproyeksikan berada di angka <b>{result_gk['target_pred']:,.2f}%</b> pada 2027.
        Meskipun ada tren penurunan rata-rata sebesar <b>{result_gk['slope']:.3f}% per tahun</b>, angkanya masih berada di dua digit.
        <br><br>
        Yang menjadi perhatian: jika dana Otsus dihentikan, apakah tingkat kemiskinan akan berbalik naik?
        Tanpa Dana Otsus setelah 2027, risiko stagnasi ekonomi sangat nyata jika investasi swasta tidak masuk.
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)
tampilkan_catatan_sumber()
