@echo off
echo ========================================
echo      DocsFinder Build Script v3.0
echo ========================================
echo.

:: Check if virtual environment exists
if not exist "venv\" (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then: venv\Scripts\activate
    echo Then: pip install -r requirements.txt
    pause
    exit /b 1
)

:: Activate virtual environment
echo [1/4] Activating virtual environment...
call venv\Scripts\activate.bat

:: Stop instances launched from this build output.
:: The app uses multiprocessing, so one run leaves several DocsFinder.exe processes;
:: if any survive they keep handles on _internal\*.dll and the clean step below fails
:: with a flood of "Access is denied", leaving a half-deleted dist\.
:: Only processes whose image path is inside THIS folder's dist\ are stopped -- a
:: DocsFinder deployed elsewhere on the machine is left running.
echo [2/4] Stopping instances running from dist\ ...
powershell -NoProfile -Command "$root = Join-Path (Get-Location) 'dist'; $p = @(Get-Process DocsFinder -EA SilentlyContinue | Where-Object { $_.Path -and $_.Path.StartsWith($root, [StringComparison]::OrdinalIgnoreCase) }); if ($p.Count -eq 0) { '      none running' } else { $p | ForEach-Object { '      stopping PID ' + $_.Id; Stop-Process -Id $_.Id -Force -EA SilentlyContinue }; Start-Sleep -Milliseconds 800 }"

:: Clean previous builds
:: 2>nul suppresses the per-file error spam; the explicit check below is what reports failure.
echo [3/4] Cleaning previous builds...
if exist build rmdir /s /q build 2>nul
if exist dist rmdir /s /q dist 2>nul
if exist __pycache__ rmdir /s /q __pycache__ 2>nul
if exist src\__pycache__ rmdir /s /q src\__pycache__ 2>nul
if exist plugins\__pycache__ rmdir /s /q plugins\__pycache__ 2>nul

if exist dist (
    echo.
    echo ERROR: could not delete dist\ - some files are locked.
    echo.
    echo   A previous DocsFinder is probably still running, or an Explorer window
    echo   / antivirus scan is holding files under dist\DocsFinder\_internal\.
    echo   Close them and run build.bat again.
    echo.
    echo   Still-running instances:
    powershell -NoProfile -Command "Get-Process DocsFinder -EA SilentlyContinue | Select-Object Id, Path | Format-Table -AutoSize"
    pause
    exit /b 1
)

:: Build application (spec handles copying icon/plugins to root)
:: NOTE: use python -m PyInstaller instead of the pyinstaller.exe launcher.
::       The console-script launcher can fail silently (exit 1, no output) in some venvs.
echo [4/4] Building DocsFinder application...
venv\Scripts\python.exe -m PyInstaller docs_finder.spec --noconfirm
if errorlevel 1 (
    echo.
    echo ERROR: PyInstaller exited with an error.
    pause
    exit /b 1
)

:: Check if build was successful
if not exist "dist\DocsFinder\DocsFinder.exe" (
    echo.
    echo ERROR: Build failed! DocsFinder.exe not found.
    pause
    exit /b 1
)

:: Verify folder structure
echo.
echo Verifying build structure...
if exist "dist\DocsFinder\icon\" (
    echo [OK] icon folder found in root
) else (
    echo [!!] icon folder missing!
)

if exist "dist\DocsFinder\plugins\" (
    echo [OK] plugins folder found in root
) else (
    echo [!!] plugins folder missing!
)

if exist "dist\DocsFinder\_internal\" (
    echo [OK] _internal found
) else (
    echo [!!] _internal missing!
)

echo.
echo ========================================
echo Build completed successfully!
echo.
echo Output location: dist\DocsFinder\
echo Executable: dist\DocsFinder\DocsFinder.exe
:: Direct call, not `for /f` + backquotes -- cmd mangles the escaped pipe in that form.
:: A quoted `|` is safe here because cmd does not treat it as a pipe inside "".
powershell -NoProfile -Command "$m = (Get-ChildItem -Recurse -File 'dist\DocsFinder' | Measure-Object Length -Sum).Sum / 1MB; $n = (Get-ChildItem -Recurse -File 'dist\DocsFinder' | Measure-Object).Count; Write-Host ('Total size: {0:N1} MB  ({1} files)' -f $m, $n)"
echo ========================================
echo.
pause
