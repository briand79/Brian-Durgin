param([switch]$Execute,[switch]$RemoveData)
$ErrorActionPreference = 'Stop'
if (-not $Execute) {
  Write-Output 'DRY RUN: nothing will be stopped, removed or deleted.'
  Write-Output 'Would stop and delete service PlaneOmegaPrime and its UDP 50255 firewall rule.'
  Write-Output 'Data under C:\ProgramData\PlaneOmegaPrime is kept unless -RemoveData is also given.'
  exit 0
}
Stop-Service -Name 'PlaneOmegaPrime' -Force -ErrorAction SilentlyContinue
sc.exe delete PlaneOmegaPrime | Out-Null
Remove-NetFirewallRule -DisplayName 'Plane Omega Prime UDP 50255' -ErrorAction SilentlyContinue
if ($RemoveData) { Remove-Item -Recurse -Force 'C:\ProgramData\PlaneOmegaPrime' }
