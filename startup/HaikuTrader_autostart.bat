@echo off
rem HaikuTrader autostart: MT5 demo, then the bridge
start "" "C:\Program Files\XM Global MT5 - 337473607 deomo\terminal64.exe"
timeout /t 60 /nobreak >nul
start "HaikuTrader bridge" /min /d "C:\Users\Dell\repos\HaikuTrader" cmd /k python haiku_bridge_v0_12.py
