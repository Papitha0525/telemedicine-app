@echo off
echo ========================================
echo    Starting Telemedicine Platform...
echo ========================================

echo.
echo [1/3] Starting Python AI Service...
start "AI Service" cmd /k "cd /d %~dp0 && python ai_service.py"

timeout /t 3 /nobreak >nul

echo [2/3] Starting Spring Boot Backend...
start "Spring Boot" cmd /k "cd /d %~dp0 && mvnw.cmd spring-boot:run"

timeout /t 10 /nobreak >nul

echo [3/3] Starting React Frontend...
start "React Frontend" cmd /k "cd /d %~dp0\telemedicine-frontend && npm start"

echo.
echo ========================================
echo  All servers starting in new windows!
echo  
echo  AI Service  -> http://localhost:5000
echo  Backend     -> http://localhost:8080
echo  Frontend    -> http://localhost:3000
echo ========================================
pause