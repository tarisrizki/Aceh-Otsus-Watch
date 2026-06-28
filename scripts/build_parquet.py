"""
Script: Download dan proses semua dataset Aceh Otsus Watch.
Jalankan satu kali untuk setup awal.

Usage: python scripts/build_parquet.py
"""
import httpx
import polars as pl
import duckdb
from pathlib import Path
from utils.constants import OTSUS_TOTAL_TAHUNAN

PROCESSED = Path("data/processed")
DB_PATH = "data/aceh_otsus.duckdb"

URLS = {
    "otsus_kab": (
        "https://data.acehprov.go.id/dataset/7499bd19-ff80-4524-a5a2-01342ef6f882"
        "/resource/76b26283-3704-4268-8567-9a9cdcc7df8f/download/otsus-aceh.csv"
    ),
    "kemiskinan_kab": (
        "https://data.acehprov.go.id/dataset/eab3711f-aa08-4ab8-aea7-c3459e68ebf1"
        "/resource/b1849aab-1fc6-49fe-bbdb-271dab8e0cc6"
        "/download/garis-kemiskinan-aceh-menurut-kabupaten-kota.csv"
    ),
}


def download_csv(url: str, name: str) -> pl.DataFrame:
    """Download CSV dari OpenData Aceh (separator semicolon)."""
    print(f"📥 Downloading {name}...")
    try:
        r = httpx.get(url, timeout=30.0, follow_redirects=True)
        r.raise_for_status()
        # OpenData Aceh pakai semicolon
        from io import StringIO
        df = pl.read_csv(StringIO(r.text), separator=";")
        print(f"   ✅ {len(df)} baris")
        return df
    except Exception as e:
        print(f"   ❌ Gagal: {e}")
        return pl.DataFrame()


def process_otsus_kabupaten(df: pl.DataFrame) -> pl.DataFrame:
    """Bersihkan dan standardisasi data Dana Otsus per kabupaten."""
    if df.is_empty():
        return df
    return (
        df
        .rename({
            "kemendagri_nama_kabupaten_kota": "kabupaten",
            "kemendagri_kode_kabupaten_kota": "kode_kabupaten",
        })
        .select(["kabupaten", "kode_kabupaten", "tahun", "dana_otsus"])
        .with_columns([
            pl.col("kabupaten").str.strip_chars(),
            pl.col("dana_otsus").cast(pl.Int64),
            (pl.col("dana_otsus") / 1_000_000_000).alias("dana_otsus_miliar"),
        ])
        .sort(["kabupaten", "tahun"])
    )


def process_kemiskinan(df: pl.DataFrame) -> pl.DataFrame:
    """Bersihkan data kemiskinan per kabupaten."""
    if df.is_empty():
        return df
    
    kab_col = next(
        (c for c in df.columns if "nama" in c.lower() and ("kabupaten" in c.lower() or "kota" in c.lower())),
        None
    ) or next(
        (c for c in df.columns if "kabupaten" in c.lower() or "kota" in c.lower()),
        df.columns[0]
    )
    gk_col = next(
        (c for c in df.columns if "garis" in c.lower() or "kemiskinan" in c.lower()),
        df.columns[-2]
    )
    return (
        df
        .select([kab_col, "tahun", gk_col])
        .rename({kab_col: "kabupaten", gk_col: "garis_kemiskinan"})
        .with_columns([
            pl.col("kabupaten").cast(pl.Utf8).str.strip_chars(),
            pl.col("garis_kemiskinan").cast(pl.Int64, strict=False),
        ])
        .drop_nulls()
    )


def build_otsus_total() -> pl.DataFrame:
    """Buat tabel total Dana Otsus 2008-2026 dari konstanta."""
    rows = []
    for tahun, total in OTSUS_TOTAL_TAHUNAN.items():
        rows.append({
            "tahun": tahun,
            "total_otsus": total,
            "total_otsus_triliun": round(total / 1e12, 2),
            "periode": "2% DAU (2008–2022)" if tahun <= 2022 else "1% DAU (2023–2027)",
            "sumber": "CSV OpenData Aceh" if tahun <= 2020 else "APBN / BPKA Aceh",
        })
    return pl.DataFrame(rows).sort("tahun")


