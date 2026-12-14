@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
"%PY%" tools\icon.py || exit /b 1
"%PY%" -m PyInstaller --noconfirm --onefile --windowed --noupx ^
  --name SnapTap-RP2040 --icon assets\snap.ico ^
  --add-data "ui:ui" --add-data "assets\snap.ico:assets" ^
  --add-data "protocol\LICENSE:protocol" --add-data "remapper.uf2:." ^
  --collect-all pythonnet --collect-all clr_loader --collect-data webview app.py
if errorlevel 1 exit /b 1
"%PY%" -c "import hashlib,pathlib; p=pathlib.Path('dist/SnapTap-RP2040.exe'); p.with_suffix('.exe.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n', encoding='ascii')"
