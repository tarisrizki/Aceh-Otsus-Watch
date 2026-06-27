"""Halaman 6: Tanya Otsus — Chat with AI (Groq LLM)"""
import streamlit as st
from utils.llm_chat import chat_with_data, is_groq_configured
from utils.ui_components import PREMIUM_CSS, page_header
from utils.loader import tampilkan_catatan_sumber

st.set_page_config(page_title="Tanya Otsus | Aceh Otsus Watch", page_icon="🤖", layout="wide")
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
st.markdown(page_header("Tanya Otsus (AI)", "Chat dengan AI asisten yang terhubung ke database Dana Otsus Aceh", "🤖"), unsafe_allow_html=True)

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

# ── Check Groq Config ────────────────────────────────────────────────────────
if not is_groq_configured():
    st.markdown("""
    <div class="glass-card" style="text-align:center; padding:2rem;">
        <div style="font-size:2.5rem; margin-bottom:1rem;">🔑</div>
        <div style="font-size:1.1rem; font-weight:600; color:#fff; margin-bottom:0.5rem;">Groq API Key Diperlukan</div>
        <div style="color:rgba(255,255,255,0.5); font-size:0.9rem; line-height:1.6; max-width:500px; margin:0 auto;">
            Untuk menggunakan fitur Tanya Otsus, Anda memerlukan API key dari Groq.<br>
            Daftar gratis (tanpa kartu kredit) di
            <a href="https://console.groq.com" style="color:#7b2ff7;">console.groq.com</a><br><br>
            Kemudian tambahkan ke file <code>.env</code>:<br>
            <code>GROQ_API_KEY=gsk_...</code>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Chat Interface ───────────────────────────────────────────────────────────
st.markdown("""
<div class="glass-card" style="padding:1rem;">
    <div style="color:rgba(255,255,255,0.7); font-size:0.85rem; line-height:1.6;">
        💡 <strong>Contoh pertanyaan untuk AI:</strong><br>
        • "Kabupaten mana yang paling efisien menggunakan dana otsus?"<br>
        • "Berapa total dana otsus yang diterima Bireuen sejak 2008?"<br>
        • "Bandingkan IPM Aceh Utara sebelum dan sesudah menerima dana otsus besar"<br>
        • "Apakah ada korelasi antara dana otsus dan penurunan kemiskinan?"<br>
        • "Tahun berapa dana otsus Aceh paling besar?"
    </div>
</div>
""", unsafe_allow_html=True)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display existing messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Tanya seputar Dana Otsus Aceh..."):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Menganalisis data..."):
            try:
                # chat_history dikirimkan tanpa prompt terbaru karena prompt sudah ditambahkan ke messages
                history_for_llm = st.session_state.messages[:-1]
                result = chat_with_data(prompt, history_for_llm)
                response_text = result["response"]
                
                st.markdown(response_text)
                
                if result.get("sql"):
                    with st.expander("Tampilkan Query SQL"):
                        st.code(result["sql"], language="sql")
                    
                    from utils.llm_chat import execute_llm_sql
                    df_result = execute_llm_sql(result["sql"])
                    if df_result is not None and not df_result.is_empty():
                        st.dataframe(df_result.to_pandas(), use_container_width=True)
                    else:
                        st.info("Query berhasil dijalankan, namun tidak ada data yang ditemukan.")
                        
                st.session_state.messages.append({"role": "assistant", "content": response_text})
            except Exception as e:
                error_msg = f"Maaf, terjadi error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Clear button
if st.session_state.messages:
    if st.sidebar.button("🗑️ Hapus Riwayat Chat"):
        st.session_state.messages = []
        st.rerun()

st.markdown("<br><br>", unsafe_allow_html=True)
tampilkan_catatan_sumber()
