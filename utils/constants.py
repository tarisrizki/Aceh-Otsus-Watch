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
    2008: 2_118_010_000_000,
    2009: 2_118_010_000_000,
    2010: 2_236_970_000_000,
    2011: 2_309_880_000_000,
    2012: 2_706_390_000_000,
    2013: 3_285_770_000_000,
    2014: 2_974_350_000_000,
    2015: 3_011_340_000_000,
    2016: 2_958_800_000_000,
    2017: 3_388_910_000_000,
    2018: 2_811_930_000_000,
    2019: 2_620_420_000_000,
    2020: 2_780_220_000_000,
    # Sumber: Kemenkeu APBN + BPKA Aceh (berita resmi)
    2021: 4_506_000_000_000,
    2022: 7_560_000_000_000,  # Terakhir di periode 2% DAU
    2023: 3_900_000_000_000,  # Turun ke 1% DAU
    2024: 3_300_000_000_000,
    2025: 4_300_000_000_000,
    2026: 4_000_000_000_000,  # Alokasi RAPBN 2026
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
        "Aceh special autonomy fund", "DOKA Aceh"
    ],
    "kemiskinan": [
        "Aceh poverty", "kemiskinan Aceh", "Aceh poor"
    ],
    "korupsi_otsus": [
        "korupsi otsus Aceh", "Aceh corruption otonomi",
        "penyelewengan dana Aceh"
    ],
    "pembangunan": [
        "pembangunan Aceh", "Aceh development",
        "infrastruktur Aceh"
    ],
}

# GDELT tone thresholds
TONE_VERY_NEGATIVE = -10
TONE_NEGATIVE = -5
TONE_NEUTRAL = -2
