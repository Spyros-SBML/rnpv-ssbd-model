@echo off
REM Launcher for Windows — διπλό κλικ για να ανοίξει η εφαρμογή.
REM Δεν εξαρτάται από το PATH: τρέχει μέσω python -m streamlit.

cd /d "%~dp0"

REM 1) Έλεγχος ότι υπάρχει Python
python --version >nul 2>nul
if errorlevel 1 (
    echo.
    echo ====================================================
    echo  H Python den vrethike sto PATH.
    echo  Katevase tin apo: https://www.python.org/downloads/
    echo  KAI sto setup tikare "Add Python to PATH".
    echo ====================================================
    echo.
    pause
    exit /b 1
)

REM 2) Έλεγχος αν είναι εγκατεστημένο το streamlit ως module
python -c "import streamlit" >nul 2>nul
if errorlevel 1 (
    echo.
    echo === Egatastasi exartiseon (proti fora) ===
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ====================================================
        echo  Sfalma stin egkatastasi ton packages.
        echo  Dokimase xeirokinita: pip install -r requirements.txt
        echo ====================================================
        pause
        exit /b 1
    )
)

REM 3) Εκκίνηση εφαρμογής μέσω python -m (παρακάμπτει το PATH problem)
echo.
echo ====================================================
echo  Ekkinisi efarmogis sto http://localhost:8501
echo  MIN kleiseis afto to parathyro oso xrisimopoieis tin app
echo  Otan teleiwseis: Ctrl+C edw, kai meta kleise to.
echo ====================================================
echo.

python -m streamlit run app.py

pause
