@echo off
echo ================================================
echo   🔍 VERIFICA DIPENDENZE
echo ================================================
echo.

echo Controllo Python...
python --version
echo.

echo Controllo pip...
pip --version
echo.

echo Controllo Streamlit...
streamlit --version
echo.

echo Controllo dipendenze installate:
pip list | findstr /i "streamlit plotly pandas sqlalchemy beautifulsoup4"
echo.

echo ================================================
echo   ✅ VERIFICA COMPLETATA
echo ================================================
pause
