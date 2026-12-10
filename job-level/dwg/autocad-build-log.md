# AutoCAD build log

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

Each DXF in this folder was opened in the AutoCAD Core Console (accoreconsole.exe, installed with AutoCAD Electrical 2027) by [build_jl.ps1](../acad/build_jl.ps1), audited and fixed, given its annotation scale, plotted with NYS-E-Monochrome.ctb and saved as an AutoCAD 2018 DWG. On each single-scale sheet the model-space notes and room names became annotative text at the sheet scale, and the viewport took the same annotation scale. AutoCAD counted every block in model space, and the count had to match the DXF the sheet was built from. Each plan sheet got a COUNT table (COUNTTABLE) in model space, left of the plan and outside the viewport, so it is in the DWG but not on the plot. Each DWG was then opened again read-only, audited, its xrefs listed and its annotative text and COUNT table counted. The table is read from the console logs in [logs/](logs/).

## 30% set

Run 20261210-073435, AutoCAD 2027 Core Console, ACADVER 26.0. 5 of 5 sheets passed every check. Set PDF: [30pct_Electrical_Set.pdf](../milestones/30/30pct_Electrical_Set.pdf), 5 pages, 0.99 MB.

| Sheet | DWG | PDF | AUDIT when built | AUDIT reopened | X-BASE xref | Viewport, annotation scale | Annotative text | Blocks counted by AutoCAD | COUNT table | Plot style |
| --- | ---: | --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| [E-001](30/E-001_Symbols_Notes_Index.dwg) | 56 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [ES-101](30/ES-101_Electrical_Site_Plan.dwg) | 66 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:240, 1" = 20' | 17 | 38 in 9 blocks, 0 differ | yes, 8 block names listed | NYS-E-Monochrome.ctb |
| [ED-101](30/ED-101_Demolition_Plan.dwg) | 76 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 32 | 110 in 17 blocks, 0 differ | yes, 16 block names listed | NYS-E-Monochrome.ctb |
| [ED-601](30/ED-601_Existing_One-Line.dwg) | 45 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-601](30/E-601_One-Line.dwg) | 44 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |

## 60% set

Run 20261210-073435, AutoCAD 2027 Core Console, ACADVER 26.0. 19 of 19 sheets passed every check. Set PDF: [60pct_Electrical_Set.pdf](../milestones/60/60pct_Electrical_Set.pdf), 19 pages, 3.91 MB.

| Sheet | DWG | PDF | AUDIT when built | AUDIT reopened | X-BASE xref | Viewport, annotation scale | Annotative text | Blocks counted by AutoCAD | COUNT table | Plot style |
| --- | ---: | --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| [E-001](60/E-001_Symbols_Notes_Index.dwg) | 57 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-002](60/E-002_Contract_Scope.dwg) | 43 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [ES-101](60/ES-101_Electrical_Site_Plan.dwg) | 66 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:240, 1" = 20' | 16 | 39 in 10 blocks, 0 differ | yes, 9 block names listed | NYS-E-Monochrome.ctb |
| [ED-101](60/ED-101_Demolition_Plan.dwg) | 76 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 32 | 110 in 17 blocks, 0 differ | yes, 16 block names listed | NYS-E-Monochrome.ctb |
| [ED-601](60/ED-601_Existing_One-Line.dwg) | 45 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-101](60/E-101_Lighting_Plan.dwg) | 73 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 31 | 91 in 15 blocks, 0 differ | yes, 14 block names listed | NYS-E-Monochrome.ctb |
| [E-102](60/E-102_Power_Plan.dwg) | 70 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 29 | 111 in 14 blocks, 0 differ | yes, 13 block names listed | NYS-E-Monochrome.ctb |
| [E-103](60/E-103_Grounding_Bonding_Plan.dwg) | 59 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 27 | 22 in 8 blocks, 0 differ | yes, 7 block names listed | NYS-E-Monochrome.ctb |
| [E-104](60/E-104_Phasing_Temporary_Power.dwg) | 51 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 27 | 1 in 1 blocks, 0 differ | yes, 0 block names listed | NYS-E-Monochrome.ctb |
| [E-401](60/E-401_Electrical_Room.dwg) | 57 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:48, 1/4" = 1'-0" | 43 | 1 in 1 blocks, 0 differ | yes, 0 block names listed | NYS-E-Monochrome.ctb |
| [E-402](60/E-402_Repair_Bay.dwg) | 59 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:48, 1/4" = 1'-0" | 35 | 20 in 7 blocks, 0 differ | yes, 6 block names listed | NYS-E-Monochrome.ctb |
| [E-501](60/E-501_Electrical_Details.dwg) | 58 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-502](60/E-502_Fuel_Island_Details.dwg) | 55 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-601](60/E-601_One-Line.dwg) | 48 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-602](60/E-602_Panel_Schedules.dwg) | 79 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-603](60/E-603_Lighting_Schedules.dwg) | 52 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-604](60/E-604_Feeder_Equipment_Schedules.dwg) | 55 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-605](60/E-605_Standby_Controls_Riser.dwg) | 43 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [FA-101](60/FA-101_Fire_Alarm.dwg) | 62 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 27 | 41 in 11 blocks, 0 differ | yes, 10 block names listed | NYS-E-Monochrome.ctb |

