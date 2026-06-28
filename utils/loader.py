"""Load data dari Parquet menggunakan Polars."""
import polars as pl
from pathlib import Path
import duckdb
import streamlit as st
from utils.db import get_connection, close_connection

PROCESSED_DIR = Path("data/processed")

@st.cache_data(ttl=3600)
def _safe_load(filename: str) -> pl.DataFrame:
    """Load Parquet file dengan error handling."""
    path = PROCESSED_DIR / filename
    if not path.exists():
        return pl.DataFrame()
    try:
        return pl.read_parquet(path)
    except Exception as e:
        print(f"Error loading {filename}: {e}")
        return pl.DataFrame()


def load_otsus_kabupaten() -> pl.DataFrame:
    return _safe_load("otsus_kabupaten.parquet")


def load_otsus_total() -> pl.DataFrame:
    return _safe_load("otsus_total.parquet")


def load_kemiskinan_kabupaten() -> pl.DataFrame:
    return _safe_load("kemiskinan_kabupaten.parquet")

def load_kemiskinan_provinsi() -> pl.DataFrame:
    return _safe_load("kemiskinan_provinsi.parquet")


def load_ipm_kabupaten() -> pl.DataFrame:
    df = _safe_load("ipm_kabupaten.parquet")
    if not df.is_empty():
        df = df.with_columns(
            pl.col("kabupaten").str.replace("Kab. ", "Kabupaten ", literal=True)
        )
    return df


def load_gdelt() -> pl.DataFrame:
    return _safe_load("gdelt_aceh.parquet")

def load_pad_aceh() -> pl.DataFrame:
    return _safe_load("pad_aceh.parquet")

def load_pad_sumatera() -> pl.DataFrame:
    return _safe_load("pad_sumatera.parquet")


def query_duckdb(sql: str) -> pl.DataFrame:
    """
    Jalankan SQL query di DuckDB dan return Polars DataFrame.
    Gunakan ini untuk query analitik kompleks.
    """
    conn = get_connection()
    try:
        result = conn.execute(sql).pl()
        return result
    except Exception as e:
        print(f"DuckDB query error: {e}")
        return pl.DataFrame()
    finally:
        close_connection(conn)


@st.cache_data(ttl=3600)
def get_kabupaten_list() -> list[str]:
    """Return daftar unik kabupaten dari data Otsus."""
    df = load_otsus_kabupaten()
    if df.is_empty():
        from utils.constants import KABUPATEN_ACEH
        return KABUPATEN_ACEH
    return sorted(df["kabupaten"].unique().to_list())

@st.cache_data(ttl=3600)
def get_tahun_list() -> list[int]:
    """Return daftar tahun yang tersedia."""
    df = load_otsus_kabupaten()
    if df.is_empty():
        return list(range(2008, 2021))
    return sorted(df["tahun"].unique().to_list())

def tampilkan_catatan_sumber():
    """Tampilkan catatan transparansi sumber data."""
    import streamlit as st
    from utils.constants import CATATAN_DATA
    st.caption(f"ℹ️ {CATATAN_DATA}")
