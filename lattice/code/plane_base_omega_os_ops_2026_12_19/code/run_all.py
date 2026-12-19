import subprocess
import sys
result = subprocess.run([sys.executable, "-m", "unittest", "test_plane_base_omega_ops", "-v"])
raise SystemExit(result.returncode)
