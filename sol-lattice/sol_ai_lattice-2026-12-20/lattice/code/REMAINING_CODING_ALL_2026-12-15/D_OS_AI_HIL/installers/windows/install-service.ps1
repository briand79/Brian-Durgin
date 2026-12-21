param([switch]$Execute)
$ErrorActionPreference = 'Stop'
$ServiceName = 'PlaneOmegaPrime'
$DisplayName = 'Plane Omega Prime Node'
$BinaryPath = '"C:\Program Files\PlaneOmegaPrime\plane-omega-prime.exe" --config "C:\ProgramData\PlaneOmegaPrime\node.conf" --act 1 --service'
$ServiceAccount = 'NT SERVICE\PlaneOmegaPrime'
if (-not $Execute) {
  Write-Output 'DRY RUN: no service, firewall rule, account or file will be changed.'
  Write-Output "Would create service $ServiceName as $ServiceAccount"
  Write-Output "Would set binary path $BinaryPath"
  Write-Output 'Would add inbound UDP 50255 firewall rule scoped to USER_SUPPLY remote addresses'
  Write-Output 'Would restrict C:\ProgramData\PlaneOmegaPrime ACLs to SYSTEM, Administrators and the service account'
  exit 0
}
if (-not (Get-Service -Name $ServiceName -ErrorAction SilentlyContinue)) {
  New-Service -Name $ServiceName -DisplayName $DisplayName -BinaryPathName $BinaryPath -StartupType Automatic -Description 'Plane Omega Prime node. Observation and records only. No utility control.'
}
sc.exe config $ServiceName obj= $ServiceAccount | Out-Null
sc.exe failure $ServiceName reset= 86400 actions= restart/5000/restart/15000/restart/60000 | Out-Null
sc.exe failureflag $ServiceName 1 | Out-Null
sc.exe sidtype $ServiceName unrestricted | Out-Null
New-Item -ItemType Directory -Force -Path 'C:\ProgramData\PlaneOmegaPrime' | Out-Null
icacls 'C:\ProgramData\PlaneOmegaPrime' /inheritance:r /grant:r 'SYSTEM:(OI)(CI)F' 'Administrators:(OI)(CI)F' "$ServiceAccount`:(OI)(CI)M" | Out-Null
if (-not (Get-NetFirewallRule -DisplayName 'Plane Omega Prime UDP 50255' -ErrorAction SilentlyContinue)) {
  New-NetFirewallRule -DisplayName 'Plane Omega Prime UDP 50255' -Direction Inbound -Protocol UDP -LocalPort 50255 -RemoteAddress 'USER_SUPPLY' -Action Allow -Profile Private | Out-Null
}
if (-not [System.Diagnostics.EventLog]::SourceExists('PlaneOmegaPrime')) {
  New-EventLog -LogName Application -Source 'PlaneOmegaPrime'
}
Write-Output 'Installed. Service is not started by this script; the operator starts it after enrolling USER_SUPPLY credentials and keys.'