## 90% set

Run 20261210-073435, AutoCAD 2027 Core Console, ACADVER 26.0. 19 of 19 sheets passed every check. Set PDF: [90pct_Electrical_Set.pdf](../milestones/90/90pct_Electrical_Set.pdf), 19 pages, 3.97 MB.

| Sheet | DWG | PDF | AUDIT when built | AUDIT reopened | X-BASE xref | Viewport, annotation scale | Annotative text | Blocks counted by AutoCAD | COUNT table | Plot style |
| --- | ---: | --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| [E-001](90/E-001_Symbols_Notes_Index.dwg) | 58 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-002](90/E-002_Contract_Scope.dwg) | 43 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [ES-101](90/ES-101_Electrical_Site_Plan.dwg) | 68 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:240, 1" = 20' | 17 | 40 in 11 blocks, 0 differ | yes, 10 block names listed | NYS-E-Monochrome.ctb |
| [ED-101](90/ED-101_Demolition_Plan.dwg) | 76 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 32 | 110 in 17 blocks, 0 differ | yes, 16 block names listed | NYS-E-Monochrome.ctb |
| [ED-601](90/ED-601_Existing_One-Line.dwg) | 46 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-101](90/E-101_Lighting_Plan.dwg) | 75 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 32 | 88 in 16 blocks, 0 differ | yes, 15 block names listed | NYS-E-Monochrome.ctb |
| [E-102](90/E-102_Power_Plan.dwg) | 73 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 30 | 114 in 15 blocks, 0 differ | yes, 14 block names listed | NYS-E-Monochrome.ctb |
| [E-103](90/E-103_Grounding_Bonding_Plan.dwg) | 60 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 27 | 23 in 9 blocks, 0 differ | yes, 8 block names listed | NYS-E-Monochrome.ctb |
| [E-104](90/E-104_Phasing_Temporary_Power.dwg) | 59 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 28 | 7 in 4 blocks, 0 differ | yes, 3 block names listed | NYS-E-Monochrome.ctb |
| [E-401](90/E-401_Electrical_Room.dwg) | 60 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:48, 1/4" = 1'-0" | 44 | 2 in 2 blocks, 0 differ | yes, 1 block names listed | NYS-E-Monochrome.ctb |
| [E-402](90/E-402_Repair_Bay.dwg) | 60 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:48, 1/4" = 1'-0" | 37 | 22 in 8 blocks, 0 differ | yes, 7 block names listed | NYS-E-Monochrome.ctb |
| [E-501](90/E-501_Electrical_Details.dwg) | 61 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-502](90/E-502_Fuel_Island_Details.dwg) | 55 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-601](90/E-601_One-Line.dwg) | 53 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-602](90/E-602_Panel_Schedules.dwg) | 80 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-603](90/E-603_Lighting_Schedules.dwg) | 54 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-604](90/E-604_Feeder_Equipment_Schedules.dwg) | 59 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-605](90/E-605_Standby_Controls_Riser.dwg) | 44 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [FA-101](90/FA-101_Fire_Alarm.dwg) | 62 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 27 | 41 in 11 blocks, 0 differ | yes, 10 block names listed | NYS-E-Monochrome.ctb |

