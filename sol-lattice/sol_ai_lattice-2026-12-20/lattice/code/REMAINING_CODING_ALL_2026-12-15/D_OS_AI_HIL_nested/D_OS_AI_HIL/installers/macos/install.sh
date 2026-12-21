set -eu
DRY_RUN=1
for arg in "$@"; do if [ "$arg" = "--execute" ]; then DRY_RUN=0; fi; done
if [ "$DRY_RUN" = "1" ]; then
  echo 'DRY RUN: no user, file, plist or launchd state will be changed.'
  echo 'Would install /Library/LaunchDaemons/com.planeomegaprime.node.plist with mode 0644 root:wheel,'
  echo 'validate with plutil -lint, create data and log directories mode 0700,'
  echo 'and leave the daemon unloaded until the operator enrolls USER_SUPPLY credentials and keys.'
  exit 0
fi
install -d -m 0700 '/Library/Application Support/PlaneOmegaPrime' /Library/Logs/PlaneOmegaPrime
install -m 0644 -o root -g wheel com.planeomegaprime.node.plist /Library/LaunchDaemons/com.planeomegaprime.node.plist
plutil -lint /Library/LaunchDaemons/com.planeomegaprime.node.plist
echo 'Installed unloaded. Operator bootstraps after enrolling USER_SUPPLY credentials and keys.'
