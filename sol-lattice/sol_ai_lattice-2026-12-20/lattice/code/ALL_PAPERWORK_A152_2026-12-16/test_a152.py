import os
import pathlib
import tempfile
import unittest

from a152_sim import (
    ML_DSA87,
    Ledger,
    audit_parts_csv,
    band_for_act,
    canonical_envelope,
    exhaustive_laws,
    exhaustive_quorum,
    fuzz_envelopes,
    validate_config,
    zero_barrier_observe,
)

def find_parts_csv():
    override = os.environ.get("SOL_AI_A152_PARTS_CSV")
    if override:
        return pathlib.Path(override)
    candidates = (
        pathlib.Path.home() / "workspace" / "your_files" / "PARTS_LIST_READY_2026-12-16" / "PARTS_LIST_READY_2026-12-16.csv",
        pathlib.Path(__file__).resolve().parent / "PARTS_LIST_READY_2026-12-16.csv",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]


PARTS = find_parts_csv()


class TestA152(unittest.TestCase):
    def test_parts_csv_override_is_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            parts = pathlib.Path(tmp) / "parts.csv"
            parts.write_text(
                "Qty_per_board_fitted,Qty_DNP_per_board\n1,2\n",
                encoding="utf-8",
            )
            previous = os.environ.get("SOL_AI_A152_PARTS_CSV")
            os.environ["SOL_AI_A152_PARTS_CSV"] = str(parts)
            try:
                self.assertEqual(find_parts_csv(), parts)
            finally:
                if previous is None:
                    os.environ.pop("SOL_AI_A152_PARTS_CSV", None)
                else:
                    os.environ["SOL_AI_A152_PARTS_CSV"] = previous

    def test_all_acts_one_band(self):
        seen = [band_for_act(act) for act in range(1, 256)]
        self.assertEqual(len(seen), 255)
        for bad in (0, 256, -1, 257):
            with self.assertRaises(ValueError):
                band_for_act(bad)

    def test_exhaustive_quorum(self):
        self.assertEqual(exhaustive_quorum(), (2048, 562))

    def test_exhaustive_laws(self):
        self.assertEqual(exhaustive_laws(), (512, 1))

    def test_envelope_ledger_replay(self):
        ledger = Ledger()
        envelope = canonical_envelope(1, 255, 1, b"paper", [8, 7, 9])
        ledger.append(envelope)
        self.assertTrue(ledger.verify())
        with self.assertRaises(ValueError):
            ledger.append(envelope)

    def test_envelope_refusals(self):
        for args in ((0, 1, 1, b"x", []), (1, 256, 1, b"x", []), (1, 2, -1, b"x", []), (1, 2, 1, b"x", [1, 1])):
            with self.assertRaises((TypeError, ValueError)):
                canonical_envelope(*args)

    def test_zero_barrier_no_control(self):
        for sector in ("water", "sewer", "trash", "gas", "housing",
                       "plants", "organics", "rocks", "atmosphere"):
            result = zero_barrier_observe(sector, 0)
            self.assertFalse(result["control"])
            self.assertEqual(result["mode"], "records_only")
        for sector in ("hospital", "police", "fire", "military",
                       "transport", "comms"):
            self.assertFalse(zero_barrier_observe(sector, 0)["control"])
        result = zero_barrier_observe("transport", 606)
        self.assertTrue(16 <= result["act"] <= 95)
        self.assertFalse(result["control"])
        with self.assertRaises(ValueError):
            zero_barrier_observe("power", 0)

    def test_config_guard(self):
        good = {"storage": "nvme", "stm32_runtime": "bare_metal", "gateway_254": "fail_closed", "keys": "USER_SUPPLY", "actions": []}
        self.assertEqual(validate_config(good), [])
        for action in ("quote", "order", "purchase", "flash", "deploy", "post", "keygen", "utility_control"):
            bad = dict(good, actions=[action])
            self.assertTrue(validate_config(bad), action)
        self.assertTrue(validate_config(dict(good, storage="quantum")))
        self.assertTrue(validate_config(dict(good, keys="generated")))

    def test_ml_dsa_sizes(self):
        self.assertEqual(ML_DSA87, {"public_key": 2592, "secret_key": 4896, "signature": 4627, "seed": 32})

    def test_parts_audit(self):
        if not os.path.isfile(PARTS):
            self.skipTest("A152 parts-list CSV is not staged: " + str(PARTS))
        self.assertEqual(audit_parts_csv(PARTS), {"lines": 41, "fitted_per_board": 170, "dnp_per_board": 5})

    def test_fuzz(self):
        accepted, refused = fuzz_envelopes(20000)
        self.assertEqual(accepted + refused, 20000)
        self.assertGreater(accepted, 0)
        self.assertGreater(refused, 0)


if __name__ == "__main__":
    unittest.main()
