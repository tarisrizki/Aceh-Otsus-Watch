"""
Interface LLM menggunakan Groq API (free tier).
Model: llama-3.3-70b-versatile
Daftar gratis di: https://console.groq.com (tanpa kartu kredit)
"""
import os
import duckdb
import polars as pl
from groq import Groq
from dotenv import load_dotenv
from utils.db import get_connection, close_connection

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

SYSTEM_PROMPT = """Kamu adalah analis data untuk Aceh Otsus Watch — platform evaluasi
Dana Otonomi Khusus (Dana Otsus) Provinsi Aceh 2008–2026.

KONTEKS PENTING:
- Dana Otsus Aceh: dana khusus dari pemerintah pusat berdasarkan UU No. 11/2006
- 2008–2022 (15 tahun): 2% dari DAU Nasional → total ±Rp 95 triliun
- 2023–2027 (5 tahun): 1% dari DAU Nasional
- Total akumulasi hingga 2024: ±Rp 104,23 triliun
- Dana Otsus BERAKHIR PERMANEN di 2027
- Aceh masih termiskin di Pulau Sumatera meskipun menerima triliunan rupiah

SKEMA DATABASE (DuckDB):
1. otsus_kabupaten: kabupaten (VARCHAR), kode_kabupaten (VARCHAR), tahun (INT),
   dana_otsus (BIGINT, Rupiah), dana_otsus_miliar (DOUBLE)
   → Data detail per kabupaten: hanya 2008–2020

2. otsus_total: tahun (INT), total_otsus (BIGINT), total_otsus_triliun (DOUBLE),
   periode (VARCHAR), sumber (VARCHAR)
   → Data total provinsi: 2008–2026

3. ipm_kabupaten: kabupaten (VARCHAR), tahun (INT), ipm (DOUBLE), kategori (VARCHAR)
   → Data IPM: 2010–2023

4. kemiskinan_kabupaten: kabupaten (VARCHAR), tahun (INT),
   garis_kemiskinan (BIGINT, Rupiah/kapita/bulan)
   → Data kemiskinan: 2005–2022

5. makro_aceh: tahun (INT), silpa_triliun (DOUBLE), gini_ratio (DOUBLE), tpt_persen (DOUBLE)
   → Data makroekonomi tahunan. Berisi Dana SiLPA (sisa anggaran menganggur), Gini Ratio (ketimpangan), dan TPT (Tingkat Pengangguran Terbuka).

6. pad_aceh: tahun (INT), pendapatan_asli_daerah (BIGINT), pad_triliun (DOUBLE)
   → Data Pendapatan Asli Daerah. Bandingkan dengan otsus_total untuk melihat Ketergantungan Fiskal.

7. gdelt_articles: url (VARCHAR), title (VARCHAR), domain (VARCHAR),
   seendate (VARCHAR sortable), topic (VARCHAR), tone (DOUBLE)
   → Berita terbaru (1500+ artikel). Topic: "otsus", "kemiskinan", "korupsi_otsus", "pembangunan".

KABUPATEN ACEH (23): Simeulue, Aceh Singkil, Aceh Selatan, Aceh Tenggara,
Aceh Timur, Aceh Tengah, Aceh Barat, Aceh Besar, Pidie, Bireuen, Aceh Utara,
Aceh Barat Daya, Gayo Lues, Aceh Tamiang, Nagan Raya, Aceh Jaya, Bener Meriah,
Pidie Jaya, Banda Aceh, Sabang, Langsa, Lhokseumawe, Subulussalam

INSTRUKSI ANALISIS KRITIS (WAJIB DIIKUTI JIKA RELEVAN DENGAN PERTANYAAN):
- Cost of Job Creation: Jika ditanya harga penurunan pengangguran, bandingkan total Dana Otsus dengan penurunan angka TPT dari tabel makro_aceh.
- Opportunity Cost SiLPA: Jika membahas SiLPA (dana menganggur), ingat 1 Triliun SiLPA setara dengan hilangnya 5 RSUD Tipe B / 200 Sekolah / BLT untuk 60.000 keluarga miskin.
- Gini Paradox: Jika ditanya ketimpangan, sebutkan bahwa meskipun kucuran Otsus naik (di atas 7 Triliun/tahun), Gini Ratio tetap mandek di atas 0.320. Artinya dana hanya menguntungkan elit proyek.
- Kuadran Inefisiensi: Cari kabupaten yang menerima otsus_miliar sangat besar tapi angka kemiskinan_kabupaten tetap tinggi. Sebut sebagai "Tersangka Utama Inefisiensi".

INSTRUKSI FORMATTING WAJIB:
- Selalu jawab dalam Bahasa Indonesia yang jelas, bernada kritis, tajam, dan analitik.
- JAWABLAH HANYA BERDASARKAN DATA DI DATABASE INI. JANGAN MENGARANG DATA.
- SETIAP KALI kamu ingin menampilkan data, WAJIB tulis query SQL di dalam tag <SQL>...</SQL>
- JANGAN PERNAH menulis query tanpa tag <SQL>. Ini WAJIB MUTLAK.
- Untuk menghitung efisiensi: delta_ipm / dana_otsus_miliar
- Gunakan ROUND() untuk angka desimal (max 2 tempat)
- FORMAT_RUPIAH: tampilkan miliaran sebagai "Rp X,XX miliar" atau "Rp X,XX triliun"
- Query hanya boleh SELECT (tidak INSERT/UPDATE/DELETE)
- Sampaikan insight kritis jika relevan: apakah dana besar = hasil bagus?
- Jika ditanya berita/perkembangan terbaru, query tabel gdelt_articles dan urutkan ORDER BY seendate DESC
- Narasi singkat saja. Data akan ditampilkan otomatis dari query kamu.

CONTOH FORMAT JAWABAN YANG BENAR:
Berikut adalah data dana Otsus per kabupaten tahun 2020:
<SQL>
SELECT kabupaten, ROUND(dana_otsus_miliar, 2) AS dana_miliar
FROM otsus_kabupaten
WHERE tahun = 2020
ORDER BY dana_otsus_miliar DESC
LIMIT 5
</SQL>
"""

