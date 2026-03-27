@echo off
setlocal

cd /d "%~dp0"

echo ==========================================
echo  Extrator Pediatria - Geracao do EXE
echo ==========================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    set PY_CMD=py
) else (
    set PY_CMD=python
)

echo [1/5] Criando ambiente virtual...
%PY_CMD% -m venv .venv
if errorlevel 1 (
    echo Falha ao criar o ambiente virtual.
    pause
    exit /b 1
)

echo [2/5] Ativando ambiente virtual...
call .venv\Scripts\activate.bat

echo [3/5] Instalando dependencias...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

if errorlevel 1 (
    echo Falha ao instalar as dependencias.
    pause
    exit /b 1
)

echo [4/5] Limpando builds anteriores...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [5/5] Gerando executavel...
if exist app.ico (
    echo Icone encontrado: app.ico
) else (
    echo app.ico nao encontrado. O EXE sera gerado com icone padrao.
)

pyinstaller --clean --noconfirm extrair_pediatria.spec

if errorlevel 1 (
    echo Falha ao gerar o executavel.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo  Concluido com sucesso
echo ==========================================
echo O executavel esta em:
echo dist\ExtratorPediatria.exe
echo.
echo Para montar a pasta portatil, execute:
echo make_portable.bat
echo.
pause
