import plistlib
from dataclasses import dataclass,field
from core import Refused,UDP_PORT,require_addressable
SERVICE_NAME="plane-omega-prime"
DISPLAY_NAME="Plane Omega Prime Node"
@dataclass(frozen=True)
class ServiceConfig:
    act:int=1
    binary_path:str="USER_SUPPLY"
    config_path:str="USER_SUPPLY"
    user:str="planeomega"
    udp_port:int=UDP_PORT
    def validate(self):
        require_addressable(self.act)
        if self.udp_port!=UDP_PORT:
            raise Refused("UDP port of record is 50255")
        if not self.user or self.user in ("root","Administrator","SYSTEM","LocalSystem"):
            raise Refused("service must run as a dedicated unprivileged account")
        return True
    def resolved_binary(self,default):
        return default if self.binary_path=="USER_SUPPLY" else self.binary_path
    def resolved_config(self,default):
        return default if self.config_path=="USER_SUPPLY" else self.config_path
def systemd_unit(config=None):
    config=config or ServiceConfig()
    config.validate()
    binary=config.resolved_binary("/opt/plane-omega-prime/bin/plane-omega-prime")
    conf=config.resolved_config("/etc/plane-omega-prime/node.conf")
    lines=[
        "[Unit]",
        "Description="+DISPLAY_NAME,
        "Documentation=Plane Omega Prime operator runbook USER_SUPPLY",
        "After=network-online.target",
        "Wants=network-online.target",
        "",
        "[Service]",
        "Type=notify",
        "ExecStart="+binary+" --config "+conf+" --act "+str(config.act),
        "User="+config.user,
        "Group="+config.user,
        "EnvironmentFile=-/etc/plane-omega-prime/credentials.env",
        "StateDirectory=plane-omega-prime",
        "LogsDirectory=plane-omega-prime",
        "RuntimeDirectory=plane-omega-prime",
        "UMask=0077",
        "Restart=on-failure",
        "RestartSec=5s",
        "WatchdogSec=30s",
        "TimeoutStopSec=20s",
        "KillSignal=SIGTERM",
        "NoNewPrivileges=true",
        "PrivateTmp=true",
        "PrivateDevices=true",
        "ProtectSystem=strict",
        "ProtectHome=true",
        "ProtectKernelTunables=true",
        "ProtectKernelModules=true",
        "ProtectKernelLogs=true",
        "ProtectControlGroups=true",
        "ProtectClock=true",
        "ProtectHostname=true",
        "ProtectProc=invisible",
        "ProcSubset=pid",
        "LockPersonality=true",
        "MemoryDenyWriteExecute=true",
        "RestrictRealtime=true",
        "RestrictSUIDSGID=true",
        "RemoveIPC=true",
        "CapabilityBoundingSet=",
        "AmbientCapabilities=",
        "SystemCallArchitectures=native",
        "SystemCallFilter=@system-service",
        "SystemCallErrorNumber=EPERM",
        "RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX",
        "IPAddressDeny=any",
        "IPAddressAllow=USER_SUPPLY",
        "ReadWritePaths=/var/lib/plane-omega-prime /var/log/plane-omega-prime",
        "LimitNOFILE=4096",
        "TasksMax=64",
        "MemoryMax=USER_SUPPLY",
        "",
        "[Install]",
        "WantedBy=multi-user.target",
        "",
    ]
    return "\n".join(lines)
def launchd_plist(config=None):
    config=config or ServiceConfig()
    config.validate()
    binary=config.resolved_binary("/opt/plane-omega-prime/bin/plane-omega-prime")
    conf=config.resolved_config("/Library/Application Support/PlaneOmegaPrime/node.conf")
    payload={
        "Label":"com.planeomegaprime.node",
        "ProgramArguments":[binary,"--config",conf,"--act",str(config.act)],
        "UserName":config.user,
        "GroupName":config.user,
        "WorkingDirectory":"/Library/Application Support/PlaneOmegaPrime",
        "RunAtLoad":False,
        "KeepAlive":{"SuccessfulExit":False,"Crashed":True},
        "ThrottleInterval":10,
        "ProcessType":"Background",
        "StandardOutPath":"/Library/Logs/PlaneOmegaPrime/node.out.log",
        "StandardErrorPath":"/Library/Logs/PlaneOmegaPrime/node.err.log",
        "EnvironmentVariables":{"PLANE_OMEGA_ACT":str(config.act),"PLANE_OMEGA_UDP_PORT":str(UDP_PORT),"PLANE_OMEGA_CREDENTIAL_SOURCE":"USER_SUPPLY"},
        "SoftResourceLimits":{"NumberOfFiles":4096,"NumberOfProcesses":64},
        "HardResourceLimits":{"NumberOfFiles":8192,"NumberOfProcesses":128},
        "Umask":63,
        "ExitTimeOut":20,
    }
    return plistlib.dumps(payload,fmt=plistlib.FMT_XML,sort_keys=True).decode()
