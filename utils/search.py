"""
Full-text search engine menggunakan DuckDB FTS (BM25 ranking).
Disesuaikan untuk tabel Aceh Otsus Watch.
"""
import duckdb
import polars as pl
from utils.db import get_connection, close_connection


def build_search_index(conn: duckdb.DuckDBPyConnection):
    """
    Buat tabel search corpus dan FTS index dari semua sumber data.
    Jalankan sekali setelah semua Parquet tersedia.
    """
    conn.execute("INSTALL fts; LOAD fts;")

    # Buat tabel gabungan dari semua sumber
    conn.execute("""
        CREATE OR REPLACE TABLE search_corpus AS
        WITH otsus_data AS (
            SELECT
                'Otsus Kabupaten' AS sumber,
                kabupaten,
                'dana otsus' AS topik,
                CAST(tahun AS VARCHAR) AS tahun,
                CONCAT(
                    'Dana Otsus ', kabupaten,
                    ' tahun ', tahun, ': Rp ',
                    ROUND(dana_otsus_miliar, 2), ' Miliar'
                ) AS konten
            FROM otsus_kabupaten
            WHERE dana_otsus_miliar IS NOT NULL
        ),
        kemiskinan_data AS (
            SELECT
                'Garis Kemiskinan' AS sumber,
                kabupaten,
                'kemiskinan' AS topik,
                CAST(tahun AS VARCHAR) AS tahun,
                CONCAT(
                    'Garis Kemiskinan ', kabupaten,
                    ' tahun ', tahun, ': Rp ',
                    garis_kemiskinan, '/kapita/bulan'
                ) AS konten
            FROM kemiskinan_kabupaten
            WHERE garis_kemiskinan IS NOT NULL
        ),
        ipm_data AS (
            SELECT
                'BPS IPM' AS sumber,
                kabupaten,
                'ipm' AS topik,
                CAST(tahun AS VARCHAR) AS tahun,
                CONCAT(
                    'IPM ', kabupaten,
                    ' tahun ', tahun, ': ',
                    ipm, ' (', kategori, ')'
                ) AS konten
            FROM ipm_kabupaten
            WHERE ipm IS NOT NULL
        ),
        gdelt_data AS (
            SELECT
                'Media Berita' AS sumber,
                COALESCE(
                    (SELECT k.kabupaten FROM (
                        SELECT kabupaten FROM otsus_kabupaten GROUP BY kabupaten
                    ) k WHERE title LIKE '%' || k.kabupaten || '%' LIMIT 1),
                    'Aceh'
                ) AS kabupaten,
                topic AS topik,
                SUBSTR(seendate, 1, 4) AS tahun,
                CONCAT(title, ' — ', domain) AS konten
            FROM gdelt_articles
            WHERE title IS NOT NULL
        )
        SELECT ROW_NUMBER() OVER () AS doc_id, * FROM (
            SELECT * FROM otsus_data
            UNION ALL SELECT * FROM kemiskinan_data
            UNION ALL SELECT * FROM ipm_data
            UNION ALL SELECT * FROM gdelt_data
        )
    """)

    # Buat FTS index dengan BM25
    try:
        conn.execute("""
            PRAGMA create_fts_index(
                'search_corpus', 'doc_id',
                'sumber', 'kabupaten', 'topik', 'tahun', 'konten',
                overwrite=1
            );
        """)
        print("✅ FTS index berhasil dibuat")
    except Exception as e:
        print(f"FTS index note: {e}")


def full_text_search(
    query: str,
    limit: int = 20,
    filter_sumber: list[str] | None = None,
) -> pl.DataFrame:
    """
    Lakukan pencarian full-text dengan BM25 ranking.
    """
    if not query or not query.strip():
        return pl.DataFrame()

    conn = get_connection()

    try:
        # Coba FTS search dulu
        fts_query = f"""
            SELECT
                doc_id,
                sumber,
                kabupaten,
                topik,
                tahun,
                konten,
                fts_main_search_corpus.match_bm25(
                    doc_id, ?,
                    fields := 'konten,kabupaten,topik'
                ) AS score
            FROM search_corpus
            WHERE score IS NOT NULL
            {f"AND sumber IN ({','.join(['?'] * len(filter_sumber))})" if filter_sumber else ""}
            ORDER BY score DESC
            LIMIT {limit}
        """
        params = [query] + (filter_sumber if filter_sumber else [])
        result = conn.execute(fts_query, params).pl()

    except Exception:
        # Fallback ke LIKE search jika FTS belum diinisiasi
        like_query = f"""
            SELECT
                doc_id,
                sumber,
                kabupaten,
                topik,
                tahun,
                konten,
                1.0 AS score
            FROM search_corpus
            WHERE (
                LOWER(konten) LIKE LOWER(?)
                OR LOWER(kabupaten) LIKE LOWER(?)
                OR LOWER(topik) LIKE LOWER(?)
            )
            {f"AND sumber IN ({','.join(['?'] * len(filter_sumber))})" if filter_sumber else ""}
            ORDER BY konten
            LIMIT {limit}
        """
        pattern = f"%{query}%"
        params = [pattern, pattern, pattern] + (filter_sumber if filter_sumber else [])
        result = conn.execute(like_query, params).pl()

    finally:
        close_connection(conn)

    return result
