import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "storage"))
import sol_storage as S

class ConfigPlan(unittest.TestCase):
    def test_default_nvme(self):
        c = S.StorageConfig(); self.assertEqual(c.medium, "nvme"); c.validate()
    def test_emmc_selectable(self): S.StorageConfig(medium="emmc").validate()
    def test_quantum_drive_refused(self):
        with self.assertRaises(ValueError): S.StorageConfig(medium="quantum").validate()
    def test_key_must_be_user_supply(self):
        with self.assertRaises(S.RefusedError): S.StorageConfig(key_source="baked-in").validate()
    def test_partition_plan_ro_and_ab(self):
        plan = {p["name"]: p for p in S.partition_plan(S.StorageConfig())}
        self.assertEqual(plan["system_a"]["options"], "ro")
        self.assertEqual(plan["system_b"]["slot"], "B")
        self.assertTrue(plan["ledger"]["encrypted"]); self.assertIn("sync", plan["ledger"]["options"])
        self.assertNotIn("/dev/", json.dumps(plan))
    def test_luks_plan_dry_only(self):
        cmds = S.luks_plan(S.StorageConfig())
        self.assertTrue(all(c[0] == "cryptsetup" for c in cmds))
        self.assertTrue(any("luks2" in c and "argon2id" in c for c in cmds))
        with self.assertRaises(S.RefusedError): S.luks_plan(S.StorageConfig(), execute=True)
    def test_secure_erase_refuses_real_and_execute(self):
        plan = S.secure_erase_plan(S.StorageConfig(), "temp-target")
        self.assertTrue(plan["dry_run"]); self.assertFalse(plan["executed"])
        with self.assertRaises(S.RefusedError): S.secure_erase_plan(S.StorageConfig(), "/dev/nvme0n1")
        with self.assertRaises(S.RefusedError): S.secure_erase_plan(S.StorageConfig(), "x", execute=True)
        emmc = S.secure_erase_plan(S.StorageConfig(medium="emmc"), "x")
        self.assertEqual(emmc["steps"][0][0], "mmc")

class Slots(unittest.TestCase):
    def setUp(self): self.td = tempfile.TemporaryDirectory(); self.sm = S.SlotManager(self.td.name)
    def tearDown(self): self.td.cleanup()
    def test_stage_boot_confirm(self):
        self.assertEqual(self.sm.stage_update(2, b"image-v2"), "B")
        self.assertTrue(self.sm.verify_pending()); self.assertEqual(self.sm.boot_pending(), "B")
        self.assertEqual(self.sm.confirm_good(), "B")
        self.assertEqual(self.sm.state.anti_rollback_floor, 2)
    def test_anti_rollback(self):
        self.sm.stage_update(2, b"v2"); self.sm.boot_pending(); self.sm.confirm_good()
        with self.assertRaises(S.RefusedError): self.sm.stage_update(2, b"v2-again")
        with self.assertRaises(S.RefusedError): self.sm.stage_update(1, b"v1")
    def test_failed_boot_rolls_back(self):
        self.sm.stage_update(2, b"v2")
        for _ in range(3): self.assertEqual(self.sm.boot_pending(), "B")
        self.assertEqual(self.sm.boot_pending(), "A")
        self.assertIsNone(self.sm.state.pending)
    def test_corrupt_pending_refused(self):
        self.sm.stage_update(2, b"v2")
        (Path(self.td.name) / "system_b.img").write_bytes(b"tampered")
        with self.assertRaises(S.RefusedError): self.sm.boot_pending()
        self.assertEqual(self.sm.state.active, "A")
    def test_state_persists(self):
        self.sm.stage_update(2, b"v2"); self.sm.boot_pending(); self.sm.confirm_good()
        again = S.SlotManager(self.td.name)
        self.assertEqual((again.state.active, again.state.anti_rollback_floor), ("B", 2))