def windows_install_script(config=None):
    config=config or ServiceConfig()
    config.validate()
    binary=config.resolved_binary(r"C:\Program Files\PlaneOmegaPrime\plane-omega-prime.exe")
    conf=config.resolved_config(r"C:\ProgramData\PlaneOmegaPrime\node.conf")
    lines=[
        "param([switch]$Execute)",
        "$ErrorActionPreference = 'Stop'",
        "$ServiceName = 'PlaneOmegaPrime'",
        "$DisplayName = '"+DISPLAY_NAME+"'",
        "$BinaryPath = '\""+binary+"\" --config \""+conf+"\" --act "+str(config.act)+" --service'",
        "$ServiceAccount = 'NT SERVICE\\PlaneOmegaPrime'",
        "if (-not $Execute) {",
        "  Write-Output 'DRY RUN: no service, firewall rule, account or file will be changed.'",
        "  Write-Output \"Would create service $ServiceName as $ServiceAccount\"",
        "  Write-Output \"Would set binary path $BinaryPath\"",
        "  Write-Output 'Would add inbound UDP 50255 firewall rule scoped to USER_SUPPLY remote addresses'",
        "  Write-Output 'Would restrict C:\\ProgramData\\PlaneOmegaPrime ACLs to SYSTEM, Administrators and the service account'",
        "  exit 0",
        "}",
        "if (-not (Get-Service -Name $ServiceName -ErrorAction SilentlyContinue)) {",
        "  New-Service -Name $ServiceName -DisplayName $DisplayName -BinaryPathName $BinaryPath -StartupType Automatic -Description 'Plane Omega Prime node. Observation and records only. No utility control.'",
        "}",
        "sc.exe config $ServiceName obj= $ServiceAccount | Out-Null",
        "sc.exe failure $ServiceName reset= 86400 actions= restart/5000/restart/15000/restart/60000 | Out-Null",
        "sc.exe failureflag $ServiceName 1 | Out-Null",
        "sc.exe sidtype $ServiceName unrestricted | Out-Null",
        "New-Item -ItemType Directory -Force -Path 'C:\\ProgramData\\PlaneOmegaPrime' | Out-Null",
        "icacls 'C:\\ProgramData\\PlaneOmegaPrime' /inheritance:r /grant:r 'SYSTEM:(OI)(CI)F' 'Administrators:(OI)(CI)F' \"$ServiceAccount`:(OI)(CI)M\" | Out-Null",
        "if (-not (Get-NetFirewallRule -DisplayName 'Plane Omega Prime UDP 50255' -ErrorAction SilentlyContinue)) {",
        "  New-NetFirewallRule -DisplayName 'Plane Omega Prime UDP 50255' -Direction Inbound -Protocol UDP -LocalPort 50255 -RemoteAddress 'USER_SUPPLY' -Action Allow -Profile Private | Out-Null",
        "}",
        "if (-not [System.Diagnostics.EventLog]::SourceExists('PlaneOmegaPrime')) {",
        "  New-EventLog -LogName Application -Source 'PlaneOmegaPrime'",
        "}",
        "Write-Output 'Installed. Service is not started by this script; the operator starts it after enrolling USER_SUPPLY credentials and keys.'",
        "",
    ]
    return "\r\n".join(lines)
def windows_uninstall_script():
    lines=[
        "param([switch]$Execute,[switch]$RemoveData)",
        "$ErrorActionPreference = 'Stop'",
        "if (-not $Execute) {",
        "  Write-Output 'DRY RUN: nothing will be stopped, removed or deleted.'",
        "  Write-Output 'Would stop and delete service PlaneOmegaPrime and its UDP 50255 firewall rule.'",
        "  Write-Output 'Data under C:\\ProgramData\\PlaneOmegaPrime is kept unless -RemoveData is also given.'",
        "  exit 0",
        "}",
        "Stop-Service -Name 'PlaneOmegaPrime' -Force -ErrorAction SilentlyContinue",
        "sc.exe delete PlaneOmegaPrime | Out-Null",
        "Remove-NetFirewallRule -DisplayName 'Plane Omega Prime UDP 50255' -ErrorAction SilentlyContinue",
        "if ($RemoveData) { Remove-Item -Recurse -Force 'C:\\ProgramData\\PlaneOmegaPrime' }",
        "",
    ]
    return "\r\n".join(lines)
