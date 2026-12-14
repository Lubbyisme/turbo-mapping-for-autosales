@echo off
chcp 65001 >nul
setlocal
title 简历RMS专家 - 猎头版 一键启动
cd /d "%~dp0"

echo ============================================
echo     简历RMS专家 - 猎头版   一键启动
echo ============================================
echo.

REM ---------- 1) 检查 Python ----------
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python。
    echo 请先安装 Python 3.10 及以上版本，安装时务必勾选 "Add Python to PATH"。
    echo 即将打开 Python 下载页面...
    start "" "https://www.python.org/downloads/"
    pause
    exit /b 1
)

REM ---------- 2) 创建虚拟环境 ----------
if not exist ".venv\Scripts\python.exe" (
    echo [1/3] 首次运行，正在创建虚拟环境...
    python -m venv .venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败，请检查 Python 安装是否完整。
        pause
        exit /b 1
    )
)
set "PY=%~dp0.venv\Scripts\python.exe"

REM ---------- 3) 安装依赖（仅首次或缺失时）----------
"%PY%" -c "import fastapi, greenlet, aiosqlite, multipart" >nul 2>&1
if errorlevel 1 (
    echo [2/3] 正在安装依赖，首次运行需下载较多内容，请耐心等待...
    "%PY%" -m pip install --upgrade pip
    "%PY%" -m pip install -r "%~dp0backend\requirements.txt"
    if errorlevel 1 (
        echo [警告] 部分依赖安装失败。基础功能仍可启动，
        echo         向量检索/网页采集等高级功能可能受限。
    )
) else (
    echo [2/3] 依赖已就绪，跳过安装。
)

REM ---------- 4) 启动后端服务并打开浏览器 ----------
echo [3/3] 正在启动服务...
start "简历RMS-后端服务" /d "%~dp0backend" "%PY%" main.py

echo 正在等待服务就绪...
timeout /t 8 /nobreak >nul

start "" "http://localhost:8000/app"

echo.
echo ============================================
echo   启动完成！
echo   管理后台: http://localhost:8000/app
echo   API 文档: http://localhost:8000/docs
echo.
echo   注意: 后台服务运行在另一个窗口（标题: 简历RMS-后端服务），
echo         使用期间请勿关闭那个窗口。
echo   本窗口可以关闭。
echo ============================================
timeout /t 6 >nul
exit /b 0
