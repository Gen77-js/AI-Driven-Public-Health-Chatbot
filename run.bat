@echo off
echo ===============================
echo Starting Rasa Server
echo ===============================
start cmd /k "rasa run --model D:\multilingual-public-health-bot\models\20250913-180153-lazy-strain.tar.gz --enable-api --cors *"

echo ===============================
echo Starting Rasa Actions Server
echo ===============================
start cmd /k "rasa run actions"

echo ===============================
echo Starting FastAPI (uvicorn)
echo ===============================
start cmd /k "uvicorn main:app --reload --port 8000"

echo ===============================
echo Starting Frontend (npm run dev)
echo ===============================
cd /d D:\multilingual-public-health-bot\frontend\chatbot-frontend
start cmd /k "npm run dev"

echo ===============================
echo Starting Streamlit Dashboard
echo ===============================
cd /d D:\multilingual-public-health-bot\proactive
start cmd /k "streamlit run admin_dashboard.py"

echo ===============================
echo All services started!
echo ===============================
pause
