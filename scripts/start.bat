@echo off
chcp 65001 >nul
echo ========================================
echo 简历RMS专家 - 猎头版
echo 本地部署服务启动脚本
echo ========================================
echo.

cd /d "%~dp0..\backend"

echo [1/3] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.10+
    pause
    exit /b 1
)

echo [2/3] 检查依赖...
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo [提示] 首次运行，正在安装依赖...
    call ..\scripts\install.bat
)

echo [3/3] 启动服务...
echo.
echo 服务地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.

python main.py

pause
