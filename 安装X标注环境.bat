@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
set "PYPATH="
set "PYCMD="
if exist "D:\Anaconda\envs\yolo\python.exe" set "PYPATH=D:\Anaconda\envs\yolo\python.exe"
if not defined PYPATH if exist "%~dp0.venv\Scripts\python.exe" set "PYPATH=%~dp0.venv\Scripts\python.exe"
if not defined PYPATH if exist "D:\Anaconda\python.exe" set "PYPATH=D:\Anaconda\python.exe"
if not defined PYPATH if exist "D:\Miniconda3\python.exe" set "PYPATH=D:\Miniconda3\python.exe"
if not defined PYPATH if exist "%USERPROFILE%naconda3\python.exe" set "PYPATH=%USERPROFILE%naconda3\python.exe"
if not defined PYPATH (
    where py >/dev/null 2>/dev/null
    if not errorlevel 1 set "PYCMD=py -3"
)
if not defined PYPATH if not defined PYCMD (
    where python >/dev/null 2>/dev/null
    if not errorlevel 1 set "PYCMD=python"
)
if defined PYPATH (
    "%PYPATH%" "scripts\install_xanylabel.py" %*
) else if defined PYCMD (
    %PYCMD% "scripts\install_xanylabel.py" %*
) else (
    echo [错误] 找不到 Python，请先运行 安装环境.bat 或安装 Anaconda/Miniconda。
    pause
    exit /b 1
)
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
    echo [失败] X-AnyLabeling 安装失败，退出码 %RC%
) else (
    echo [完成] 可在「AI 标注」页选择 anylabeling.exe
)
pause
endlocal
exit /b %RC%
