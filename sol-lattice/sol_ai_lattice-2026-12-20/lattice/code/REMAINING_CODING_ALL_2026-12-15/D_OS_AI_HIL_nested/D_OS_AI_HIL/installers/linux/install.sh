set -eu
DRY_RUN=1
for arg in "$@"; do if [ "$arg" = "--execute" ]; then DRY_RUN=0; fi; done
if [ "$DRY_RUN" = "1" ]; then
  echo 'DRY RUN: no user, file, unit or firewall state will be changed.'
  echo 'Would create system user planeomega, install /etc/systemd/system/plane-omega-prime.service,'
  echo 'create /etc/plane-omega-prime with mode 0700, run systemd-analyze verify, daemon-reload,'
  echo 'and leave the service disabled until the operator enrolls USER_SUPPLY credentials and keys.'
  exit 0
fi
id planeomega >/dev/null 2>&1 || useradd --system --home-dir /var/lib/plane-omega-prime --shell /usr/sbin/nologin planeomega
install -d -m 0700 -o planeomega -g planeomega /etc/plane-omega-prime /var/lib/plane-omega-prime /var/log/plane-omega-prime
install -m 0644 plane-omega-prime.service /etc/systemd/system/plane-omega-prime.service
systemd-analyze verify /etc/systemd/system/plane-omega-prime.service
systemctl daemon-reload
echo 'Installed disabled. Operator enables after enrolling USER_SUPPLY credentials and keys.'
