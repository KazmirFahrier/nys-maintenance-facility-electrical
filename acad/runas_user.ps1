# Runs a .bat in the logged-in user's session (user "a") through a one-off scheduled task;
# accoreconsole fails when run as SYSTEM through the guest agent.
param([string]$Name, [string]$Bat, [string]$Log)
$a = New-ScheduledTaskAction -Execute 'cmd.exe' -Argument "/c `"`"$Bat`" > `"$Log`" 2>&1`""
$p = New-ScheduledTaskPrincipal -UserId 'a' -LogonType Interactive
Register-ScheduledTask -TaskName $Name -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskName $Name
"started $Name"
