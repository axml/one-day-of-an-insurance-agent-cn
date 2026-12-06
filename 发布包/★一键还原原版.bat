@echo off
chcp 65001 >nul
title One Day of an Insurance Agent 还原原版
set "GAME=C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64\One Day of an Insurance Agent_Data"
if not exist "%GAME%\resources.assets.orig" (
  echo [错误] 找不到原版备份：%GAME%\resources.assets.orig
  echo 若备份丢失，请在 Steam 中「验证游戏文件完整性」恢复原版。
  pause
  exit /b 1
)
taskkill /F /IM "One Day of an Insurance Agent.exe" >nul 2>&1
copy /Y "%GAME%\resources.assets.orig" "%GAME%\resources.assets" >nul
echo 已还原原版。
pause
