import sys
import os
import pandas as pd
import json

# Tambahkan path proyek ke sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.constants import (
    OTSUS_TOTAL_TAHUNAN, PAD_ACEH_TAHUNAN, KEMISKINAN_NASIONAL_TAHUNAN,
    KEMISKINAN_SUMUT_TAHUNAN, SILPA_APBA_TAHUNAN, GINI_RATIO_ACEH_TAHUNAN,
    TPT_ACEH_TAHUNAN
)
from utils.loader import (
    load_otsus_total, load_otsus_kabupaten, load_kemiskinan_kabupaten, load_ipm_kabupaten
)

def validate():
    report = []
    report.append("=== LAPORAN VALIDASI DATA ACEH OTSUS ===")
    
    # 1. Validasi Konstanta
    report.append("\n[1] VALIDASI KONSTANTA (utils/constants.py)")
    constants = {
        "Dana Otsus": OTSUS_TOTAL_TAHUNAN,
        "PAD Aceh": PAD_ACEH_TAHUNAN,
        "Kemiskinan Nasional": KEMISKINAN_NASIONAL_TAHUNAN,
        "Kemiskinan Sumut": KEMISKINAN_SUMUT_TAHUNAN,
        "SiLPA APBA": SILPA_APBA_TAHUNAN,
        "Gini Ratio": GINI_RATIO_ACEH_TAHUNAN,
        "TPT Aceh": TPT_ACEH_TAHUNAN
    }
    
    for name, data_dict in constants.items():
        years = sorted(list(data_dict.keys()))
        if not years:
            report.append(f"❌ {name}: KOSONG")
            continue
            
        has_null = any(v is None for v in data_dict.values())
        status = "❌ ADA NULL" if has_null else "✅ AMAN"
        report.append(f"{status} | {name.ljust(20)} | Tahun: {years[0]} - {years[-1]} | Total Data: {len(years)}")

    # 2. Validasi DataFrame CSV
    report.append("\n[2] VALIDASI DATA CSV (utils/loader.py)")
    
    try:
        df_otsus = load_otsus_total()
        if not df_otsus.is_empty():
            years = df_otsus["tahun"].to_list()
            report.append(f"✅ AMAN | df_otsus (CSV/Parquet) | Tahun: {min(years)} - {max(years)} | Baris: {len(df_otsus)}")
        else:
            report.append("❌ df_otsus KOSONG")
    except Exception as e:
        report.append(f"❌ ERROR df_otsus: {e}")

    try:
        df_kemiskinan = load_kemiskinan_kabupaten()
        if not df_kemiskinan.is_empty():
            years = df_kemiskinan["tahun"].to_list()
            kabs = df_kemiskinan["kabupaten"].n_unique()
            nulls = df_kemiskinan.null_count().to_pandas().values.sum()
            status = "✅ AMAN" if nulls == 0 else f"⚠️ {nulls} NULL"
            report.append(f"{status} | df_kemiskinan (CSV)    | Tahun: {min(years)} - {max(years)} | Kab/Kota: {kabs} | Baris: {len(df_kemiskinan)}")
        else:
            report.append("❌ df_kemiskinan KOSONG")
    except Exception as e:
        report.append(f"❌ ERROR df_kemiskinan: {e}")

    try:
        df_ipm = load_ipm_kabupaten()
        if not df_ipm.is_empty():
            years = df_ipm["tahun"].to_list()
            kabs = df_ipm["kabupaten"].n_unique()
            nulls = df_ipm.null_count().to_pandas().values.sum()
            status = "✅ AMAN" if nulls == 0 else f"⚠️ {nulls} NULL"
            report.append(f"{status} | df_ipm (CSV)           | Tahun: {min(years)} - {max(years)} | Kab/Kota: {kabs} | Baris: {len(df_ipm)}")
        else:
            report.append("❌ df_ipm KOSONG")
    except Exception as e:
        report.append(f"❌ ERROR df_ipm: {e}")

    # 3. Validasi Konsistensi Rentang Waktu (Merged View Check)
    report.append("\n[3] CEK KONSISTENSI MERGE / TUMPANG TINDIH")
    otsus_years = set(OTSUS_TOTAL_TAHUNAN.keys())
    gini_years = set(GINI_RATIO_ACEH_TAHUNAN.keys())
    tpt_years = set(TPT_ACEH_TAHUNAN.keys())
    
    missing_gini = sorted(list(otsus_years - gini_years))
    missing_tpt = sorted(list(otsus_years - tpt_years))
    
    report.append(f"⚠️ Peringatan Merge: Tahun Otsus tanpa data Gini Ratio: {missing_gini} (Akan diisi None di UI)")
    report.append(f"⚠️ Peringatan Merge: Tahun Otsus tanpa data TPT: {missing_tpt} (Akan diisi None di UI)")
    
    print("\n".join(report))

if __name__ == "__main__":
    validate()
