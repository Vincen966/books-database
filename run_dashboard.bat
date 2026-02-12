@echo off
REM Books Database - Dashboard Launcher
REM Avvia la dashboard Streamlit

echo ================================================
echo   📚 BOOKS DATABASE DASHBOARD
echo ================================================
echo.
echo 🚀 Avvio dashboard Streamlit...
echo.

REM Attiva virtual environment se esiste
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo ✅ Virtual environment attivato
    echo.
)

REM Avvia Streamlit
echo 🌐 Apertura browser su http://localhost:8501
echo.
echo ⚠️  Premi CTRL+C per fermare il server
echo.
streamlit run dashboard.py

pause
