"""DuckDB connection manager dengan FTS extension."""
import duckdb
import os
from pathlib import Path
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

DUCKDB_PATH = os.getenv("DUCKDB_PATH", "data/aceh_otsus.duckdb")

@st.cache_resource
def get_connection() -> duckdb.DuckDBPyConnection:
    """Return DuckDB connection dengan FTS extension loaded."""
    Path("data").mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(DUCKDB_PATH)
    try:
        conn.execute("INSTALL fts;")
        conn.execute("LOAD fts;")
    except Exception:
        pass  # Extension sudah terinstall
    return conn


def close_connection(conn: duckdb.DuckDBPyConnection):
    """Tutup koneksi DuckDB dengan aman. (Dinonaktifkan karena koneksi di-cache secara global oleh Streamlit)"""
    pass


def table_exists(conn: duckdb.DuckDBPyConnection, table_name: str) -> bool:
    """Cek apakah tabel sudah ada di DuckDB."""
    result = conn.execute(
        "SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
        [table_name]
    ).fetchone()
    return result[0] > 0
