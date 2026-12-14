@echo off
chcp 65001 >nul
echo ========================================
echo 简历RMS专家 - 依赖安装
echo ========================================
echo.

cd /d "%~dp0..\backend"

echo 正在安装 Python 依赖（依据 requirements.txt）...
echo 首次运行会下载较多内容，请耐心等待。
echo.

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo ========================================
echo 依赖安装完成！
echo ========================================
echo.
echo 运行 启动.bat（项目根目录）即可使用
echo.

pause
