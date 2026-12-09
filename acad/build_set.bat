@echo off
rem Builds DWG (AutoCAD 2018 format) and monochrome PDF sheets from the DXF files, headless.
rem Each run writes to a fresh runs\<timestamp>\ folder (accoreconsole stalls on overwrite prompts).
setlocal
set ROOT=%~dp0..
set ACC=
for /d %%D in ("C:\Program Files\Autodesk\AutoCAD 20*") do if exist "%%D\accoreconsole.exe" set ACC=%%D\accoreconsole.exe
if "%ACC%"=="" (echo accoreconsole.exe not found & exit /b 1)
for /f %%T in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set STAMP=%%T
set RUN=%ROOT%\runs\%STAMP%
mkdir "%RUN%\dxf" "%RUN%\dwg" "%RUN%\pdf" "%RUN%\log"
copy /y "%ROOT%\dxf\*.dxf" "%RUN%\dxf\" >nul
echo Using %ACC%
echo Output %RUN%
echo === xref X-FLOOR
"%ACC%" /i "%RUN%\dxf\X-FLOOR.dxf" /s "%ROOT%\acad\xref.scr" /l en-US > "%RUN%\log\X-FLOOR.log" 2>&1
for %%F in ("%RUN%\dxf\E*.dxf") do (
  echo === sheet %%~nF
  "%ACC%" /i "%%F" /s "%ROOT%\acad\sheet.scr" /l en-US > "%RUN%\log\%%~nF.log" 2>&1
)
for %%F in ("%RUN%\dwg\*.dwg") do (
  echo === audit %%~nF
  "%ACC%" /i "%%F" /s "%ROOT%\acad\audit.scr" /l en-US /readonly > "%RUN%\log\%%~nF.audit.log" 2>&1
)
dir /b "%RUN%\dwg\*.dwg" "%RUN%\pdf\*.pdf"
echo %RUN%> "%ROOT%\last_run.txt"
echo done> "%ROOT%\build.done"
endlocal
