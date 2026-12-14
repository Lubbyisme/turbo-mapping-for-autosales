@echo off
chcp 65001 >nul
echo ========================================
echo 简历RMS专家 - Web管理后台
echo ========================================
echo.

echo 注意：请先运行 start.bat 启动后端服务，再使用本页面。
echo.
echo 正在打开管理后台...
echo.
echo 管理后台地址: http://localhost:8000/app
echo API 文档地址: http://localhost:8000/docs
echo.

start "" "http://localhost:8000/app"

pause
