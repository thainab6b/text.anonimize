import re
import pandas as pd
import streamlit as st
from io import StringIO

# ---------- Função de Anonimização ----------
def anonymize_text(text: str) -> str:
    text = str(text)  # garantir que seja string
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[XXX]", text)  # emails
    text = re.sub(r"\b\(?\d{2}\)?[- ]?\d{4,5}[- ]?\d{4}\b", "[XXX]", text)  # telefones
    text = re.sub(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", "[XXX]", text)  # CPF
    text = re.sub(r"\b\d{11}\b", "[XXX]", text)  # CPF sem pontuação
    text = re.sub(r"(Rua|Avenida|Av\.|Travessa|Alameda|Rodovia)[^0-9\n]*\b\d{1,5}\b", "[XXX]", text, flags=re.IGNORECASE)  # endereço
    text = re.sub(r"\b(nº|numero|número)\s*\d{1,5}\b", "[XXX]", text, flags=re.IGNORECASE)
    text = re.sub(r"\b[A-Z]{3}-?\d{4}\b", "[XXX]", text)  # placas de carro
    text = re.sub(r"\b[A-Z]{3}[0-9][A-Z][0-9]{2}\b", "[XXX]", text)  # placas de carro modelo novo
    text = re.sub(r"\b(?!\w*\])(?!de\b|da\b|do\b|dos\b|das\b)[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]{2,}\b", "[XXX]", text)  # nomes próprios
    return text

# ---------- Layout ----------
st.set_page_config(page_title="Anonimizador OGM-SP", page_icon="🔒", layout="centered")

st.markdown("""
<style>
    body { background-color: #f0f2f6; font-family: 'Segoe UI', sans-serif; }
    .main-title { font-size: 44px; color: #003366; text-align: center; font-weight: 800; margin-bottom: 5px; }
    .subtitle { text-align: center; font-size: 18px; color: #555555; margin-bottom: 30px; }
    .card { background-color: white; padding: 30px; border-radius: 15px; box-shadow: 0px 4px 20px rgba(0,0,0,0.08); margin-bottom: 20px; }
    .btn-copy { background-color: #003366; color: white; font-weight: bold; border-radius: 5px; padding: 10px 20px; border: none; cursor: pointer; margin-top: 10px; }
    .btn-copy:hover { background-color: #0055a5; }
</style>
""", unsafe_allow_html=True)

st.image("https://upload.wikimedia.org/wikipedia/commons/0/0d/Logo_S%C3%A3o_Paulo.png", width=120)
st.markdown("<h1 class='main-title'>🔒 Anonimizador de Texto</h1>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Ouvidoria Geral do Município de São Paulo</div>", unsafe_allow_html=True)

# ---------- Upload de arquivos ----------
st.markdown("<div class='card'>", unsafe_allow_html=True)
uploaded_file = st.file_uploader("Faça upload de um arquivo (.txt ou .csv) para anonimização em lote:", type=["txt","csv"])
st.markdown("</div>", unsafe_allow_html=True)

if uploaded_file is not None:
    file_details = {"filename": uploaded_file.name, "type": uploaded_file.type}
    st.info(f"Arquivo carregado: {file_details['filename']}")

    if uploaded_file.name.endswith(".txt"):
        # Ler .txt
        stringio = StringIO(uploaded_file.getvalue().decode("utf-8"))
        text_data = stringio.read()
        anonymized_text = anonymize_text(text_data)
        
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Resultado Anonimizado:")
        st.text_area("", anonymized_text, height=200)
        st.download_button(
            label="💾 Baixar Resultado",
            data=anonymized_text,
            file_name="resultado_anonimizado.txt",
            mime="text/plain"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    elif uploaded_file.name.endswith(".csv"):
        # Ler .csv
        df = pd.read_csv(uploaded_file)
        # Perguntar qual coluna contém os textos
        text_columns = df.select_dtypes(include=['object']).columns.tolist()
        coluna = st.selectbox("Selecione a coluna para anonimizar:", text_columns)

        if st.button("🔐 Anonimizar CSV"):
            df[coluna] = df[coluna].apply(anonymize_text)
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.subheader("CSV Anonimizado:")
            st.dataframe(df)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="💾 Baixar CSV Anonimizado",
                data=csv,
                file_name="resultado_anonimizado.csv",
                mime="text/csv"
            )
            st.success("✅ CSV anonimizado com sucesso!")
            st.markdown("</div>", unsafe_allow_html=True)

