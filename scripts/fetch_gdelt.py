"""
Script: Fetch data berita dari GDELT 2.0 → simpan ke Parquet + DuckDB.
Tidak memerlukan API key. Gratis.

Usage:
    python scripts/fetch_gdelt.py
"""
import polars as pl
import duckdb
from pathlib import Path
from utils.gdelt_client import fetch_gdelt_for_topic
from utils.constants import ACEH_KEYWORDS_GDELT

PROCESSED = Path("data/processed")
DB_PATH = "data/aceh_otsus.duckdb"


def main():
    print("=" * 50)
    print("Fetch GDELT 2.0 data untuk semua topik Aceh")
    print("=" * 50)
    print("⚠️  Ini akan memakan waktu ~2-3 menit (rate limit friendly)")

    PROCESSED.mkdir(parents=True, exist_ok=True)
    all_articles = []

    for topic in ACEH_KEYWORDS_GDELT.keys():
        print(f"\n🔍 Fetching topik: {topic}...")
        df = fetch_gdelt_for_topic(topic, timespan="3months")

        if not df.is_empty():
            all_articles.append(df)
            print(f"   → {len(df)} artikel ditemukan")
        else:
            print(f"   → Tidak ada artikel (cek koneksi internet)")

    if all_articles:
        combined = pl.concat(all_articles, how="diagonal")
        output_path = PROCESSED / "gdelt_aceh.parquet"
        combined.write_parquet(output_path)
        print(f"\n✅ Disimpan: {output_path} ({len(combined)} total artikel)")

        conn = duckdb.connect(DB_PATH)
        conn.execute(f"""
            CREATE OR REPLACE TABLE gdelt_articles AS
            SELECT * FROM read_parquet('{output_path}')
        """)
        conn.close()
        print("✅ DuckDB tabel: gdelt_articles")
    else:
        print("\n⚠️  Tidak ada data berita ditemukan. Buat tabel kosong sebagai fallback...")
        conn = duckdb.connect(DB_PATH)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS gdelt_articles (
                url VARCHAR, title VARCHAR, domain VARCHAR,
                seendate VARCHAR, language VARCHAR, sourcecountry VARCHAR,
                topic VARCHAR, keyword_used VARCHAR, tone DOUBLE
            )
        """)
        conn.close()

    print("\n✅ Selesai fetch GDELT!")


if __name__ == "__main__":
    main()
