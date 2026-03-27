@echo off
setlocal

cd /d "%~dp0"

echo ==========================================
echo  Extrator Pediatria - Pasta Portatil
echo ==========================================
echo.

if not exist dist\ExtratorPediatria.exe (
    echo O executavel nao foi encontrado em dist\ExtratorPediatria.exe
    echo Execute primeiro o build_exe.bat
    pause
    exit /b 1
)

set RELEASE_DIR=release\ExtratorPediatria_Portatil

if exist "%RELEASE_DIR%" rmdir /s /q "%RELEASE_DIR%"

mkdir "%RELEASE_DIR%"
mkdir "%RELEASE_DIR%\output"

copy /y dist\ExtratorPediatria.exe "%RELEASE_DIR%\ExtratorPediatria.exe" >nul
copy /y README.md "%RELEASE_DIR%\README.md" >nul

if exist extrair_pediatria.conf (
    copy /y extrair_pediatria.conf "%RELEASE_DIR%\extrair_pediatria.conf" >nul
)

if exist app.ico (
    copy /y app.ico "%RELEASE_DIR%\app.ico" >nul
)

echo Pronto.
echo Pasta criada em:
echo %RELEASE_DIR%
echo.
pause