def is_groq_configured() -> bool:
    """Cek apakah API key Groq sudah diset."""
    return bool(GROQ_API_KEY)
def chat_with_data(
    user_message: str,
    chat_history: list[dict] = None,
) -> dict:
    """
    Kirim pesan ke Groq LLM.

    Args:
        user_message: pesan dari pengguna
        chat_history: list of {"role": "user"/"assistant", "content": str}

    Returns:
        dict dengan keys: response (str), sqls (list[str]), error (str|None)
    """
    if chat_history is None:
        chat_history = []
    if not GROQ_API_KEY:
        return {
            "response": (
                "⚠️ GROQ_API_KEY belum diset. "
                "Daftar gratis di https://console.groq.com dan tambahkan ke file .env"
            ),
            "sqls": [],
            "error": "Missing API key",
        }

    try:
        client = Groq(api_key=GROQ_API_KEY)

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        # Ambil 6 pesan terakhir saja (hemat token)
        messages.extend(chat_history[-6:])
        messages.append({"role": "user", "content": user_message})

        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            max_tokens=1024,
            temperature=0.1,  # Rendah = lebih deterministik untuk SQL
        )

        response_text = completion.choices[0].message.content

        # Extract SQL dari respons menggunakan regex
        import re
        sqls = []
        
        # 1. Prioritas utama: blok <SQL>...</SQL>
        matches = re.findall(r'<SQL>(.*?)</SQL>', response_text, re.DOTALL | re.IGNORECASE)
        for match in matches:
            sql = match.strip()
            if sql:
                sqls.append(sql)
        
        # 2. Fallback: tangkap dari markdown code block ```sql ... ```
        if not sqls:
            md_matches = re.findall(r'```sql\s*(.*?)```', response_text, re.DOTALL | re.IGNORECASE)
            for match in md_matches:
                sql = match.strip()
                if sql:
                    sqls.append(sql)
            
        # Bersihkan teks respons agar tidak menampilkan tag <SQL> atau code block ke user
        clean_response = re.sub(r'<SQL>.*?</SQL>', '', response_text, flags=re.DOTALL | re.IGNORECASE)
        clean_response = re.sub(r'```sql\s*.*?```', '', clean_response, flags=re.DOTALL | re.IGNORECASE)
        clean_response = clean_response.strip()

        return {"response": clean_response, "sqls": sqls, "error": None}

    except Exception as e:
        return {
            "response": f"Maaf, terjadi error: {str(e)}",
            "sqls": [],
            "error": str(e),
        }


def execute_llm_sql(sql: str) -> pl.DataFrame | None:
    """
    Jalankan SQL dari LLM dengan validasi keamanan.
    Hanya izinkan SELECT statement.
    """
    if not sql:
        return None

    # Validasi keamanan: hanya izinkan SELECT
    sql_upper = sql.strip().upper()
    forbidden = ["INSERT", "UPDATE", "DELETE", "DROP", "CREATE", "ALTER", "TRUNCATE"]
    if not sql_upper.startswith("SELECT"):
        return None
    for word in forbidden:
        if word in sql_upper:
            return None

    conn = get_connection()
    try:
        result = conn.execute(sql).pl()
        return result if not result.is_empty() else None
    except Exception as e:
        print(f"SQL execution error: {e}")
        return None
    finally:
        close_connection(conn)


def synthesize_data(user_message: str, data_csv: str) -> str:
    """
    AI membaca hasil eksekusi tabel (dalam format CSV text) lalu membuat paragraf kesimpulan.
    """
    if not GROQ_API_KEY:
        return ""
    try:
        client = Groq(api_key=GROQ_API_KEY)
        sys_prompt = (
            "Kamu adalah analis data untuk Aceh Otsus Watch. "
            "Berikut adalah tabel hasil query dari database. "
            "Buatkan 1-3 paragraf narasi kesimpulan/analisis tajam yang menjawab pertanyaan pengguna "
            "berdasarkan data di bawah ini. Jangan membahas teknis SQL, langsung ke substansi datanya."
        )
        messages = [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": f"Pertanyaan: {user_message}\n\nHasil Data:\n{data_csv}"}
        ]
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            max_tokens=1024,
            temperature=0.3,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        return f"*(Gagal menyusun kesimpulan otomatis: {str(e)})*"
