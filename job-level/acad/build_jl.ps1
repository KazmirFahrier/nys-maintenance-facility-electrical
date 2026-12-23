<#
Builds the job-level milestone sets, and the sheets of Addendum No. 1 (stage A1), in AutoCAD, headless, with the AutoCAD Core Console (accoreconsole.exe):
for every sheet a DWG in AutoCAD 2018 format and a PDF plotted with the project plot style.

  powershell -NoProfile -ExecutionPolicy Bypass -File build_jl.ps1 [-Stages 30,60,90,100,A1] [-TimeoutSec 300]

Run it as the Windows user who uses AutoCAD (accoreconsole fails when run as SYSTEM). It reads
job-level\dwg\<stage>\*.dxf and job-level\dwg\NYS-E-Monochrome.ctb, and writes
job-level\runs\<time>\<stage>\{dxf,dwg,pdf,log}: a new folder every run, because accoreconsole stops at
overwrite prompts. For each stage:
  1. X-BASE.dxf is audited and saved as X-BASE.dwg next to the sheets, so their relative xref path resolves;
  2. each sheet is audited, given its annotation scale, plotted to PDF and saved as DWG (jl_sheet.scr);
  3. each DWG is opened again read-only, audited and its xrefs listed (jl_audit.scr).
A drawing that waits at a prompt is stopped after TimeoutSec and the run moves on; the log shows it.
When the run ends, job-level\last_run.txt names the run folder and job-level\build.done says done or failed.
#>
param([string]$Stages = '30,60,90,100', [int]$TimeoutSec = 300)

$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$root = Split-Path -Parent $here
$run = Join-Path $root ('runs\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
$status = 'failed'

function Invoke-Acc([string]$Drawing, [string]$Scr, [string]$Log, [switch]$ReadOnly) {
    $argList = '/i "' + $Drawing + '" /s "' + $Scr + '" /l en-US'
    if ($ReadOnly) { $argList += ' /readonly' }
    $t0 = Get-Date
    $p = Start-Process -FilePath $script:acc -ArgumentList $argList -RedirectStandardOutput $Log -NoNewWindow -PassThru
    if ($p.WaitForExit($TimeoutSec * 1000)) {
        '  {0:N0} s' -f ((Get-Date) - $t0).TotalSeconds
    } else {
        Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
        '  TIMEOUT after ' + $TimeoutSec + ' s, stopped: ' + (Split-Path -Leaf $Drawing)
    }
}

try {
    $found = Get-ChildItem 'C:\Program Files\Autodesk\AutoCAD 20*\accoreconsole.exe' -ErrorAction SilentlyContinue |
        Sort-Object FullName | Select-Object -Last 1
    if (-not $found) { throw 'accoreconsole.exe not found' }
    $script:acc = $found.FullName
    'Using ' + $script:acc
    'Output ' + $run

    # The project plot style goes next to monochrome.ctb in each of this user's AutoCAD plot style folders.
    $ctb = Join-Path $root 'dwg\NYS-E-Monochrome.ctb'
    Get-ChildItem (Join-Path $env:APPDATA 'Autodesk') -Recurse -Filter 'monochrome.ctb' -ErrorAction SilentlyContinue |
        ForEach-Object { Copy-Item $ctb $_.DirectoryName -Force; 'Plot style copied to ' + $_.DirectoryName }

    foreach ($s in ($Stages -split '[,\s]+' | Where-Object { $_ })) {
        $src = Join-Path $root ('dwg\' + $s)
        $out = Join-Path $run $s
        foreach ($d in 'dxf', 'dwg', 'pdf', 'log') {
            New-Item -ItemType Directory -Force -Path (Join-Path $out $d) | Out-Null
        }
        Copy-Item (Join-Path $src '*.dxf') (Join-Path $out 'dxf')

        '=== ' + $s + '% X-BASE'
        Invoke-Acc (Join-Path $out 'dxf\X-BASE.dxf') (Join-Path $here 'jl_xref.scr') (Join-Path $out 'log\X-BASE.log')

        $sheets = @(Get-ChildItem (Join-Path $out 'dxf') -Filter '*.dxf' |
            Where-Object { $_.BaseName -ne 'X-BASE' } | Sort-Object Name)
        foreach ($f in $sheets) {
            '=== ' + $s + '% sheet ' + $f.BaseName
            Invoke-Acc $f.FullName (Join-Path $here 'jl_sheet.scr') (Join-Path $out ('log\' + $f.BaseName + '.log'))
        }

        foreach ($f in @(Get-ChildItem (Join-Path $out 'dwg') -Filter '*.dwg' | Sort-Object Name)) {
            '=== ' + $s + '% audit ' + $f.BaseName
            Invoke-Acc $f.FullName (Join-Path $here 'jl_audit.scr') (Join-Path $out ('log\' + $f.BaseName + '.audit.log')) -ReadOnly
        }

        $nDwg = @(Get-ChildItem (Join-Path $out 'dwg') -Filter '*.dwg').Count
        $nPdf = @(Get-ChildItem (Join-Path $out 'pdf') -Filter '*.pdf').Count
        $s + '%: ' + $sheets.Count + ' sheets, ' + $nDwg + ' DWG with X-BASE, ' + $nPdf + ' PDF'
    }
    $status = 'done'
} catch {
    'ERROR: ' + $_
} finally {
    Set-Content -Path (Join-Path $root 'last_run.txt') -Value $run -Encoding Ascii
    Set-Content -Path (Join-Path $root 'build.done') -Value $status -Encoding Ascii
}
