@echo off
setlocal
chcp 65001 >nul
py -3 -I -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if not errorlevel 1 (
    py -3 -I -X utf8 "%~dp0tools\telefonda_ac.py"
    goto son
)
python -I -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if not errorlevel 1 (
    python -I -X utf8 "%~dp0tools\telefonda_ac.py"
    goto son
)
echo Python 3.8 veya daha yeni bir sürüm bulunamadı.
echo Python'u python.org adresinden kurun. Kurulumda "Add Python to PATH" seçeneğini işaretleyin.
echo Sonra Telefonda Ac dosyasını yeniden açın.
pause
exit /b 1

:son
if errorlevel 1 (
    echo Oyun başlatılamadı. Bu dosyayı oyun klasöründe çalıştırdığınızdan emin olun.
    pause
    exit /b 1
)
exit /b 0
