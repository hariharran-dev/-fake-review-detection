@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 python -m venv .venv || exit /b 1
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import flask, sklearn, joblib, matplotlib, reportlab, waitress" 2>nul || (
 "%PY%" -m pip install -r requirements.txt || exit /b 1
)
if not exist models\fake_review_model.joblib (
 "%PY%" -m src.prepare || exit /b 1
 "%PY%" -m src.train || exit /b 1
)
"%PY%" serve.py
