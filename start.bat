@echo off
echo 🎸 PHX Intelligence
echo ===================
echo.

echo 📥 Verificando dependencias...
pip install -q -r requirements.txt

echo 🧠 Verificando Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ❌ Ollama nao detectado!
    echo.
    echo 1. Instale: https://ollama.com/download/windows
    echo 2. Execute: ollama pull codellama
    echo 3. Inicie: ollama serve
    echo.
    pause
    exit
)

echo ✅ Ollama OK
echo 🚀 Iniciando...
streamlit run app.py
pause