# Install or update the private dashboard on this Windows/WSL host.
# Run from PowerShell. Tailscale must already be connected.
[CmdletBinding()]
param(
    [string]$Distribution = 'Ubuntu-24.04',
    [string]$Repository = '/home/maxtalwar/agent-world'
)
$ErrorActionPreference = 'Stop'
$taskName = 'Agent World Leaderboard'
$wsl = "$env:WINDIR\System32\wsl.exe"
$tailscale = "$env:ProgramFiles\Tailscale\tailscale.exe"
# Copy a standalone app release so switching Git branches cannot remove it.
$install = @'
from pathlib import Path
import shutil
root = Path.cwd()
target = root / ".local/leaderboard-app"
package = root / "agent_world"
target.mkdir(parents=True, exist_ok=True)
for pattern in ("leaderboard*.py", "astra_pricing.py", "gemini_pricing.py", "muse_pricing.py",
                "benchmark_defaults.py", "benchmark_acceptance.py", "run_state.py", "capability_reanalysis.py", "world_viewer.py"):
    for module in package.glob(pattern):
        shutil.copy2(module, target)
shutil.copy2(root / "scripts/serve-leaderboard", target / "serve-leaderboard")
shutil.copytree(package / "static", target / "static", dirs_exist_ok=True)
'@
& $wsl -d $Distribution --cd $Repository --exec python3 -c $install
if ($LASTEXITCODE) { throw 'Could not install the leaderboard release.' }
$tailnet = (& $tailscale status --json | ConvertFrom-Json)
$existingSettings = (& $wsl -d $Distribution --cd $Repository --exec python3 -c "import json,pathlib; p=pathlib.Path('.local/leaderboard-settings.json'); print(p.read_text() if p.exists() else '{}')") | ConvertFrom-Json
# Codex desktop updates drop the binary from PATH; the launcher recovers a recorded path itself.
$supervisor = (Get-Command codex -ErrorAction SilentlyContinue).Source
$supervisorWsl = if ($supervisor) { (& $wsl -d $Distribution --exec wslpath -u $supervisor).Trim() } else { $existingSettings.supervisor_binary }
if (-not $supervisorWsl) { throw 'No Codex binary found on PATH or in existing settings.' }
$settingsJson = @{
    launch_enabled = $true
    event_monitor_enabled = $true
    monitor_thread_id = $existingSettings.monitor_thread_id
    supervisor_binary = $supervisorWsl
    allowed_hosts = @($tailnet.Self.DNSName.TrimEnd('.'), $tailnet.Self.HostName.ToLower())
} | ConvertTo-Json -Compress
$settingsJson | & $wsl -d $Distribution --cd $Repository --exec python3 -c "import sys,pathlib,json; v=json.load(sys.stdin); pathlib.Path('.local/leaderboard-settings.json').write_text(json.dumps(v))"
if ($LASTEXITCODE) { throw 'Could not configure the benchmark launcher.' }
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing) { Stop-ScheduledTask -TaskName $taskName }
# Task Scheduler owns the foreground WSL process; it survives the Codex task.
$run = "& '$wsl' -d '$Distribution' --cd '$Repository' --exec /bin/bash '$Repository/.local/leaderboard-app/serve-leaderboard' '$Repository' '$Repository/.local/leaderboard-app/leaderboard.py'; exit " + '$LASTEXITCODE'
$action = New-ScheduledTaskAction -Execute "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe" -Argument ("-NoProfile -NonInteractive -WindowStyle Hidden -Command " + '"' + $run + '"')
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $user
# Restart-on-failure does not cover every stopped/terminated task. Reassert
# availability periodically; IgnoreNew leaves an already-running server alone.
$recoveryTrigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($trigger, $recoveryTrigger) -Principal $principal -Settings $settings -Description 'Private Agent World leaderboard. Starts at sign-in, restarts on failure, and recovers stopped tasks every five minutes.' -Force | Out-Null
Start-ScheduledTask -TaskName $taskName
& $tailscale serve --bg --http=8091 http://127.0.0.1:8091
if ($LASTEXITCODE) { throw 'The app is installed, but the Tailscale route could not be configured.' }
Write-Output 'Leaderboard installed. Task: Agent World Leaderboard. Port: 8091.'
