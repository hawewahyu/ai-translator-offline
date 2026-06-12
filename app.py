import streamlit as st
from translator_engine import OfflineTranslatorEngine

st.set_page_config(page_title="AI Translator Offline", layout="wide")

@st.cache_resource
def get_engine():
    return OfflineTranslatorEngine()

engine = get_engine()

if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""
if "input_text" not in st.session_state:
    st.session_state.input_text = ""

st.title("🤖 AI Translator & Writer - 100% Offline")

# Sidebar
st.sidebar.header("⚙️ Pengaturan Glosarium")
st.sidebar.caption("Ganti frasa/kata dari hasil AI.")
with st.sidebar.form("add_glossary_form", clear_on_submit=True):
    ind_word = st.text_input("Kata/Frasa asal (misal: please help me):")
    eng_word = st.text_input("Ubah menjadi (misal: kindly need your help):")
    if st.form_submit_button("Simpan Aturan") and ind_word and eng_word:
        engine.add_glossary_rule(ind_word, eng_word)
        st.sidebar.success(f"Disimpan: '{ind_word}' -> '{eng_word}'")
        if st.session_state.translated_text:
            st.session_state.translated_text = engine.apply_glossary(st.session_state.translated_text)

# Area Utama
col1, col2 = st.columns(2)
with col1:
    st.subheader("Bahasa Indonesia")
    st.session_state.input_text = st.text_area("Ketik teks...", value=st.session_state.input_text, height=220)
    trigger = st.button("Terjemahkan ➔", type="primary")

with col2:
    st.subheader("Inggris (English)")
    if trigger and st.session_state.input_text:
        with st.spinner("Menerjemahkan dengan AI..."):
            st.session_state.translated_text = engine.translate(st.session_state.input_text)
    st.text_area("Hasil:", value=st.session_state.translated_text, height=220)

st.divider()

# Fitur Tambahan
t1, t2 = st.tabs(["✨ AI Write (Grammar & Parafrasa)", "📖 Kamus Offline"])

with t1:
    st.write("Perbaiki tata bahasa atau ubah gaya penulisan ala QuillBot.")
    text_to_edit = st.text_area("Teks Inggris untuk diubah:", value=st.session_state.translated_text, height=100)
    
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
    
    with col_btn1:
        if st.button("Perbaiki Grammar"):
            if text_to_edit:
                with st.spinner("Menganalisis grammar..."):
                    st.info(f"**Hasil Grammar:** {engine.correct_grammar(text_to_edit)}")
    
    with col_btn2:
        style_choice = st.radio("Pilih Gaya Bahasa:", ["Normal", "Profesional"], horizontal=True)
    
    with col_btn3:
        if st.button(f"Parafrasa ({style_choice})"):
            if text_to_edit:
                with st.spinner(f"Menulis ulang dengan gaya {style_choice}..."):
                    st.success(f"**Hasil Parafrasa:** {engine.paraphrase(text_to_edit, style=style_choice)}")

with t2:
    search_word = st.text_input("Kata Inggris untuk dicari (contoh: regret):")
    if st.button("Cari Kamus") and search_word:
        dict_result = engine.lookup_dictionary(search_word)
        if dict_result["definitions"]:
            st.write(f"**Definisi:** {dict_result['definitions'][0]}")
            st.write(f"**Sinonim:** {', '.join(dict_result['synonyms'])}")