import pytest
import polars as pl
from utils.loader import load_otsus_total, load_ipm_kabupaten

def test_load_otsus_total():
    df = load_otsus_total()
    assert isinstance(df, pl.DataFrame)
    assert not df.is_empty()
    assert "total_otsus_triliun" in df.columns

def test_load_ipm_kabupaten():
    df = load_ipm_kabupaten()
    assert isinstance(df, pl.DataFrame)
    assert not df.is_empty()
    assert "ipm" in df.columns
