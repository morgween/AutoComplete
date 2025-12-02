@echo off
REM Windows batch file for project automation

REM Default data directory (can be overridden with environment variable DATA)
if "%DATA%"=="" set DATA=.\Data

if "%1"=="" goto help
if "%1"=="help" goto help
if "%1"=="install" goto install
if "%1"=="install-dev" goto install-dev
if "%1"=="test" goto test
if "%1"=="test-coverage" goto test-coverage
if "%1"=="clean" goto clean
if "%1"=="build-exe" goto build-exe
if "%1"=="run-cli" goto run-cli
if "%1"=="run-server" goto run-server
if "%1"=="deploy" goto deploy
goto help

:help
echo Available commands:
echo   make.bat install        - Install all dependencies
echo   make.bat install-dev    - Install development dependencies
echo   make.bat test           - Run all tests
echo   make.bat test-coverage  - Run tests with coverage
echo   make.bat clean          - Remove cache and temporary files
echo   make.bat build-exe      - Build standalone executable (requires PyInstaller)
echo   make.bat run-cli        - Run CLI interface (default: DATA=.\Data)
echo   make.bat run-server     - Run web API server (default: DATA=.\Data)
echo   make.bat deploy         - Clean, install, and test
echo.
echo Custom data directory:
echo   set DATA=.\my-data ^&^& make.bat run-cli
echo   set DATA=.\my-data ^&^& make.bat run-server
goto end

:install
pip install -r requirements.txt
goto end

:install-dev
pip install -r requirements.txt
pip install pytest-cov
goto end


:test
pytest -v
goto end

:test-coverage
pytest --cov=bin tests/
goto end

:clean
echo Cleaning cache and temporary files...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q *.pyc 2>nul
del /s /q *.pyo 2>nul
for /d /r . %%d in (.pytest_cache) do @if exist "%%d" rd /s /q "%%d"
if exist completer_cache.pkl del completer_cache.pkl
if exist logs\ rd /s /q logs
if exist build\ rd /s /q build
if exist dist\ rd /s /q dist
for /d %%d in (*.egg-info) do @if exist "%%d" rd /s /q "%%d"
echo Cleanup complete!
goto end

:build-exe
echo Building standalone executable...
pip install pyinstaller
pyinstaller --onefile --name sentence-autocomplete cli.py
echo Build complete! Check the dist\ folder.
goto end

:run-cli
python cli.py --data %DATA%
goto end

:run-server
python react-component\api_server.py --data %DATA%
goto end

:deploy
call :clean
call :install
call :test
echo Project is ready for deployment!
goto end

:end
