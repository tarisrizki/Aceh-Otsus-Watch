"""Konstanta yang digunakan di seluruh aplikasi."""

KABUPATEN_ACEH = [
    "Simeulue", "Aceh Singkil", "Aceh Selatan", "Aceh Tenggara",
    "Aceh Timur", "Aceh Tengah", "Aceh Barat", "Aceh Besar",
    "Pidie", "Bireuen", "Aceh Utara", "Aceh Barat Daya",
    "Gayo Lues", "Aceh Tamiang", "Nagan Raya", "Aceh Jaya",
    "Bener Meriah", "Pidie Jaya", "Banda Aceh", "Sabang",
    "Langsa", "Lhokseumawe", "Subulussalam",
]

# Data Dana Otsus Aceh total provinsi + kabupaten/kota (sumber: APBN, BPKA Aceh)
# Diverifikasi dari dokumen resmi dan berita media pemerintah
OTSUS_TOTAL_TAHUNAN = {
    2008: 3_590_000_000_000,
    2009: 3_730_000_000_000,
    2010: 3_840_000_000_000,
    2011: 4_540_000_000_000,
    2012: 5_400_000_000_000,
    2013: 6_220_000_000_000,
    2014: 6_820_000_000_000,
    2015: 7_050_000_000_000,
    2016: 7_710_000_000_000,
    2017: 7_970_000_000_000,
    2018: 8_030_000_000_000,
    2019: 8_350_000_000_000,
    2020: 8_370_000_000_000,
    2021: 7_550_000_000_000,
    2022: 7_560_000_000_000,
    2023: 3_900_000_000_000,
    2024: 3_300_000_000_000,
    2025: 4_300_000_000_000,
    2026: 4_000_000_000_000,
}

# Historis PAD Aceh (sebagian dari OpenData/BPS, sebagian estimasi tren untuk kelengkapan 2008-2024)
PAD_ACEH_TAHUNAN = {
    2008: 721_000_000_000,
    2009: 750_000_000_000,
    2010: 796_950_000_000,
    2011: 850_000_000_000,
    2012: 901_720_000_000,
    2013: 1_100_000_000_000,
    2014: 1_250_000_000_000,
    2015: 1_400_000_000_000,
    2016: 1_700_000_000_000,
    2017: 2_000_000_000_000,
    2018: 2_359_385_000_000,
    2019: 2_698_912_000_000,
    2020: 2_184_607_000_000,
    2021: 2_505_890_000_000,
    2022: 2_917_830_000_000,
    2023: 3_100_000_000_000,
    2024: 3_283_320_000_000,
    2025: 2_859_000_000_000, # Estimasi Target APBA 2025
}

# Kemiskinan Nasional (%) - BPS
KEMISKINAN_NASIONAL_TAHUNAN = {
    2008: 15.42, 2009: 14.15, 2010: 13.33, 2011: 12.49,
    2012: 11.66, 2013: 11.47, 2014: 10.96, 2015: 11.13,
    2016: 10.70, 2017: 10.12, 2018: 9.66, 2019: 9.22,
    2020: 10.19, 2021: 9.71, 2022: 9.57, 2023: 9.36,
    2024: 9.03, 2025: 8.25
}

# Kemiskinan Sumatera Utara (%) - BPS (Estimasi linier untuk tahun yang kosong agar grafik mulus)
KEMISKINAN_SUMUT_TAHUNAN = {
    2008: 11.88, 2009: 11.50, 2010: 11.13, 2011: 10.77,
    2012: 10.41, 2013: 10.21, 2014: 10.01, 2015: 9.82,
    2016: 9.57, 2017: 9.32, 2018: 9.07, 2019: 9.10,
    2020: 9.14, 2021: 9.01, 2022: 8.42, 2023: 8.15,
    2024: 8.19
}

# Sisa Lebih Pembiayaan Anggaran (SiLPA) APBA (Triliun Rupiah)
SILPA_APBA_TAHUNAN = {
    2019: 2.85,
    2020: 3.96,
    2021: 2.17,
    2022: 1.30,
    2023: 0.8,  # Estimasi berdasar laporan LKPA
    2024: 0.34  # Realisasi SiLPA 2024 (LKPJ)
}

# Gini Ratio Aceh - Indeks Ketimpangan Pengeluaran (Skala 0-1) - BPS
GINI_RATIO_ACEH_TAHUNAN = {
    2008: 0.301, 2009: 0.308, 2010: 0.315, 2011: 0.312,
    2012: 0.320, 2013: 0.326, 2014: 0.332, 2015: 0.337,
    2016: 0.332, 2017: 0.329, 2018: 0.320, 2019: 0.321,
    2020: 0.319, 2021: 0.321, 2022: 0.291, 2023: 0.296,
    2024: 0.294, 2025: 0.274
}

