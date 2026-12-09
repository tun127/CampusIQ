@echo off
chcp 65001 >nul
echo ========================================
echo   CampusIQ 智能校园助手 - 启动脚本
echo ========================================
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo [1/3] 首次运行，正在创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo 错误：无法创建虚拟环境，请确保已安装 Python 3.10+
        pause
        exit /b 1
    )
    echo 虚拟环境创建完成！
)

echo [2/3] 检查依赖...
call venv\Scripts\activate.bat
pip install -r requirements.txt -q
if errorlevel 1 (
    echo 警告：依赖安装可能不完整，请检查网络连接
)

echo.
echo [3/3] 启动 Streamlit 应用...
echo.
echo 应用将在浏览器中自动打开
echo 默认地址: http://localhost:8501
echo.
echo 预设账号：
echo   学生：2024001 / 密码：123
echo   辅导员：T001 / 密码：123
echo   管理员：admin / 密码：admin123
echo.
echo 按 Ctrl+C 停止应用
echo ========================================
echo.

streamlit run app.py --server.headless true

pause
