@echo off
cd /d "%~dp0"
py -m uvicorn api_main:app --host 127.0.0.1 --port 8000