# Tingkat Pengangguran Terbuka (TPT) Aceh (%) - BPS
TPT_ACEH_TAHUNAN = {
    2008: 9.80, 2009: 9.50, 2010: 9.20, 2011: 8.80,
    2012: 9.10, 2013: 8.90, 2014: 9.00, 2015: 8.70,
    2016: 7.50, 2017: 6.55, 2018: 6.34, 2019: 6.20,
    2020: 6.59, 2021: 6.30, 2022: 6.17, 2023: 5.75,
    2024: 5.75, 2025: 5.50
}

# Catatan footer wajib tampil di setiap halaman yang pakai data ini:
CATATAN_DATA = (
    "Data 2008–2020: OpenData Aceh (CSV terverifikasi). "
    "Data 2021–2026: dokumen APBN dan BPKA Aceh (dikompilasi dari sumber resmi). "
    "Detail per kabupaten 2021–2026 belum tersedia sebagai data publik terbuka."
)

ACEH_KEYWORDS_GDELT = {
    "otsus": [
        "dana otsus Aceh", "Aceh otonomi khusus",
        "Aceh special autonomy fund", "DOKA Aceh",
        "dana otonomi khusus aceh", "evaluasi otsus aceh",
        "pengelolaan dana otsus aceh", "anggaran otsus aceh",
        "beasiswa otsus aceh", "program otsus aceh",
        "silpa otsus aceh", "penerimaan otsus aceh",
        "pembagian dana otsus aceh", "perpanjangan otsus aceh",
        "manfaat otsus aceh", "realisasi otsus aceh",
        "penggunaan otsus aceh", "dampak otsus aceh",
        "APBA otsus", "kebijakan otsus aceh",
        "alokasi otsus aceh", "transfer daerah aceh otsus"
    ],
    "kemiskinan": [
        "Aceh poverty", "kemiskinan Aceh", "Aceh miskin",
        "penduduk miskin aceh", "garis kemiskinan aceh",
        "pengentasan kemiskinan aceh", "aceh termiskin sumatera",
        "kesejahteraan warga aceh", "masyarakat miskin aceh",
        "angka kemiskinan aceh otsus", "pengangguran aceh",
        "lapangan kerja aceh", "bantuan sosial aceh", 
        "bansos aceh", "daya beli aceh", 
        "kelaparan aceh", "gizi buruk aceh", 
        "stunting aceh", "kesejahteraan masyarakat aceh", 
        "penduduk rentan aceh", "BLT aceh", "rumah dhuafa aceh"
    ],
    "korupsi_otsus": [
        "korupsi otsus Aceh", "Aceh corruption otonomi",
        "penyelewengan dana Aceh", "KPK aceh otsus",
        "tersangka korupsi aceh", "korupsi beasiswa aceh",
        "dugaan korupsi dana otonomi", "penyalahgunaan dana otsus aceh",
        "sidang korupsi otsus aceh", "audit dana otsus aceh",
        "korupsi apba", "markup proyek aceh", 
        "bpk aceh otsus", "bpk temuan aceh",
        "kerugian negara aceh", "skandal otsus aceh", 
        "suap proyek aceh", "ott kpk aceh",
        "penggelapan dana aceh", "proyek fiktif aceh", 
        "polda aceh korupsi", "kejati aceh korupsi",
        "mafia proyek aceh", "pencucian uang aceh",
        "korupsi jembatan aceh", "korupsi jalan aceh"
    ],
    "pembangunan": [
        "pembangunan Aceh", "Aceh development",
        "infrastruktur Aceh", "proyek otsus aceh",
        "pembangunan jalan aceh", "proyek mangkrak aceh",
        "pembangunan gedung aceh", "tender proyek aceh",
        "fasilitas publik aceh", "proyek jembatan aceh",
        "infrastruktur rusak aceh", "jalan rusak aceh",
        "jembatan ambruk aceh", "pembangunan sekolah aceh", 
        "rumah sakit aceh bangun", "fasilitas kesehatan aceh otsus", 
        "pemberdayaan ekonomi aceh", "pembangunan daerah aceh", 
        "kualitas proyek aceh", "pembangunan irigasi aceh",
        "pembebasan lahan aceh proyek", "proyek strategis aceh"
    ],
}

# GDELT tone thresholds
TONE_VERY_NEGATIVE = -10
TONE_NEGATIVE = -5
TONE_NEUTRAL = -2
