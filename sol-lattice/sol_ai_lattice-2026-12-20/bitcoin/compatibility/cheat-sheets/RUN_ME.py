"""Run the Bitcoin prototype tests without connecting to a live node."""

import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[5]
TESTS = ROOT / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "bitcoin" / "code"


def main():
    if not TESTS.is_dir():
        print(f"Bitcoin test folder not found: {TESTS}", file=sys.stderr)
        return 1
    environment = os.environ.copy()
    environment.pop("SOL_AI_SIGNET_LIVE", None)
    print("Running Bitcoin prototype tests with mocked RPC; live Signet is disabled.",
          flush=True)
    print("If dependencies are missing, follow "
          "sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/compatibility/"
          "cheat-sheets/START_HERE.md.",
          flush=True)
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(TESTS),
         "-p", "test_*.py", "-v"],
        cwd=ROOT, env=environment,
    ).returncode


if __name__ == "__main__":
    sys.exit(main())
