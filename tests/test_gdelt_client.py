import pytest
from utils.gdelt_client import classify_tone, is_relevant

def test_classify_tone():
    assert classify_tone(2.5) == "Sangat Positif"
    assert classify_tone(1.0) == "Positif"
    assert classify_tone(0.0) == "Netral"
    assert classify_tone(-1.0) == "Negatif"
    assert classify_tone(-3.0) == "Sangat Negatif"
    assert classify_tone(None) == "Tidak diketahui"

def test_is_relevant():
    assert is_relevant("Dana Otsus Aceh diperpanjang", "otsus") == True
    assert is_relevant("Pembangunan jalan di aceh", "pembangunan") == True
    assert is_relevant("KPK sita aset", "korupsi_otsus") == False # No "aceh"
    assert is_relevant("KPK periksa gubernur aceh soal dana", "korupsi_otsus") == True