def linux_install_script():
    lines=[
        "set -eu",
        "DRY_RUN=1",
        "for arg in \"$@\"; do if [ \"$arg\" = \"--execute\" ]; then DRY_RUN=0; fi; done",
        "if [ \"$DRY_RUN\" = \"1\" ]; then",
        "  echo 'DRY RUN: no user, file, unit or firewall state will be changed.'",
        "  echo 'Would create system user planeomega, install /etc/systemd/system/plane-omega-prime.service,'",
        "  echo 'create /etc/plane-omega-prime with mode 0700, run systemd-analyze verify, daemon-reload,'",
        "  echo 'and leave the service disabled until the operator enrolls USER_SUPPLY credentials and keys.'",
        "  exit 0",
        "fi",
        "id planeomega >/dev/null 2>&1 || useradd --system --home-dir /var/lib/plane-omega-prime --shell /usr/sbin/nologin planeomega",
        "install -d -m 0700 -o planeomega -g planeomega /etc/plane-omega-prime /var/lib/plane-omega-prime /var/log/plane-omega-prime",
        "install -m 0644 plane-omega-prime.service /etc/systemd/system/plane-omega-prime.service",
        "systemd-analyze verify /etc/systemd/system/plane-omega-prime.service",
        "systemctl daemon-reload",
        "echo 'Installed disabled. Operator enables after enrolling USER_SUPPLY credentials and keys.'",
        "",
    ]
    return "\n".join(lines)
def macos_install_script():
    lines=[
        "set -eu",
        "DRY_RUN=1",
        "for arg in \"$@\"; do if [ \"$arg\" = \"--execute\" ]; then DRY_RUN=0; fi; done",
        "if [ \"$DRY_RUN\" = \"1\" ]; then",
        "  echo 'DRY RUN: no user, file, plist or launchd state will be changed.'",
        "  echo 'Would install /Library/LaunchDaemons/com.planeomegaprime.node.plist with mode 0644 root:wheel,'",
        "  echo 'validate with plutil -lint, create data and log directories mode 0700,'",
        "  echo 'and leave the daemon unloaded until the operator enrolls USER_SUPPLY credentials and keys.'",
        "  exit 0",
        "fi",
        "install -d -m 0700 '/Library/Application Support/PlaneOmegaPrime' /Library/Logs/PlaneOmegaPrime",
        "install -m 0644 -o root -g wheel com.planeomegaprime.node.plist /Library/LaunchDaemons/com.planeomegaprime.node.plist",
        "plutil -lint /Library/LaunchDaemons/com.planeomegaprime.node.plist",
        "echo 'Installed unloaded. Operator bootstraps after enrolling USER_SUPPLY credentials and keys.'",
        "",
    ]
    return "\n".join(lines)
HARDENING_REQUIREMENTS={
    "linux":("NoNewPrivileges=true","ProtectSystem=strict","PrivateTmp=true","CapabilityBoundingSet=","MemoryDenyWriteExecute=true","SystemCallFilter=@system-service","UMask=0077","IPAddressDeny=any"),
    "macos":("com.planeomegaprime.node","RunAtLoad","KeepAlive","ThrottleInterval","Umask"),
    "windows":("DRY RUN","NT SERVICE","sc.exe failure","icacls","LocalPort 50255","USER_SUPPLY"),
}
def hardening_check(os_family,content):
    if os_family not in HARDENING_REQUIREMENTS:
        raise Refused("unknown OS family")
    missing=[item for item in HARDENING_REQUIREMENTS[os_family] if item not in content]
    return {"os_family":os_family,"passed":not missing,"missing":missing}
@dataclass
class InstallPlan:
    os_family:str
    steps:list=field(default_factory=list)
    dry_run:bool=True
    def apply(self):
        raise Refused("install apply is operator-run on the target machine, never from this package")
def install_plan(os_family,config=None):
    config=config or ServiceConfig()
    config.validate()
    plans={
        "linux":["render systemd unit","systemd-analyze verify","create dedicated user planeomega","install unit mode 0644","daemon-reload","leave disabled pending USER_SUPPLY enrollment"],
        "macos":["render launchd plist","plutil -lint","install plist root:wheel mode 0644","create data and log directories mode 0700","leave unloaded pending USER_SUPPLY enrollment"],
        "windows":["render PowerShell installer","run installer without -Execute for dry run","operator reviews plan","operator reruns with -Execute","leave service stopped pending USER_SUPPLY enrollment"],
    }
    if os_family not in plans:
        raise Refused("unknown OS family")
    return InstallPlan(os_family,list(plans[os_family]),True)
def render_all(config=None):
    return {
        "linux/plane-omega-prime.service":systemd_unit(config),
        "linux/install.sh":linux_install_script(),
        "macos/com.planeomegaprime.node.plist":launchd_plist(config),
        "macos/install.sh":macos_install_script(),
        "windows/install-service.ps1":windows_install_script(config),
        "windows/uninstall-service.ps1":windows_uninstall_script(),
    }
