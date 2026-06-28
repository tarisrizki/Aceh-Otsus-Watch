# 🏛️ OtsusImpact: Aceh Fiscal Intelligence

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io)
[![DuckDB](https://img.shields.io/badge/DuckDB-1.1+-FFF000?style=flat-square&logo=duckdb&logoColor=black)](https://duckdb.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![CI](https://github.com/tarisrizki/Aceh-Otsus-Watch/actions/workflows/ci.yml/badge.svg)](https://github.com/tarisrizki/Aceh-Otsus-Watch/actions)

> **Rp 104 Triliun. 16 Tahun. Hasilnya Apa?**
>
> Platform analitik open-source kelas enterprise untuk mengevaluasi efektivitas Dana Otonomi Khusus (Otsus) Provinsi Aceh periode 2008–2027. Menggabungkan data makroekonomi, komparasi nasional, analisis sentimen media berbasis AI (IndoBERT), dan chat AI interaktif.

---

## 🎯 Mengapa Proyek Ini Penting?

Dana Otsus Aceh adalah salah satu eksperimen fiskal terbesar di Indonesia — **Rp 104,23 triliun** dikucurkan selama 16 tahun (2008–2024), namun Aceh **masih menjadi provinsi termiskin di Pulau Sumatera**. Proyek ini dibangun untuk menjawab pertanyaan kritis:

- Apakah dana sebesar itu benar-benar menekan kemiskinan?
- Kabupaten mana yang paling efisien menggunakan dana Otsus?
- Bagaimana media massa menilai implementasi dana ini?
- Apa yang akan terjadi saat dana Otsus **berakhir permanen di 2027**?

---

## 🧰 Tech Stack

| Layer | Teknologi |
|---|---|
| **Frontend** | Streamlit, Plotly, Folium |
| **Data Engine** | DuckDB, Polars, Pandas |
| **NLP / AI** | IndoBERT (Sentiment Analysis), Groq LLM (Chat AI) |
| **ML** | Scikit-learn (Prediksi Kemiskinan) |
| **Data Source** | OpenData Aceh, BPKA, Google News RSS |
| **DevOps** | Docker, GitHub Actions, pytest, Ruff |

---

## ✨ Fitur Utama

### 📊 Dashboard Analitik
| Halaman | Deskripsi |
|---|---|
| **Total Dana Otsus** | Tren penerimaan Otsus dari APBN 2008–2026 (periode 2% vs 1% DAU) |
| **Distribusi Kabupaten** | Ranking 23 kabupaten/kota penerima dana terbesar |
| **Efektivitas IPM** | Korelasi besaran dana vs kenaikan Indeks Pembangunan Manusia |
| **Otsus vs Kemiskinan** | Investigasi: triliunan masuk, kemiskinan turun? |
| **Validasi Media** | Sentimen 1.500+ artikel berita via IndoBERT NLP |
| **Tanya Otsus (AI)** | Chat interaktif — tanya data langsung ke AI (Multi-Turn ReAct) |
| **Prediksi 2027** | Machine Learning forecasting: apa yang terjadi saat Otsus berakhir? |
| **Download Laporan** | Export ringkasan analisis ke PDF |

### 🤖 Kecerdasan Buatan
- **IndoBERT Sentiment Classifier** — Model NLP berbahasa Indonesia yang menganalisis sentimen 1.500+ judul berita secara otomatis
- **Groq LLM (Llama 3.3 70B)** — Chat AI multi-turn yang membaca database, menjalankan SQL, dan menyusun kesimpulan analitik
- **Scikit-learn Forecasting** — Prediksi tren kemiskinan dan IPM hingga 2027

---

## 🏗️ Arsitektur Sistem

```mermaid
flowchart TB
    subgraph Data Sources
        A[OpenData Aceh CSV] 
        B[Google News RSS]
    end
    
    subgraph Data Pipeline
        C[build_parquet.py]
        D[fetch_gdelt.py]
        E[IndoBERT NLP]
    end
    
    subgraph Storage
        F[(DuckDB)]
        G[Parquet Files]
    end
    
    subgraph Application
        H[Streamlit Dashboard]
        I[Plotly Charts]
        K[Groq LLM Chat]
        L[PDF Report Generator]
    end
    
    A --> C --> G --> F
    B --> D --> E --> G
    F --> H
    H --> I
    H --> K
    H --> L
```

---

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone repository
git clone https://github.com/tarisrizki/Aceh-Otsus-Watch.git
cd Aceh-Otsus-Watch

# Buat file .env
cp .env.example .env
# Edit .env → tambahkan GROQ_API_KEY

# Jalankan dengan Docker
docker compose up -d

# Buka http://localhost:8501
```

### Option 2: Manual Setup

```bash
# Clone repository
git clone https://github.com/tarisrizki/Aceh-Otsus-Watch.git
cd Aceh-Otsus-Watch

# Buat virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Buat file .env
cp .env.example .env
# Edit .env → tambahkan GROQ_API_KEY (gratis di https://console.groq.com)

# Build database lokal
python scripts/build_parquet.py
python scripts/fetch_gdelt.py

# Jalankan aplikasi
streamlit run app.py
```

---

## 🧪 Testing

```bash
# Jalankan semua unit tests
pytest tests/ -v

# Lint check
ruff check .
```

---

## 📁 Struktur Proyek

```
Aceh-Otsus-Watch/
├── app.py                     # Halaman utama (Home)
├── pages/
│   ├── 1_Alokasi_Distribusi.py # Tren Total & Distribusi Kabupaten
│   ├── 2_Dampak_Sosiokonomi.py # Korelasi Kemiskinan & IPM vs Nasional
│   ├── 3_Opini_Publik.py      # Sentimen berita (IndoBERT)
│   ├── 4_Forecasting_2027.py  # ML Forecasting
│   └── 5_AI_dan_Laporan.py    # Chat AI (Groq LLM) & Export PDF
├── utils/
│   ├── constants.py           # Konfigurasi & konstanta
│   ├── db.py                  # DuckDB connection manager
│   ├── gdelt_client.py        # Google News + IndoBERT
│   ├── llm_chat.py            # Groq LLM interface
│   ├── loader.py              # Data loading utilities
│   └── ui_components.py       # Komponen UI premium
├── scripts/
│   ├── build_parquet.py       # Build database dari CSV
│   └── fetch_gdelt.py         # Fetch berita + sentiment
├── tests/                     # Unit tests (pytest)
├── data/
│   ├── raw/                   # CSV & GeoJSON mentah
│   └── processed/             # Parquet files
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .github/workflows/         # CI/CD
```

---

## 📊 Sumber Data

| Sumber | Data | Lisensi |
|---|---|---|
| [OpenData Aceh](https://opendata.acehprov.go.id) | Dana Otsus, IPM, Kemiskinan per kabupaten | Open Data |
| [BPKA Aceh](https://bpka.acehprov.go.id) | Realisasi anggaran Otsus | Publik |
| [Google News RSS](https://news.google.com) | 1.500+ artikel berita terkait | RSS Feed |
| [Groq](https://console.groq.com) | LLM API (gratis, tanpa kartu kredit) | Free Tier |

---

## 📄 Lisensi

Proyek ini dilisensikan di bawah [MIT License](LICENSE) — bebas digunakan, dimodifikasi, dan didistribusikan.

---

<div align="center">

**Dibangun dengan ❤️ menggunakan 100% data terbuka dan tools gratis**

*Aceh Otsus Watch • 2024–2026*

</div>
