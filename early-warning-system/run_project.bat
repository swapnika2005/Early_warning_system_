@echo off
cd /d C:\Users\swapn\PycharmProjects\early-warning-system

echo 🔹 Activating virtual environment...
call .venv\Scripts\activate

echo 🔹 Fetching YouTube comments...
python scripts\fetch_youtube.py

echo 🔹 Analyzing comments...
python scripts\analyze.py

echo 🔹 Launching Streamlit dashboard...
streamlit run dashboard\app.py

pause
