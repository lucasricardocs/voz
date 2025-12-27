import streamlit as st
import edge_tts
import asyncio
import PyPDF2
import tempfile
import os

# Configuração da Página
st.set_page_config(page_title="Leitor Natural PT-BR", page_icon="🇧🇷")

st.title("🇧🇷 Leitor de Texto e PDF (Alta Qualidade)")
st.markdown("Este aplicativo usa vozes neurais (Microsoft Edge) para ler seus textos com naturalidade, rodando direto na nuvem.")

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("Configurações")
    # Vozes PT-BR disponíveis no Edge TTS
    vozes_disponiveis = {
        "Francisca (Feminina - Natural)": "pt-BR-FranciscaNeural",
        "Antonio (Masculina - Natural)": "pt-BR-AntonioNeural",
        "Thalita (Feminina - Jovem)": "pt-BR-ThalitaNeural"
    }
    voz_selecionada_nome = st.selectbox("Escolha a voz:", list(vozes_disponiveis.keys()))
    voz_id = vozes_disponiveis[voz_selecionada_nome]
    
    velocidade = st.slider("Velocidade:", -50, 50, 0, format="%d%%")
    rate_str = f"{'+' if velocidade >= 0 else ''}{velocidade}%"

# --- ENTRADA DE DADOS ---
tab1, tab2 = st.tabs(["📝 Digitar Texto", "📂 Upload PDF"])

texto_final = ""

with tab1:
    texto_input = st.text_area("Digite o texto aqui:", height=200, placeholder="Olá! Digite algo para eu ler...")
    if texto_input:
        texto_final = texto_input

with tab2:
    pdf_file = st.file_uploader("Arraste seu PDF aqui", type="pdf")
    if pdf_file:
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            pdf_text = ""
            for page in pdf_reader.pages:
                pdf_text += page.extract_text() + "\n"
            
            st.success(f"PDF carregado! {len(pdf_reader.pages)} páginas detectadas.")
            with st.expander("Ver texto extraído"):
                st.text(pdf_text[:1000] + "...") # Mostra prévia
            texto_final = pdf_text
        except Exception as e:
            st.error(f"Erro ao ler PDF: {e}")

# --- FUNÇÃO DE GERAÇÃO (ASYNC) ---
async def gerar_audio(texto, voz, taxa):
    output_file = "audio_gerado.mp3"
    communicate = edge_tts.Communicate(texto, voz, rate=taxa)
    await communicate.save(output_file)
    return output_file

# --- BOTÃO DE AÇÃO ---
if st.button("🔊 Gerar Áudio"):
    if not texto_final.strip():
        st.warning("Por favor, digite um texto ou suba um PDF válido.")
    else:
        with st.spinner("Gerando áudio... (Isso é rápido!)"):
            try:
                # O Streamlit precisa rodar o async loop
                arquivo_audio = asyncio.run(gerar_audio(texto_final, voz_id, rate_str))
                
                st.audio(arquivo_audio)
                
                with open(arquivo_audio, "rb") as file:
                    st.download_button(
                        label="⬇️ Baixar MP3",
                        data=file,
                        file_name="audio_leitura.mp3",
                        mime="audio/mpeg"
                    )
            except Exception as e:
                st.error(f"Ocorreu um erro: {e}")

st.markdown("---")
st.caption("Desenvolvido com Streamlit e EdgeTTS.")
