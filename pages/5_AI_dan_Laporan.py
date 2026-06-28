"""Halaman 5: AI & Laporan PDF"""
import streamlit as st
import io
from datetime import datetime
from fpdf import FPDF
import polars as pl
from utils.llm_chat import chat_with_data, is_groq_configured
from utils.loader import (
    load_otsus_kabupaten, load_otsus_total,
    load_ipm_kabupaten, load_kemiskinan_kabupaten,
    tampilkan_catatan_sumber
)
from utils.ui_components import PREMIUM_CSS, page_header

st.set_page_config(page_title="AI & Laporan | OtsusImpact", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("AI Assistant & Laporan Eksekutif", "Tanya data langsung kepada Groq LLM atau unduh laporan analisis PDF"), unsafe_allow_html=True)

# Extra chat styling
st.markdown("""
<style>
.stChatMessage {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: 12px !important;
    margin-bottom: 0.5rem !important;
}
.stTextInput > div > div > input,
.stChatInputContainer textarea {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 12px !important;
    color: #fff !important;
}
</style>
""", unsafe_allow_html=True)

tab_ai, tab_pdf = st.tabs(["💬 Tanya Otsus (AI Chat)", "📄 Download Laporan Eksekutif"])

# =============================================================================
# TAB 1: AI Chat
# =============================================================================
with tab_ai:
    if not is_groq_configured():
        st.markdown("""
        <div class="glass-card" style="text-align:center; padding:2rem;">
            <div style="font-size:2.5rem; margin-bottom:1rem;">🔑</div>
            <div style="font-size:1.1rem; font-weight:600; color:#fff; margin-bottom:0.5rem;">Groq API Key Diperlukan</div>
            <div style="color:rgba(255,255,255,0.5); font-size:0.9rem; line-height:1.6; max-width:500px; margin:0 auto;">
                Untuk menggunakan fitur Tanya Otsus, Anda memerlukan API key dari Groq.<br>
                Tambahkan ke file <code>.env</code>:<br>
                <code>GROQ_API_KEY=gsk_...</code>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display existing messages
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Chat input
        if prompt := st.chat_input("Tanya seputar Dana Otsus Aceh..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Menganalisis data..."):
                    try:
                        history_for_llm = st.session_state.messages[:-1]
                        result = chat_with_data(prompt, history_for_llm)
                        
                        response_text = result["response"]
                        st.markdown(response_text)
                        
                        sqls = result.get("sqls", [])
                        all_data_for_ai = []
                        if sqls:
                            from utils.llm_chat import execute_llm_sql
                            for i, sql_query in enumerate(sqls):
                                df_result = execute_llm_sql(sql_query)
                                if df_result is not None and not df_result.is_empty():
                                    df_pd = df_result.to_pandas()
                                    st.dataframe(df_pd, width="stretch")
                                    all_data_for_ai.append(df_pd.head(20).to_csv(index=False))
                        
                        if all_data_for_ai:
                            with st.spinner("Menyusun kesimpulan dari data..."):
                                from utils.llm_chat import synthesize_data
                                combined_data = "\n\n".join(all_data_for_ai)
                                synthesis_text = synthesize_data(prompt, combined_data)
                                st.markdown("---")
                                st.markdown(f"**Kesimpulan Analisis Data:**\n\n{synthesis_text}")
                                response_text += f"\n\n---\n**Kesimpulan Analisis Data:**\n\n{synthesis_text}"
                                
                        st.session_state.messages.append({"role": "assistant", "content": response_text})
                    except Exception as e:
                        error_msg = f"Maaf, terjadi error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append({"role": "assistant", "content": error_msg})

        if st.session_state.messages:
            if st.button("🗑️ Hapus Riwayat Chat"):
                st.session_state.messages = []
                st.rerun()

# =============================================================================
# TAB 2: PDF Export
# =============================================================================
with tab_pdf:
    class LaporanPDF(FPDF):
        def header(self):
            self.set_font("Helvetica", "B", 14)
            self.cell(0, 10, "OtsusImpact - Laporan Analisis Fiscal", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_font("Helvetica", "", 9)
            self.set_text_color(128, 128, 128)
            self.cell(0, 6, f"Digenerate: {datetime.now().strftime('%d %B %Y, %H:%M WIB')}", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_text_color(0, 0, 0)
            self.ln(5)
            self.set_draw_color(10, 132, 255)
            self.set_line_width(0.5)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(5)

        def footer(self):
            self.set_y(-15)
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, f"Halaman {self.page_no()}/{{nb}} | OtsusImpact | Data: OpenData Aceh", align="C")

        def sanitize_text(self, text):
            if not isinstance(text, str): return text
            return text.replace("–", "-").replace("—", "-").replace("’", "'").replace("“", '"').replace("”", '"')

        def section_title(self, title):
            self.set_font("Helvetica", "B", 12)
            self.set_text_color(10, 50, 120)
            self.cell(0, 10, self.sanitize_text(title), new_x="LMARGIN", new_y="NEXT")
            self.set_text_color(0, 0, 0)

        def body_text(self, text):
            self.set_font("Helvetica", "", 10)
            self.multi_cell(0, 6, self.sanitize_text(text))
            self.ln(3)

        def add_table(self, headers, data, col_widths=None):
            if col_widths is None: col_widths = [190 / len(headers)] * len(headers)
            self.set_font("Helvetica", "B", 9)
            self.set_fill_color(10, 50, 120)
            self.set_text_color(255, 255, 255)
            for i, header in enumerate(headers):
                self.cell(col_widths[i], 8, self.sanitize_text(header), border=1, fill=True, align="C")
            self.ln()
            self.set_font("Helvetica", "", 9)
            self.set_text_color(0, 0, 0)
            for row_idx, row in enumerate(data):
                self.set_fill_color(240, 245, 255) if row_idx % 2 == 0 else self.set_fill_color(255, 255, 255)
                for i, val in enumerate(row):
                    self.cell(col_widths[i], 7, self.sanitize_text(str(val)), border=1, fill=True, align="C")
                self.ln()
            self.ln(5)

    def generate_pdf():
        pdf = LaporanPDF()
        pdf.alias_nb_pages()
        pdf.add_page()
        pdf.section_title("1. Ringkasan Eksekutif")
        pdf.body_text("Dana Otonomi Khusus (Otsus) Aceh adalah dana transfer dari pemerintah pusat berdasarkan UU No. 11/2006. Sejak 2008 hingga 2024, total akumulasi dana yang telah dikucurkan mencapai Rp 104,23 triliun. Dana ini akan berakhir secara permanen pada tahun 2027.\n\nMeskipun menerima triliunan rupiah, Aceh masih menjadi salah satu provinsi termiskin di Pulau Sumatera.")
        
        df_total = load_otsus_total()
        if not df_total.is_empty():
            pdf.section_title("2. Tren Penerimaan Dana Otsus")
            data_rows = [[str(row["tahun"]), f"Rp {row.get('total_otsus_triliun', 0):.2f} T", row.get("periode", "-")] for row in df_total.sort("tahun").iter_rows(named=True)]
            pdf.add_table(["Tahun", "Total Dana Otsus", "Periode"], data_rows[-10:], col_widths=[30, 80, 80])

        df_kab = load_otsus_kabupaten()
        if not df_kab.is_empty():
            pdf.section_title("3. Top 5 Kabupaten Penerima Dana Otsus Terbesar")
            max_year = df_kab["tahun"].max()
            top5 = df_kab.filter(pl.col("tahun") == max_year).sort("dana_otsus_miliar", descending=True).head(5)
            data_rows = [[str(i), row["kabupaten"], f"Rp {row['dana_otsus_miliar']:,.2f} M"] for i, row in enumerate(top5.iter_rows(named=True), 1)]
            pdf.add_table(["No", "Kabupaten", f"Dana Otsus {max_year} (Miliar)"], data_rows, col_widths=[15, 100, 75])
            
        pdf.add_page()
        pdf.section_title("4. Kesimpulan & Rekomendasi")
        pdf.body_text("1. Transparansi dan akuntabilitas penggunaan dana perlu ditingkatkan.\n2. Pemerintah daerah perlu mempersiapkan sumber pendanaan alternatif (PAD) menjelang berakhirnya Otsus di 2027.")
        return pdf.output()

    st.markdown("""
    <div class="glass-card" style="text-align:center; padding:2rem;">
        <div style="font-size:3rem; margin-bottom:1rem;">📄</div>
        <div style="font-size:1.2rem; font-weight:600; color:#fff; margin-bottom:0.5rem;">Laporan Analisis Eksekutif PDF</div>
        <div style="color:rgba(255,255,255,0.5); font-size:0.9rem;">Generate laporan ringkasan OtsusImpact otomatis dari database.</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("📥 Generate & Download Laporan PDF", use_container_width=True, type="primary"):
            with st.spinner("Menyusun laporan PDF..."):
                pdf_bytes = bytes(generate_pdf())
                st.download_button(
                    label="📄 Download Laporan PDF",
                    data=pdf_bytes,
                    file_name=f"Laporan_OtsusImpact_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                st.success("Laporan berhasil digenerate! Klik tombol di atas untuk mengunduh.")

st.markdown("<br><br>", unsafe_allow_html=True)
tampilkan_catatan_sumber()
