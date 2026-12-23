@echo off
rem Builds the job-level milestone sets in AutoCAD (see build_jl.ps1). Usage: build_jl.bat [30,60,90,100,A1]
setlocal
set STAGES=%*
if "%STAGES%"=="" set STAGES=30,60,90,100
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_jl.ps1" -Stages "%STAGES%"
endlocal
