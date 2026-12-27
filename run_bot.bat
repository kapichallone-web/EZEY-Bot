@echo off
title Lotto 8888 Telegram Bot
echo Starting Lotto 8888 bot...
if "%TELEGRAM_TOKEN%"=="" if "%BOT_TOKEN%"=="" (
  echo Set TELEGRAM_TOKEN or BOT_TOKEN first.
  pause
  exit /b 1
)
python bot.py
pause
