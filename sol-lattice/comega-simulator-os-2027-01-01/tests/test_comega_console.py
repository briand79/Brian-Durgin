import hashlib
import re
import shutil
import subprocess
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
REPO = PKG.parents[1]
C_PKG = REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "lattice" / "code" / "PLANE_BASE_OMEGA_C_REST_2026-12-15"
BIN = PKG / "build" / "comega"


def build_console():
    r = subprocess.run(["make", "-C", str(PKG)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert BIN.exists()


def run_console(script):
    build_console()
    r = subprocess.run([str(BIN)], input=script, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def test_boot_banner_states_simulation():
    out = run_console("quit\n")
    assert "C OMEGA SIMULATOR OS" in out
    assert "SIMULATION MODE" in out
    assert "not a bootable replacement" in out
    assert "sol_bootloader_boot_simulation -> SOL_OK" in out
    assert "sol_bootloader_verify_real -> SOL_ERR_USER_SUPPLY" in out


def test_builtin_selftest_passes():
    build_console()
    r = subprocess.run([str(BIN), "--selftest"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    m = re.search(r"SELFTEST PASS checks=(\d+)", r.stdout)
    assert m and int(m.group(1)) >= 70


def test_named_nodes_and_posts():
    out = run_console("nodes\nquit\n")
    for name in ["Ecology 1", "Ecology 2", "Ecology 3", "Engineering 1", "Engineering 2",
                 "Indigenous Steward 1", "Indigenous Steward 2", "Agriculture 1",
                 "Agriculture 2", "Ethics", "At-Large", "All-Stop Authority",
                 "Ledger Anchor", "Cage Watch", "Succession Watch"]:
        assert name in out, name
    assert "non-voting" in out


def test_send_happy_path_uses_real_dispatch_and_ledger():
    out = run_console("send 100 2 nonce=5 hello lattice\nledger\nquit\n")
    assert "sol_os_make_envelope_simulation -> SOL_OK" in out
    assert "sol_os_dispatch_simulation -> SOL_OK" in out
    assert "delivered: ledger entry 0" in out
    assert "sol_ledger_verify" in out
    assert "chain verify: OK" in out


def test_both_required_refusals():
    out = run_console(
        "seal tampered\nsend 100 2 nonce=6 aead only\n"
        "seal ok\nsign missing\nsend 100 2 nonce=7 sig only\n"
        "sign invalid\nsend 100 2 nonce=8 bad sig\n"
        "sign valid\nledger\nquit\n")
    assert out.count("REFUSED send: both-required rule") == 3
    assert "Failed: AEAD" in out
    assert "Failed: ML-DSA-87" in out
    assert "ledger is empty" in out  # nothing refused was dispatched or ledgered


def test_laws_gate_and_address_refusals():
    out = run_console(
        "send 0 2 nonce=1 to sol\nsend 256 2 nonce=2 to loopback\n"
        "send 300 2 nonce=3 nowhere\ngate 9 100\ngate 2 100\nquit\n")
    assert "SOL_ERR_SOL" in out
    assert "SOL_ERR_LOOPBACK" in out
    assert "SOL_ERR_ACT" in out
    assert "gate OPEN: Law 2 (Signature) covers act 100" in out


def test_replay_refused_by_real_envelope():
    out = run_console("send 100 2 nonce=9 once\nsend 100 2 nonce=9 twice\nquit\n")
    assert "delivered: ledger entry 0" in out
    assert "SOL_ERR_REPLAY" in out


def test_quorum_below_seven_refused_at_seven_carried():
    script = "vote open motion a\n"
    script += "".join(f"vote cast {n} yes\n" for n in range(1, 7))
    script += "vote close\nvote open motion b\n"
    script += "".join(f"vote cast {n} yes\n" for n in range(1, 8))
    script += "vote close\nvote open motion c\nvote cast 14 yes\nvote close\nquit\n"
    out = run_console(script)
    assert "vote REFUSED: 6 of 11 approvals" in out
    assert "sol_hw_quorum_check -> SOL_ERR_STATE" in out
    assert "vote CARRIED: 7 of 11 approvals" in out
    assert "sol_hw_quorum_check -> SOL_OK" in out
    assert "non-voting Command post" in out


def test_all_stop_and_zeroize_state_changes():
    out = run_console(
        "allstop\nsend 100 2 nonce=1 while stopped\nboot\nzeroize\nstatus\nquit\n")
    assert "sol_plane_all_stop -> SOL_OK" in out
    assert "REFUSED send: all-stop is active" in out
    assert "sol_firmware_zeroize -> SOL_OK" in out
    assert "state ZEROIZED" in out
    assert "sol_firmware_start (after zeroize) -> SOL_ERR_STATE" in out


def test_keys_real_path_refuses_user_supply():
    out = run_console("keys\nquit\n")
    assert "sol_hw_sign_real -> SOL_ERR_USER_SUPPLY" in out
    assert "sol_hw_seal_real -> SOL_ERR_USER_SUPPLY" in out
    assert "hardware-born" in out


def test_succession_gate_refuses_without_congress():
    out = run_console("succession 11\nquit\n")
    assert "sol_law7_succession_gate -> SOL_ERR_USER_SUPPLY" in out


def test_existing_c_suites_unchanged_baselines(tmp_path):
    work = tmp_path / "cpkg"
    shutil.copytree(C_PKG, work)
    r1 = subprocess.run(["make", "-C", str(work), "test-c"], capture_output=True, text=True, timeout=300)
    assert "PASS test_sol_runner checks=315" in r1.stdout, r1.stdout + r1.stderr
    r2 = subprocess.run(["make", "-C", str(work), "test-plane"], capture_output=True, text=True, timeout=300)
    assert "PASS test_plane_base_omega checks=38" in r2.stdout, r2.stdout + r2.stderr


def test_c_package_byte_identical_to_manifest():
    manifest = (PKG / "tests" / "c_package_manifest.sha256").read_text().splitlines()
    assert len(manifest) == 24
    for line in manifest:
        digest, rel = line.split(None, 1)
        target = REPO / rel.strip()
        assert target.exists(), rel
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        assert actual == digest, f"C package file changed: {rel}"


def test_bundled_simulator_pages_match_published_sources():
    pairs = [
        (PKG / "simulators" / "sol-lattice-offline-simulator.html",
         REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "phone_simulator.html"),
        (PKG / "simulators" / "laptop-scenario.html",
         REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "laptop_scenario.html"),
        (PKG / "simulators" / "phone-simulator-omega-prime.html",
         REPO / "sol-lattice" / "sol-lattice-phone-simulator-pwa-2026-12-30" / "phone_simulator_omega_prime.html"),
    ]
    for bundled, source in pairs:
        assert bundled.read_bytes() == source.read_bytes(), bundled.name


def test_simulators_command_lists_all_bundled_and_hosted_pages():
    out = run_console("simulators\nquit\n")
    for name in (
        "simulators/sol-lattice-offline-simulator.html",
        "simulators/laptop-scenario.html",
        "simulators/phone-simulator-omega-prime.html",
        "https://briand79.github.io/Brian-Durgin/",
        "https://briand79.github.io/Brian-Durgin/laptop-scenario.html",
        "https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html",
    ):
        assert name in out, name


def test_readme_honesty_and_python_statement():
    readme = (PKG / "README.md").read_text()
    for phrase in ["simulator operating system", "not a bootable replacement",
                   "commands the model, not hardware", "byte-identical",
                   "Python implementation stays exactly as filed",
                   "neither modifies nor deletes"]:
        assert phrase in readme, phrase
    sim_readme = (PKG / "simulators" / "README.md").read_text()
    assert "sol-lattice-offline-simulator.html" in sim_readme
    assert "laptop-scenario.html" in sim_readme
    assert "phone-simulator-omega-prime.html" in sim_readme


def test_no_credit_lines():
    needle_a = "Code by " + "Clau" + "de"
    needle_b = "by " + "Clau" + "de"
    for path in PKG.rglob("*"):
        if path.is_file() and "build" not in path.parts and path.suffix in (".c", ".h", ".py", ".md", ".txt") \
                and path.name != "SHA256SUMS.txt" and "simulators" not in path.parts:
            text = path.read_text(errors="ignore")
            assert needle_a not in text, path
            assert needle_b not in text, path