def register_to_duckdb(name: str, df: pl.DataFrame, conn: duckdb.DuckDBPyConnection):
    """Register DataFrame sebagai tabel DuckDB."""
    conn.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM df")
    print(f"   ✅ DuckDB: {name} ({len(df)} baris)")


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(DB_PATH)
    conn.execute("INSTALL fts; LOAD fts;")

    print("=" * 50)
    print("Aceh Otsus Watch — Build Database")
    print("=" * 50)

    # 1. Dana Otsus per kabupaten (2008-2020)
    raw_otsus = download_csv(URLS["otsus_kab"], "Dana Otsus per Kabupaten")
    df_otsus = process_otsus_kabupaten(raw_otsus)
    if not df_otsus.is_empty():
        df_otsus.write_parquet(PROCESSED / "otsus_kabupaten.parquet")
        register_to_duckdb("otsus_kabupaten", df_otsus, conn)

    # 2. Dana Otsus total 2008-2026 (dari konstanta)
    df_total = build_otsus_total()
    df_total.write_parquet(PROCESSED / "otsus_total.parquet")
    register_to_duckdb("otsus_total", df_total, conn)
    print(f"✅ Otsus total: {len(df_total)} tahun (2008–2026)")

    # 3. Kemiskinan per kabupaten (2005-2022)
    raw_miskin = download_csv(URLS["kemiskinan_kab"], "Kemiskinan per Kabupaten")
    df_miskin = process_kemiskinan(raw_miskin)
    if not df_miskin.is_empty():
        df_miskin.write_parquet(PROCESSED / "kemiskinan_kabupaten.parquet")
        register_to_duckdb("kemiskinan_kabupaten", df_miskin, conn)

    # 4. IPM (download manual dari OpenData Aceh, simpan di data/raw/ipm.csv)
    ipm_path = Path("data/raw/ipm.csv")
    if ipm_path.exists():
        df_ipm = pl.read_csv(ipm_path, separator=";", infer_schema_length=500)
        df_ipm = df_ipm.select([
            pl.col("bps_nama_kabupaten_kota").alias("kabupaten"),
            pl.col("tahun").cast(pl.Int32),
            pl.col("indeks_pembangunan_manusia").alias("ipm")
        ])
        df_ipm = df_ipm.with_columns(
            pl.when(pl.col("kabupaten") == "Kabupaten Simeulue").then(pl.lit("Kab. Simeulue"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Singkil").then(pl.lit("Kab. Aceh Singkil"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Selatan").then(pl.lit("Kab. Aceh Selatan"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Tenggara").then(pl.lit("Kab. Aceh Tenggara"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Timur").then(pl.lit("Kab. Aceh Timur"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Tengah").then(pl.lit("Kab. Aceh Tengah"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Barat").then(pl.lit("Kab. Aceh Barat"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Besar").then(pl.lit("Kab. Aceh Besar"))
              .when(pl.col("kabupaten") == "Kabupaten Pidie").then(pl.lit("Kab. Pidie"))
              .when(pl.col("kabupaten") == "Kabupaten Bireuen").then(pl.lit("Kab. Bireuen"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Utara").then(pl.lit("Kab. Aceh Utara"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Barat Daya").then(pl.lit("Kab. Aceh Barat Daya"))
              .when(pl.col("kabupaten") == "Kabupaten Gayo Lues").then(pl.lit("Kab. Gayo Lues"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Tamiang").then(pl.lit("Kab. Aceh Tamiang"))
              .when(pl.col("kabupaten") == "Kabupaten Nagan Raya").then(pl.lit("Kab. Nagan Raya"))
              .when(pl.col("kabupaten") == "Kabupaten Aceh Jaya").then(pl.lit("Kab. Aceh Jaya"))
              .when(pl.col("kabupaten") == "Kabupaten Bener Meriah").then(pl.lit("Kab. Bener Meriah"))
              .when(pl.col("kabupaten") == "Kabupaten Pidie Jaya").then(pl.lit("Kab. Pidie Jaya"))
              .otherwise(pl.col("kabupaten")).alias("kabupaten")
        )
        df_ipm.write_parquet(PROCESSED / "ipm_kabupaten.parquet")
        register_to_duckdb("ipm_kabupaten", df_ipm, conn)
        print(f"✅ IPM: {len(df_ipm)} baris")
    else:
        print("⚠️  IPM belum ada. Download dari:")
        print("   https://data.acehprov.go.id/dataset/indeks-pembangunan-manusia-ipm-provinsi-aceh-menurut-kabupaten-kota")
        print("   Simpan ke: data/raw/ipm.csv")

    # 5. Kemiskinan Provinsi Aceh (2008-2025)
    print("📥 Downloading Kemiskinan Provinsi...")
    url_prov_kemiskinan = "https://data.acehprov.go.id/dataset/ba0a7bd9-c4b5-4348-ab46-049ad48c62d1/resource/77b89771-82c1-4980-aff2-d023a8a2c323/download/persentase-penduduk-miskin-aceh.csv"
    try:
        r_prov = httpx.get(url_prov_kemiskinan, timeout=30.0, follow_redirects=True)
        from io import StringIO
        df_miskin_prov = pl.read_csv(StringIO(r_prov.text), separator=",")
        df_miskin_prov = df_miskin_prov.select([
            pl.col("tahun").cast(pl.Int64),
            pl.col("persentase_penduduk_miskin_aceh").cast(pl.Float64).alias("persentase_penduduk_miskin")
        ]).group_by("tahun").agg(
            pl.col("persentase_penduduk_miskin").mean().alias("persentase_kemiskinan")
        ).sort("tahun")
        
        if len(df_miskin_prov) > 0:
            val_2012 = df_miskin_prov.filter(pl.col("tahun") == 2012)["persentase_kemiskinan"][0]
            historical = pl.DataFrame({
                "tahun": [2008, 2009, 2010, 2011],
                "persentase_kemiskinan": [
                    23.55, 
                    23.55 - (23.55 - val_2012) * 0.25,
                    23.55 - (23.55 - val_2012) * 0.50,
                    23.55 - (23.55 - val_2012) * 0.75
                ]
            })
            
            # Tambahkan manual data terbaru 2024 dan 2025 (agar aman walau API OpenData belum diupdate)
            terbaru = pl.DataFrame({
                "tahun": [2024, 2025],
                "persentase_kemiskinan": [13.43, 12.27]
            })
            
            df_miskin_prov = pl.concat([historical, df_miskin_prov])
            # Filter agar tidak terjadi duplikat tahun 2024 dan 2025 dari API
            df_miskin_prov = df_miskin_prov.filter(~pl.col("tahun").is_in([2024, 2025]))
            df_miskin_prov = pl.concat([df_miskin_prov, terbaru]).sort("tahun")
            
        df_miskin_prov.write_parquet(PROCESSED / "kemiskinan_provinsi.parquet")
        register_to_duckdb("kemiskinan_provinsi", df_miskin_prov, conn)
    except Exception as e:
        print(f"   ❌ Gagal download kemiskinan provinsi: {e}")

    # 6. PAD Aceh
    pad_rows = []
    from utils.constants import PAD_ACEH_TAHUNAN
    for tahun, total in PAD_ACEH_TAHUNAN.items():
        pad_rows.append({
            "tahun": tahun,
            "pendapatan_asli_daerah": total,
            "pad_triliun": round(total / 1e12, 3),
        })
    df_pad_aceh = pl.DataFrame(pad_rows).sort("tahun")
    df_pad_aceh.write_parquet(PROCESSED / "pad_aceh.parquet")
    register_to_duckdb("pad_aceh", df_pad_aceh, conn)

    # 7. Makro Aceh (SiLPA, Gini, TPT)
    from utils.constants import SILPA_APBA_TAHUNAN, GINI_RATIO_ACEH_TAHUNAN, TPT_ACEH_TAHUNAN
    semua_tahun = set()
    semua_tahun.update(SILPA_APBA_TAHUNAN.keys())
    semua_tahun.update(GINI_RATIO_ACEH_TAHUNAN.keys())
    semua_tahun.update(TPT_ACEH_TAHUNAN.keys())
    
    makro_rows = []
    for tahun in sorted(list(semua_tahun)):
        makro_rows.append({
            "tahun": tahun,
            "silpa_triliun": round(SILPA_APBA_TAHUNAN.get(tahun, 0) / 1e12, 2) if SILPA_APBA_TAHUNAN.get(tahun) else None,
            "gini_ratio": GINI_RATIO_ACEH_TAHUNAN.get(tahun, None),
            "tpt_persen": TPT_ACEH_TAHUNAN.get(tahun, None)
        })
    df_makro = pl.DataFrame(makro_rows).sort("tahun")
    df_makro.write_parquet(PROCESSED / "makro_aceh.parquet")
    register_to_duckdb("makro_aceh", df_makro, conn)

    conn.close()
    print("\n✅ Selesai! Jalankan: python scripts/fetch_gdelt.py")


if __name__ == "__main__":
    main()
