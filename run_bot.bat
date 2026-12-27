@echo off
title Lotto 8888 Telegram Bot
cd /d "%~dp0"
echo Starting Lotto 8888 bot...
if exist ".env" (
  for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
    if not "%%A"=="" if /I not "%%A:~0,1%"=="#" set "%%A=%%B"
  )
)
if "%TELEGRAM_TOKEN%"=="" if "%BOT_TOKEN%"=="" (
  echo Missing TELEGRAM_TOKEN or BOT_TOKEN.
  echo Create a .env file with TELEGRAM_TOKEN=your_bot_token
  pause
  exit /b 1
)
python bot.py
pause