## 100% set

Run 20261210-073435, AutoCAD 2027 Core Console, ACADVER 26.0. 19 of 19 sheets passed every check. Set PDF: [100pct_Electrical_Set.pdf](../milestones/100/100pct_Electrical_Set.pdf), 19 pages, 3.91 MB.

| Sheet | DWG | PDF | AUDIT when built | AUDIT reopened | X-BASE xref | Viewport, annotation scale | Annotative text | Blocks counted by AutoCAD | COUNT table | Plot style |
| --- | ---: | --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| [E-001](100/E-001_Symbols_Notes_Index.dwg) | 58 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-002](100/E-002_Contract_Scope.dwg) | 43 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [ES-101](100/ES-101_Electrical_Site_Plan.dwg) | 67 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:240, 1" = 20' | 16 | 39 in 10 blocks, 0 differ | yes, 9 block names listed | NYS-E-Monochrome.ctb |
| [ED-101](100/ED-101_Demolition_Plan.dwg) | 76 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 32 | 110 in 17 blocks, 0 differ | yes, 16 block names listed | NYS-E-Monochrome.ctb |
| [ED-601](100/ED-601_Existing_One-Line.dwg) | 46 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-101](100/E-101_Lighting_Plan.dwg) | 73 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 31 | 87 in 15 blocks, 0 differ | yes, 14 block names listed | NYS-E-Monochrome.ctb |
| [E-102](100/E-102_Power_Plan.dwg) | 70 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 27 | 111 in 14 blocks, 0 differ | yes, 13 block names listed | NYS-E-Monochrome.ctb |
| [E-103](100/E-103_Grounding_Bonding_Plan.dwg) | 59 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 26 | 22 in 8 blocks, 0 differ | yes, 7 block names listed | NYS-E-Monochrome.ctb |
| [E-104](100/E-104_Phasing_Temporary_Power.dwg) | 56 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 27 | 6 in 3 blocks, 0 differ | yes, 2 block names listed | NYS-E-Monochrome.ctb |
| [E-401](100/E-401_Electrical_Room.dwg) | 57 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:48, 1/4" = 1'-0" | 43 | 1 in 1 blocks, 0 differ | yes, 0 block names listed | NYS-E-Monochrome.ctb |
| [E-402](100/E-402_Repair_Bay.dwg) | 59 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:48, 1/4" = 1'-0" | 35 | 20 in 7 blocks, 0 differ | yes, 6 block names listed | NYS-E-Monochrome.ctb |
| [E-501](100/E-501_Electrical_Details.dwg) | 59 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-502](100/E-502_Fuel_Island_Details.dwg) | 55 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-601](100/E-601_One-Line.dwg) | 50 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-602](100/E-602_Panel_Schedules.dwg) | 78 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-603](100/E-603_Lighting_Schedules.dwg) | 56 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-604](100/E-604_Feeder_Equipment_Schedules.dwg) | 58 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [E-605](100/E-605_Standby_Controls_Riser.dwg) | 44 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | - | paper space only | 0 | - | - | NYS-E-Monochrome.ctb |
| [FA-101](100/FA-101_Fire_Alarm.dwg) | 62 KB | 1 p., 36 x 24 in. | 0 found, 0 fixed | 0 errors | loaded | 1:96, 1/8" = 1'-0" | 27 | 41 in 11 blocks, 0 differ | yes, 10 block names listed | NYS-E-Monochrome.ctb |
