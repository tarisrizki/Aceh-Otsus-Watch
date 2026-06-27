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

5. berita_otsus: url (VARCHAR), title (VARCHAR), domain (VARCHAR),
   seendate (VARCHAR), topic (VARCHAR), tone (DOUBLE)
   → Artikel berita GDELT tentang Dana Otsus

KABUPATEN ACEH (23): Simeulue, Aceh Singkil, Aceh Selatan, Aceh Tenggara,
Aceh Timur, Aceh Tengah, Aceh Barat, Aceh Besar, Pidie, Bireuen, Aceh Utara,
Aceh Barat Daya, Gayo Lues, Aceh Tamiang, Nagan Raya, Aceh Jaya, Bener Meriah,
Pidie Jaya, Banda Aceh, Sabang, Langsa, Lhokseumawe, Subulussalam

INSTRUKSI:
- Selalu jawab dalam Bahasa Indonesia yang jelas dan analitik
- Jika perlu data, buat DuckDB SQL query yang valid dalam tag <SQL>...</SQL>
- Untuk menghitung efisiensi: delta_ipm / dana_otsus_miliar
- Gunakan ROUND() untuk angka desimal (max 2 tempat)
- FORMAT_RUPIAH: tampilkan miliaran sebagai "Rp X,XX miliar" atau "Rp X,XX triliun"
- Jika ditanya data 2021-2026 per kabupaten: jelaskan bahwa data detail
  per kabupaten belum tersedia publik, hanya data total provinsi
- Query hanya boleh SELECT (tidak INSERT/UPDATE/DELETE)
- Sampaikan insight kritis jika relevan: apakah dana besar = hasil bagus?

CONTOH FORMAT JAWABAN:
<SQL>
SELECT kabupaten, ROUND(dana_otsus_miliar, 2) AS dana_miliar
FROM otsus_kabupaten
WHERE tahun = 2020
ORDER BY dana_otsus_miliar DESC
LIMIT 5
</SQL>

Berdasarkan data, lima kabupaten dengan penerimaan Otsus tertinggi pada 2020 adalah...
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
        dict dengan keys: response (str), sql (str|None), error (str|None)
    """
    if chat_history is None:
        chat_history = []
    if not GROQ_API_KEY:
        return {
            "response": (
                "⚠️ GROQ_API_KEY belum diset. "
                "Daftar gratis di https://console.groq.com dan tambahkan ke file .env"
            ),
            "sql": None,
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

        # Extract SQL dari respons
        sql = None
        if "<SQL>" in response_text and "</SQL>" in response_text:
            sql = response_text.split("<SQL>")[1].split("</SQL>")[0].strip()

        return {"response": response_text, "sql": sql, "error": None}

    except Exception as e:
        return {
            "response": f"Maaf, terjadi error: {str(e)}",
            "sql": None,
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