class Journal(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.path = Path(self.td.name) / "ledger.journal"
        self.j = S.LedgerJournal(self.path)
    def tearDown(self): self.td.cleanup()
    def test_append_chain_verify(self):
        self.j.append({"act": 1, "event": "boot"}); self.j.append({"act": 2, "event": "tick"})
        self.assertTrue(self.j.verify()); self.assertEqual(len(self.j.records), 2)
    def test_control_scada_refused(self):
        with self.assertRaises(S.RefusedError): self.j.append({"scada": True})
        with self.assertRaises(S.RefusedError): self.j.append({"control": True})
    def test_power_loss_torn_tail(self):
        self.j.append({"n": 1}); self.j.append({"n": 2})
        with open(self.path, "ab") as f: f.write(b'{"index": 2, "previous": "abc')
        j2 = S.LedgerJournal(self.path)
        self.assertEqual(len(j2.records), 2); self.assertTrue(j2.verify())
        j2.append({"n": 3}); self.assertTrue(j2.verify()); self.assertEqual(len(j2.records), 3)
    def test_power_loss_corrupt_tail_dropped(self):
        self.j.append({"n": 1})
        with open(self.path, "a") as f: f.write(json.dumps(
            {"index": 1, "previous": "f" * 64, "digest": "e" * 64, "record": {"n": 2}}) + "\n")
        r = S.LedgerJournal(self.path).last_recovery
        self.assertEqual(len(r["records"]), 1); self.assertGreater(r["dropped_bytes"], 0)
    def test_reopen_committed_survive(self):
        for n in range(5): self.j.append({"n": n})
        self.assertEqual(len(S.LedgerJournal(self.path).records), 5)
    def test_real_device_refused(self):
        with self.assertRaises(S.RefusedError): S.LedgerJournal("/dev/nvme0n1")

class BackupRestore(unittest.TestCase):
    def test_drill_roundtrip_and_corruption(self):
        with tempfile.TemporaryDirectory() as td:
            src, bak, dst = Path(td)/"src", Path(td)/"bak", Path(td)/"dst"
            (src/"sub").mkdir(parents=True)
            (src/"a.txt").write_text("alpha"); (src/"sub"/"b.txt").write_text("beta")
            self.assertEqual(S.backup_tree(src, bak)["files"], 2)
            self.assertEqual(S.restore_tree(bak, dst)["restored"], 2)
            self.assertEqual((dst/"sub"/"b.txt").read_text(), "beta")
            (bak/"a.txt").write_text("corrupt")
            with self.assertRaises(S.RefusedError): S.restore_tree(bak, Path(td)/"dst2")
            with self.assertRaises(S.RefusedError): S.backup_tree(src, bak)

class Smart(unittest.TestCase):
    def test_nvme_json_ok_warn_critical(self):
        ok = S.parse_nvme_smart({"temperature": 313, "percent_used": 10, "avail_spare": 100,
                                 "media_errors": 0, "critical_warning": 0, "power_on_hours": 100})
        self.assertEqual((ok.status, ok.temperature_c), ("ok", 40))
        warn = S.parse_nvme_smart({"temperature": 345, "percent_used": 85, "avail_spare": 20,
                                   "media_errors": 0, "critical_warning": 0})
        self.assertEqual(warn.status, "warn"); self.assertEqual(len(warn.reasons), 3)
        crit = S.parse_nvme_smart({"temperature": 360, "percent_used": 99, "avail_spare": 5,
                                   "media_errors": 2, "critical_warning": 1})
        self.assertEqual(crit.status, "critical")
    def test_smartctl_and_text(self):
        r = S.parse_smartctl({"temperature": {"current": 41}, "smart_status": {"passed": True},
                              "power_on_time": {"hours": 500}})
        self.assertEqual((r.medium, r.status), ("emmc", "ok"))
        bad = S.parse_smartctl({"smart_status": {"passed": False}})
        self.assertEqual(bad.status, "critical")
        t = S.parse_smart_text("critical_warning : 0\ntemperature : 313\n"
                               "available spare : 100%\npercentage used : 12%\n"
                               "media and data integrity errors : 0\npower on hours : 1,000\n")
        self.assertEqual((t.status, t.temperature_c, t.wear_percent_used), ("ok", 40, 12))

class Scripts(unittest.TestCase):
    SCRIPTS = ["luks_setup.sh", "readonly_system.sh", "ab_update.sh",
               "backup_restore_drill.sh", "smart_health.sh", "secure_erase_allstop.sh"]
    def run_sh(self, name, *args, medium="nvme"):
        shell = shutil.which("sh")
        if shell is None:
            raise unittest.SkipTest("POSIX sh is required for shell-script tests")
        env = dict(os.environ, MEDIUM=medium)
        return subprocess.run([shell, str(ROOT/"scripts"/name), *args],
                              capture_output=True, text=True,
                              env=env)
    def test_dry_run_ok_both_media(self):
        for name in self.SCRIPTS:
            for medium in ("nvme", "emmc"):
                r = self.run_sh(name, "--dry-run", medium=medium)
                self.assertEqual(r.returncode, 0, f"{name} {medium}: {r.stderr}")
                self.assertIn("DRY-RUN", r.stdout)
    def test_execute_and_device_refused(self):
        for name in self.SCRIPTS:
            self.assertEqual(self.run_sh(name, "--execute").returncode, 3, name)
            self.assertEqual(self.run_sh(name, "--dry-run", "/dev/nvme0n1").returncode, 3, name)
            self.assertEqual(self.run_sh(name).returncode, 3, name)

if __name__ == "__main__":
    unittest.main(verbosity=2)
