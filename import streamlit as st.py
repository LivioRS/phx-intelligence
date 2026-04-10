import streamlit as st
import pandas as pd
import duckdb
import requests
import re

# Config
DB_PATH = "phx.duckdb"
OLLAMA_URL = "http://localhost:11434"

st.set_page_config(page_title="PHX", page_icon="🎸")

st.title("🎸 PHX Intelligence")

# Sidebar - Upload
with st.sidebar:
    st.header("📁 Dados")
    uploaded = st.file_uploader("Excel/CSV", type=['xlsx','csv'])
    
    if uploaded:
        df = pd.read_excel(uploaded) if uploaded.name.endswith('.xlsx') else pd.read_csv(uploaded)
        
        # Limpar nomes
        df.columns = [re.sub(r'\W+', '_', c.lower()) for c in df.columns]
        
        # Salvar
        conn = duckdb.connect(DB_PATH)
        conn.register("df", df)
        conn.execute("CREATE OR REPLACE TABLE dados AS SELECT * FROM df")
        conn.close()
        
        st.success(f"{len(df)} linhas carregadas")

# Main - Chat
st.header("💬 Pergunte aos dados")

pergunta = st.text_input("Pergunta:", placeholder="Ex: soma da coluna valor")

if pergunta:
    try:
        # Conectar banco
        conn = duckdb.connect(DB_PATH)
        schema = conn.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name='dados'").fetchdf()
        conn.close()
        
        # Criar prompt simples
        cols = ", ".join(schema['column_name'].tolist())
        prompt = f"""Tabela 'dados' com colunas: {cols}.
Gere SQL DuckDB para: {pergunta}
Responda APENAS com o código SQL."""
        
        # Chamar Ollama
        with st.spinner("Processando..."):
            r = requests.post(f"{OLLAMA_URL}/api/generate", json={
                "model": "codellama",
                "prompt": prompt,
                "stream": False
            }, timeout=30)
        
        sql = r.json()['response']
        sql = re.sub(r'```sql|```', '', sql).strip()
        
        # Executar
        conn = duckdb.connect(DB_PATH)
        resultado = conn.execute(sql).fetchdf()
        conn.close()
        
        # Mostrar
        st.dataframe(resultado)
        with st.expander("SQL"):
            st.code(sql)
            
    except Exception as e:
        st.error(f"Erro: {e}")
        st.info("Verifique se Ollama está rodando (ollama serve)")