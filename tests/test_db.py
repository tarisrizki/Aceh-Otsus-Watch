import pytest
import duckdb
from utils.db import get_connection, table_exists

def test_get_connection():
    conn = get_connection()
    assert isinstance(conn, duckdb.DuckDBPyConnection)
    
def test_table_exists():
    conn = get_connection()
    # Pastikan tabel 'otsus_total' ada setelah build_parquet
    assert table_exists(conn, "otsus_total") == True
    # Pastikan tabel palsu tidak ada
    assert table_exists(conn, "tabel_palsu_123") == False
