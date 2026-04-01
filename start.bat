@echo off
:: ─────────────────────────────────────────
::  TubeBrief - Start Script (Windows)
::  Double-click this file to start
:: ─────────────────────────────────────────

echo.
echo  Starting TubeBrief...
echo.

if not exist ".env" (
  echo  No .env file found!
  echo  Copy .env.example to .env and add your Groq API key.
  pause
  exit /b 1
)

echo  Server starting at http://127.0.0.1:8000
echo  Press Ctrl+C to stop.
echo.

uvicorn main:app --reload --host 127.0.0.1 --port 8000
pause
