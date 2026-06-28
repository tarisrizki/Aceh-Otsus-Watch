import pytest
from utils.llm_chat import execute_llm_sql
import polars as pl

def test_execute_llm_sql_valid():
    sql = "SELECT * FROM otsus_total LIMIT 1"
    df = execute_llm_sql(sql)
    assert df is not None
    assert isinstance(df, pl.DataFrame)
    assert not df.is_empty()

def test_execute_llm_sql_invalid():
    # Should block non-SELECT or forbidden keywords
    sql_drop = "DROP TABLE otsus_total"
    assert execute_llm_sql(sql_drop) is None
    
    sql_delete = "DELETE FROM otsus_total WHERE tahun = 2008"
    assert execute_llm_sql(sql_delete) is None

    sql_insert = "INSERT INTO otsus_total (tahun) VALUES (2025)"
    assert execute_llm_sql(sql_insert) is None
