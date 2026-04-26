@echo off
chcp 65001 > nul
echo ========================================
echo   스크립트 접두사 추가기 EXE 빌드
echo ========================================
echo.

REM Python 확인
python --version > nul 2>&1
if errorlevel 1 (
    echo [오류] Python이 설치되어 있지 않습니다.
    pause
    exit /b 1
)

REM PyInstaller 설치 확인 및 설치
echo [1/3] PyInstaller 확인 중...
pip show pyinstaller > nul 2>&1
if errorlevel 1 (
    echo PyInstaller 설치 중...
    pip install pyinstaller
)

REM 빌드
echo.
echo [2/3] EXE 파일 빌드 중...
pyinstaller --onefile --windowed --name "스크립트_접두사_추가기" --clean script_prefix.py

REM 완료
echo.
echo [3/3] 빌드 완료!
echo.
echo ========================================
echo   결과물: dist\스크립트_접두사_추가기.exe
echo ========================================
echo.

REM dist 폴더 열기
if exist "dist\스크립트_접두사_추가기.exe" (
    explorer dist
)

pause





