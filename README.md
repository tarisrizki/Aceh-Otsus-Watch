# 🏛️ Aceh Otsus Watch
**Rp104 Triliun. 16 Tahun. Hasilnya Apa?**

Platform open-source untuk mengevaluasi efektivitas Dana Otonomi Khusus Aceh (2008–2026).
Dibangun dengan Python, Streamlit, DuckDB, dan Polars.

## 🚀 Fitur Utama
1. **Total Dana Otsus**: Tren penerimaan otsus dari APBN (2008-2026).
2. **Distribusi Kabupaten**: Pemetaan kabupaten penerima otsus terbesar.
3. **Efektivitas IPM**: Analisis korelasi besaran dana vs kenaikan Indeks Pembangunan Manusia.
4. **Otsus vs Kemiskinan**: Investigasi tren kemiskinan di tengah kucuran Rp104 Triliun.
5. **Validasi Media**: Sentimen berita GDELT terkait otsus.
6. **Tanya Otsus (AI)**: Chat dengan AI yang terhubung ke database.

## 🛠️ Cara Menjalankan

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set API Key di `.env`:
   ```env
   GROQ_API_KEY=your_key_here
   ```
3. Build database lokal:
   ```bash
   python scripts/build_parquet.py
   python scripts/fetch_gdelt.py
   ```
4. Jalankan aplikasi:
   ```bash
   streamlit run app.py
   ```

## 📊 Sumber Data
- OpenData Aceh (opendata.acehprov.go.id)
- BPKA Aceh
- APBN Kemenkeu
- GDELT Project (gdeltproject.org)
