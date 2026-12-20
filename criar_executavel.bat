@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"

:: ======================================================================
::  Multi-Monitor Player - cria o executavel para Windows (PyInstaller)
::  Colocar este .bat na MESMA pasta que o player.py e correr.
::  Resultado: dist\Multi-Monitor Player\Multi-Monitor Player.exe
:: ======================================================================

set SCRIPT_NAME=player.py
set APP_NAME=Multi-Monitor Player
set DLL_NAME=libmpv-2.dll

echo ========================================================
echo   Multi-Monitor Player - criar executavel
echo ========================================================

:: ---- Python ---------------------------------------------------------
python --version >nul 2>&1
if errorlevel 1 (
  echo [ERRO] O Python nao foi encontrado. Instale o Python 3.12 de https://www.python.org
  echo        e marque "Add python.exe to PATH".
  goto FIM
)
if not exist "%SCRIPT_NAME%" (
  echo [ERRO] "%SCRIPT_NAME%" nao foi encontrado nesta pasta.
  goto FIM
)

:: ---- PyInstaller ----------------------------------------------------
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o PyInstaller...
  python -m pip install --upgrade pyinstaller
  if errorlevel 1 (
    echo [ERRO] Falha ao instalar o PyInstaller.
    goto FIM
  )
)

:: ---- Bibliotecas Python + ffmpeg + libmpv ----------------------------
:: O proprio player.py instala o que falta (pip, ffmpeg.exe e libmpv-2.dll), sem perguntar.
echo.
echo [INFO] A verificar / instalar bibliotecas, ffmpeg e libmpv (player.py --setup)...
python "%SCRIPT_NAME%" --setup
if errorlevel 1 (
  echo [AVISO] Nem tudo foi instalado. Veja as mensagens acima.
)
python -m pip install --upgrade --disable-pip-version-check "yt-dlp[default]" >nul 2>&1
python -c "import aiortc" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o aiortc ^(video-call WebRTC^)...
  python -m pip install --disable-pip-version-check aiortc
)
python -c "import pycaw" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o pycaw ^(VU meter do Spotify / Browser^)...
  python -m pip install --disable-pip-version-check pycaw
)
python -c "import pypdf" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o pypdf ^(teleponto: texto de PDF^)...
  python -m pip install --disable-pip-version-check pypdf
)
python -c "import pedalboard" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o pedalboard ^(plug-ins VST3^)...
  python -m pip install --disable-pip-version-check pedalboard
)
python -c "import webview" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o pywebview ^(Browse YouTube^)...
  python -m pip install --disable-pip-version-check pywebview
)
python -c "import cv2" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o opencv-python ^(cameras por Media Foundation^)...
  python -m pip install --disable-pip-version-check opencv-python
)
python -c "import cv2_enumerate_cameras" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o cv2-enumerate-cameras ^(nomes das cameras no Media Foundation^)...
  python -m pip install --disable-pip-version-check cv2-enumerate-cameras
)
python -c "import zeroconf" >nul 2>&1
if errorlevel 1 (
  echo [INFO] A instalar o zeroconf ^(web server: nome .local na rede^)...
  python -m pip install --disable-pip-version-check zeroconf
)

:: ---- Icone da app (icon.ico); se nao existir, o player.py desenha-o ----------
if not exist "icon.ico" (
  echo [INFO] A criar o icone da app: icon.ico ...
  python "%SCRIPT_NAME%" --make-icon
)

if not exist "%DLL_NAME%" (
  if exist "mpv-2.dll" (set DLL_NAME=mpv-2.dll) else (
    echo [ERRO] "libmpv-2.dll" nao foi encontrada nesta pasta e nao foi possivel descarrega-la.
    echo        Descarregue o "mpv-dev-x86_64" de https://github.com/shinchiro/mpv-winbuild-cmake/releases
    echo        e copie a libmpv-2.dll para aqui.
    goto FIM
  )
)

:: ---- yt-dlp.exe (o mpv precisa dele para abrir YouTube) -------------
if not exist "yt-dlp.exe" (
  echo [INFO] A descarregar yt-dlp.exe...
  curl -L -o "yt-dlp.exe" https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe
)

:: ---- Ficheiros extra a incluir ---------------------------------------
set EXTRA=
if exist "ffmpeg.exe"  set EXTRA=%EXTRA% --add-binary "ffmpeg.exe;."
if exist "ffprobe.exe" set EXTRA=%EXTRA% --add-binary "ffprobe.exe;."
if exist "yt-dlp.exe"  set EXTRA=%EXTRA% --add-binary "yt-dlp.exe;."
if exist "icon.ico"    set EXTRA=%EXTRA% --icon="icon.ico" --add-data "icon.ico;."
if not exist "ffmpeg.exe" echo [AVISO] ffmpeg.exe nao esta nesta pasta: o executavel vai oferecer descarrega-lo no primeiro arranque.

echo.
echo [INFO] A compilar com o PyInstaller (pode demorar alguns minutos)...
echo.

set OPT=
for %%M in (PySide6 shiboken6 NDIlib zeroconf tkinterdnd2 sounddevice _sounddevice_data glfw OpenGL pyvirtualcam pycaw comtypes psutil PIL numpy screeninfo certifi aiortc av aioice pylibsrtp cryptography OpenSSL pyee google_crc32c dns ifaddr pypdf pedalboard cv2 cv2_enumerate_cameras webview clr_loader pythonnet bottle proxy_tools) do (
  python -c "import %%M" >nul 2>&1 && set OPT=!OPT! --collect-all %%M
)
:: (cffi: usado pelo cryptography e pelo pylibsrtp do WebRTC; o PyInstaller nem sempre o apanha sozinho)
python -c "import _cffi_backend" >nul 2>&1 && set OPT=!OPT! --hidden-import _cffi_backend

python -m PyInstaller --noconfirm --clean --onedir --windowed --name "%APP_NAME%" ^
  --add-binary "%DLL_NAME%;." ^
  --collect-all yt_dlp --hidden-import mpv --hidden-import OpenGL.platform.win32 ^
  --hidden-import aiortc.rtcrtpreceiver --hidden-import aiortc.jitterbuffer --hidden-import aiortc.mediastreams ^
  --hidden-import winreg --hidden-import mmap --hidden-import zipfile --hidden-import weakref --hidden-import xml.etree.ElementTree ^
  !OPT! %EXTRA% "%SCRIPT_NAME%"

if errorlevel 1 (
  echo.
  echo [ERRO] Ocorreu um erro durante a criacao do executavel.
  goto FIM
)

echo.
echo ========================================================
echo   SUCESSO!  dist\%APP_NAME%\%APP_NAME%.exe
echo   Registos e definicoes: dist\%APP_NAME%\player_logs ^(ao lado do .exe^)
echo   (copie a pasta dist\%APP_NAME% inteira para onde quiser)
echo   Video-call: inclui aiortc ^(WebRTC^), av, aioice, cryptography. O cloudflared ^(link publico^) e descarregado no 1.o uso.
echo   Camara Virtual: no 1.o arranque o executavel compila e regista sozinho a camara "MMP - Virtual Camera" ^(filtro proprio, sem OBS^):
echo   precisa de internet ^(descarrega o compilador llvm-mingw, ~150 MB, uma vez^) e de aceitar o pedido de administrador.
echo ========================================================

:FIM
echo.
pause
endlocal