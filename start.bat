@echo off
echo 🚀 Starting AI-Driven SDLC Automation System...
echo.
echo Stopping any existing containers...
docker-compose down
echo.
echo Building and starting containers...
docker-compose up --build -d
echo.
echo Waiting for services to start...
timeout /t 10 /nobreak > nul
echo.
echo Services Status:
docker-compose ps
echo.
echo Backend API: http://localhost:8000
echo Frontend App: http://localhost:3000
echo API Documentation: http://localhost:8000/docs
echo Health Check: http://localhost:8000/health
echo.
echo To test the system, run: python test_api.py
echo To view logs, run: docker-compose logs -f
pause