import ast
import io
import math
import os
import sys
import tokenize
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a125_hold_timer as a

HERE = Path(__file__).resolve().parent
REFERENCE = Path(os.environ.get(
    "A125_REFERENCE_PHT",
    str(HERE.parent.parent / "lattice" / "code" / "verified-fixes-2026-12-19" / "negative-test" / "planetary_hold_timer.py"),
))
DOLLAR = chr(36)


def ratios(**changes):
    values = {key: 1.0 for key in a.SECTORS}
    values.update(changes)
    return values


def hygiene(path):
    source = path.read_text(encoding="utf-8")
    comments = [t for t in tokenize.generate_tokens(io.StringIO(source).readline) if t.type == tokenize.COMMENT]
    tree = ast.parse(source)
    docstrings = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node, clean=False) is not None:
                docstrings += 1
    return len(comments), docstrings, source.count(DOLLAR), source


class OmegaConstants(unittest.TestCase):
    def test_omega_values(self):
        self.assertEqual(a.OMEGA_SR, 4.0 * math.pi)
        self.assertEqual(a.PSI0_HZ, 1000.0)
        self.assertEqual(a.GAMMA_SYNC, 0.05)
        self.assertEqual(a.TAU_SYNC_S, 20.0)
        self.assertEqual(a.ELL0_M, 1.0)

    def test_lattice_constants(self):
        self.assertEqual(a.UDP_PORT, 50255)
        self.assertEqual(a.SOL_NODE, 0)
        self.assertEqual(a.SCIENCE_NODE, 255)
        self.assertEqual((a.QUORUM_REQUIRED, a.QUORUM_SEATS), (7, 11))

    def test_omega_wrapper(self):
        w = a.omega_constants()
        self.assertEqual(w["omega_sr"], 4.0 * math.pi)
        self.assertEqual(w["psi0_hz"], 1000.0)
        self.assertEqual(w["gamma_sync"], 0.05)
        self.assertEqual(w["tau_sync_s"], 20.0)
        self.assertEqual(w["ell0_m"], 1.0)

    def test_policy_defaults(self):
        self.assertEqual((a.TRIP_LIMIT, a.RESET_LIMIT, a.MAX_STEP, a.SPIKE_MULT), (1.35, 1.15, 0.75, 1.80))
        self.assertEqual(a.DEFAULT_REQUIRED_CALM_TICKS, 3)

    def test_credit_line(self):
        self.assertEqual(a.CREDIT, "Design by Brian Joseph Durgin. Code by Muse, built with help from " + "@grok.")


class SectorsAndWeights(unittest.TestCase):
    def test_fifteen_sectors_in_order(self):
        self.assertEqual(a.SECTORS, (
            "electric", "water", "sewer", "trash", "gas",
            "hospitals", "police", "fire", "military", "transport_comms",
            "housing", "plants", "organics", "rocks", "atmosphere",
        ))

    def test_weights_sum_1_07_normalized(self):
        self.assertEqual(len(a.WEIGHTS), 15)
        self.assertAlmostEqual(sum(a.WEIGHTS), 1.07, places=12)
        self.assertEqual(a.WEIGHTS, (0.10, 0.10, 0.06, 0.05, 0.06, 0.08, 0.05, 0.05, 0.05, 0.05, 0.07, 0.10, 0.09, 0.07, 0.09))

    def test_calm_composite_and_peak_one(self):
        out = a.planetary_hold_timer(ratios())
        self.assertEqual(out["composite"], 1.0)
        self.assertEqual(out["peak"], 1.0)
        self.assertFalse(out["alert_latch"])
        self.assertEqual(out["state"], a.STATE_IDLE)

    def test_missing_sector_defaults_neutral(self):
        out = a.planetary_hold_timer({})
        self.assertEqual(out["composite"], 1.0)
        self.assertFalse(out["data_quality_flag"])

    def test_uniform_scaling_composite(self):
        keys = ("sewer", "trash", "gas", "police", "fire", "military", "transport_comms")
        out = a.planetary_hold_timer(ratios(**{k: 1.1 for k in keys}))
        base = 1.0 + 0.1 * sum(a.WEIGHTS[a.SECTORS.index(k)] for k in keys) / sum(a.WEIGHTS)
        self.assertAlmostEqual(out["composite"], base + 0.08 * (len(keys) - 1), places=4)


class RegisterMap(unittest.TestCase):
    def test_register_map_ph(self):
        self.assertEqual(a.planetary_hold_timer(ratios())["register_map"], "PH")

    def test_raw_and_effective_slots(self):
        slots = a.planetary_hold_timer(ratios())["slots"]
        for i in range(15):
            self.assertIn(0x00 + i, slots)
            self.assertIn(0x20 + i, slots)
        self.assertIn(0x2F, slots)

    def test_cascade_delta_slots(self):
        slots = a.planetary_hold_timer(ratios())["slots"]
        for slot in (0x62, 0x63, 0x66, 0x67, 0x68, 0x69):
            self.assertIn(slot, slots)

    def test_sector_flags_and_status_slots(self):
        hot = a.planetary_hold_timer(ratios(electric=2.0))
        slots = hot["slots"]
        for i in range(15):
            self.assertIn(0xA0 + i, slots)
        self.assertEqual(slots[0xA0], 1.0)
        self.assertEqual(slots[0xAF], 0.0)
        self.assertEqual(slots[0xB0], 0.0)
        self.assertEqual(slots[0xB1], 1.0)
        self.assertEqual(slots[0xB2], 0.0)
        self.assertEqual(slots[0xB3], 0.0)

    def test_no_slot_above_b3_and_no_ff(self):
        slots = a.planetary_hold_timer(ratios(electric=2.0))["slots"]
        self.assertEqual(max(slots), 0xB3)
        self.assertNotIn(255, slots)
        expected = set(range(0x00, 0x0F)) | set(range(0x20, 0x2F)) | {0x2F, 0x62, 0x63, 0x66, 0x67, 0x68, 0x69} | set(range(0xA0, 0xAF)) | {0xAF, 0xB0, 0xB1, 0xB2, 0xB3}
        self.assertEqual(set(slots), expected)

    def test_calm_counter_slot_tracks_count(self):
        t1 = a.planetary_hold_timer(ratios(), prev_alert_latch=True, prev_calm_ticks=0)
        self.assertEqual(t1["slots"][0xB2], 1.0)
        self.assertEqual(t1["slots"][0xB1], 1.0)


class Cascades(unittest.TestCase):
    def test_electric_to_water_and_hospitals(self):
        out = a.planetary_hold_timer(ratios(electric=2.0))
        self.assertEqual(out["slots"][0x62], 0.45)
        self.assertEqual(out["slots"][0x63], 0.40)
        self.assertEqual(out["slots"][0x21], 1.45)
        self.assertEqual(out["slots"][0x25], 1.40)

    def test_electric_below_neutral_no_cascade(self):
        out = a.planetary_hold_timer(ratios(electric=0.5))
        self.assertEqual(out["slots"][0x62], 0.0)
        self.assertEqual(out["slots"][0x63], 0.0)

    def test_rocks_to_organics_to_plants_to_atmosphere(self):
        out = a.planetary_hold_timer(ratios(rocks=2.0))
        self.assertEqual(out["slots"][0x67], 0.3)
        self.assertEqual(out["slots"][0x2C], 1.3)
        self.assertAlmostEqual(out["slots"][0x66], 0.35 * 0.3, places=4)
        self.assertAlmostEqual(out["slots"][0x2B], 1.105, places=4)
        self.assertAlmostEqual(out["slots"][0x68], 0.2 * 0.105, places=4)
        self.assertGreater(out["slots"][0x69], 0.0)

    def test_planetary_excess_to_housing(self):
        out = a.planetary_hold_timer(ratios(atmosphere=2.0))
        self.assertEqual(out["slots"][0x69], 0.25)
        self.assertEqual(out["slots"][0x2A], 1.25)

    def test_effective_capped_at_ten(self):
        out = a.planetary_hold_timer(ratios(water=10.0, electric=10.0))
        self.assertEqual(out["slots"][0x21], 10.0)
        self.assertEqual(out["peak"], 10.0)

    def test_cascade_boost_counts_stressed(self):
        out = a.planetary_hold_timer(ratios(sewer=1.1, trash=1.1))
        base = 1.0 + (0.1 * 0.06 + 0.1 * 0.05) / 1.07
        self.assertAlmostEqual(out["composite"], round(base + 0.08, 4), places=4)


class TripAndHysteresis(unittest.TestCase):
    def test_trip_above_1_35(self):
        out = a.planetary_hold_timer(ratios(electric=2.0))
        self.assertTrue(out["alert_latch"])
        self.assertEqual(out["state"], a.STATE_HOLD)
        self.assertEqual(out["calm_ticks"], 0)

    def test_exactly_1_35_does_not_trip(self):
        out = a.planetary_hold_timer(ratios(police=1.35))
        self.assertEqual(out["peak"], 1.35)
        self.assertFalse(out["alert_latch"])

    def test_just_above_1_35_trips(self):
        out = a.planetary_hold_timer(ratios(police=1.3501))
        self.assertTrue(out["alert_latch"])

    def test_composite_trip_without_peak_trip(self):
        keys = ("sewer", "trash", "gas", "police", "fire", "military", "transport_comms")
        out = a.planetary_hold_timer(ratios(**{k: 1.3 for k in keys}))
        self.assertLessEqual(out["peak"], 1.35)
        self.assertGreater(out["composite"], 1.35)
        self.assertTrue(out["alert_latch"])

    def test_calm_tick_1_and_2_hold_tick_3_clears(self):
        hot = a.planetary_hold_timer(ratios(electric=2.0))
        t1 = a.planetary_hold_timer(ratios(), prev_alert_latch=hot["alert_latch"], prev_calm_ticks=hot["calm_ticks"])
        self.assertTrue(t1["alert_latch"])
        self.assertEqual(t1["calm_ticks"], 1)
        t2 = a.planetary_hold_timer(ratios(), prev_alert_latch=t1["alert_latch"], prev_calm_ticks=t1["calm_ticks"])
        self.assertTrue(t2["alert_latch"])
        self.assertEqual(t2["calm_ticks"], 2)
        t3 = a.planetary_hold_timer(ratios(), prev_alert_latch=t2["alert_latch"], prev_calm_ticks=t2["calm_ticks"])
        self.assertFalse(t3["alert_latch"])
        self.assertEqual(t3["calm_ticks"], 0)
        self.assertEqual(t3["state"], a.STATE_IDLE)

    def test_one_brief_dip_cannot_clear(self):
        seq = [ratios(), ratios(police=1.2), ratios(), ratios()]
        latch, count = True, 0
        states = []
        for frame in seq:
            out = a.planetary_hold_timer(frame, prev_alert_latch=latch, prev_calm_ticks=count)
            latch, count = out["alert_latch"], out["calm_ticks"]
            states.append((latch, count))
        self.assertEqual(states, [(True, 1), (True, 0), (True, 1), (True, 2)])

    def test_hysteresis_band_resets_calm_count(self):
        band = a.planetary_hold_timer(ratios(electric=1.25), prev_alert_latch=True, prev_calm_ticks=2)
        self.assertTrue(1.15 < band["peak"] <= 1.35)
        self.assertTrue(band["alert_latch"])
        self.assertEqual(band["calm_ticks"], 0)

    def test_reset_limit_boundary_is_calm(self):
        out = a.planetary_hold_timer(ratios(police=1.15), prev_alert_latch=True, prev_calm_ticks=0)
        self.assertEqual(out["calm_ticks"], 1)

    def test_band_does_not_trip_unlatched(self):
        out = a.planetary_hold_timer(ratios(police=1.25))
        self.assertFalse(out["alert_latch"])

    def test_custom_required_calm_ticks(self):
        latch, count = True, 0
        for expected in (1, 2, 3, 4):
            out = a.planetary_hold_timer(ratios(), prev_alert_latch=latch, prev_calm_ticks=count, required_calm_ticks=5)
            latch, count = out["alert_latch"], out["calm_ticks"]
            self.assertTrue(latch)
            self.assertEqual(count, expected)
        out = a.planetary_hold_timer(ratios(), prev_alert_latch=latch, prev_calm_ticks=count, required_calm_ticks=5)
        self.assertFalse(out["alert_latch"])

    def test_required_one_clears_on_first_calm(self):
        out = a.planetary_hold_timer(ratios(), prev_alert_latch=True, prev_calm_ticks=0, required_calm_ticks=1)
        self.assertFalse(out["alert_latch"])

    def test_retrip_during_calm_count_resets(self):
        out = a.planetary_hold_timer(ratios(electric=2.0), prev_alert_latch=True, prev_calm_ticks=2)
        self.assertTrue(out["alert_latch"])
        self.assertEqual(out["calm_ticks"], 0)

    def test_unlatched_calm_keeps_zero(self):
        out = a.planetary_hold_timer(ratios(), prev_alert_latch=False, prev_calm_ticks=2)
        self.assertFalse(out["alert_latch"])
        self.assertEqual(out["calm_ticks"], 0)


class Spikes(unittest.TestCase):
    def test_step_spike_trips_alert_only(self):
        out = a.planetary_hold_timer(ratios(electric=1.3), prev_ratios=ratios(electric=0.5))
        self.assertTrue(out["spike_flag"])
        self.assertTrue(out["alert_latch"])
        self.assertFalse(out["all_stop_request"])
        self.assertEqual(out["slots"][0xB0], 1.0)

    def test_multiplier_spike(self):
        out = a.planetary_hold_timer(ratios(police=0.5), prev_ratios=ratios(police=0.2))
        self.assertTrue(out["spike_flag"])
        self.assertTrue(out["alert_latch"])

    def test_step_exactly_0_75_not_spike(self):
        out = a.planetary_hold_timer(ratios(police=0.5), prev_ratios=ratios(police=1.25))
        self.assertFalse(out["spike_flag"])

    def test_multiplier_boundary_not_spike(self):
        out = a.planetary_hold_timer(ratios(police=0.36), prev_ratios=ratios(police=0.2))
        self.assertFalse(out["spike_flag"])

    def test_multiplier_needs_prior_above_floor(self):
        out = a.planetary_hold_timer(ratios(police=0.09), prev_ratios=ratios(police=0.04))
        self.assertFalse(out["spike_flag"])

    def test_downward_step_over_0_75_is_spike(self):
        out = a.planetary_hold_timer(ratios(police=0.2), prev_ratios=ratios(police=1.0))
        self.assertTrue(out["spike_flag"])

    def test_no_prior_no_spike(self):
        out = a.planetary_hold_timer(ratios(electric=1.3))
        self.assertFalse(out["spike_flag"])

    def test_bad_prior_suppresses_spike(self):
        out = a.planetary_hold_timer(ratios(electric=1.3), prev_ratios=ratios(electric=float("nan")))
        self.assertTrue(out["data_quality_flag"])
        self.assertFalse(out["spike_flag"])
        self.assertFalse(out["alert_latch"])

    def test_bad_current_suppresses_spike(self):
        out = a.planetary_hold_timer(ratios(electric="bad"), prev_ratios=ratios(electric=0.1))
        self.assertTrue(out["data_quality_flag"])
        self.assertFalse(out["spike_flag"])
        self.assertFalse(out["alert_latch"])

    def test_spike_while_latched_resets_calm(self):
        out = a.planetary_hold_timer(ratios(police=1.0), prev_ratios=ratios(police=0.2), prev_alert_latch=True, prev_calm_ticks=2)
        self.assertTrue(out["alert_latch"])
        self.assertEqual(out["calm_ticks"], 0)

    def test_missing_prior_sector_skips_spike(self):
        prior = ratios()
        del prior["electric"]
        out = a.planetary_hold_timer(ratios(electric=1.3), prev_ratios=prior)
        self.assertFalse(out["spike_flag"])


class BadInput(unittest.TestCase):
    def assert_dq_no_trip(self, out):
        self.assertTrue(out["data_quality_flag"])
        self.assertFalse(out["alert_latch"])
        self.assertEqual(out["slots"][0xAF], 1.0)

    def test_nan(self):
        out = a.planetary_hold_timer(ratios(electric=float("nan")))
        self.assert_dq_no_trip(out)
        self.assertEqual(out["slots"][0x00], 1.0)

    def test_infinities(self):
        for v in (float("inf"), float("-inf")):
            out = a.planetary_hold_timer(ratios(electric=v))
            self.assert_dq_no_trip(out)
            self.assertEqual(out["peak"], 1.0)

    def test_negative_falls_back_neutral(self):
        out = a.planetary_hold_timer(ratios(electric=-5.0))
        self.assert_dq_no_trip(out)
        self.assertEqual(out["slots"][0x00], 1.0)
        self.assertEqual(out["composite"], 1.0)

    def test_oversize_falls_back_neutral(self):
        for v in (100000.5, 1e6, 1e300):
            out = a.planetary_hold_timer(ratios(electric=v))
            self.assert_dq_no_trip(out)
            self.assertEqual(out["peak"], 1.0)

    def test_oversize_boundary_accepted(self):
        out = a.planetary_hold_timer(ratios(police=100000.0))
        self.assertFalse(out["data_quality_flag"])
        self.assertEqual(out["peak"], 10.0)

    def test_boolean_rejected(self):
        for v in (True, False):
            self.assert_dq_no_trip(a.planetary_hold_timer(ratios(electric=v)))

    def test_non_numeric_rejected(self):
        for v in ("abc", None, [1.0], {"x": 1}, object()):
            self.assert_dq_no_trip(a.planetary_hold_timer(ratios(electric=v)))

    def test_numeric_string_accepted(self):
        out = a.planetary_hold_timer(ratios(police="1.2"))
        self.assertFalse(out["data_quality_flag"])
        self.assertEqual(out["peak"], 1.2)

    def test_unknown_key_flagged_no_trip(self):
        frame = ratios()
        frame["mystery"] = 1.0
        self.assert_dq_no_trip(a.planetary_hold_timer(frame))

    def test_unknown_key_in_prior_flagged(self):
        prior = ratios()
        prior["mystery"] = 1.0
        out = a.planetary_hold_timer(ratios(), prev_ratios=prior)
        self.assertTrue(out["data_quality_flag"])

    def test_non_mapping_frames(self):
        for frame in (None, [1.0] * 15, "electric", 5):
            self.assert_dq_no_trip(a.planetary_hold_timer(frame))
        out = a.planetary_hold_timer(ratios(), prev_ratios=[1.0] * 15)
        self.assertTrue(out["data_quality_flag"])

    def test_bad_input_cannot_prove_calm(self):
        for v in (float("nan"), -1.0, 1e9, True, "x"):
            out = a.planetary_hold_timer(ratios(electric=v), prev_alert_latch=True, prev_calm_ticks=2)
            self.assertTrue(out["data_quality_flag"])
            self.assertTrue(out["alert_latch"])
            self.assertEqual(out["calm_ticks"], 0)

    def test_bad_prior_cannot_prove_calm(self):
        out = a.planetary_hold_timer(ratios(), prev_ratios=ratios(water=float("nan")), prev_alert_latch=True, prev_calm_ticks=2)
        self.assertTrue(out["alert_latch"])
        self.assertEqual(out["calm_ticks"], 0)

    def test_bad_value_does_not_mask_real_trip_elsewhere(self):
        out = a.planetary_hold_timer(ratios(electric=float("nan"), police=2.0))
        self.assertTrue(out["data_quality_flag"])
        self.assertTrue(out["alert_latch"])

    def test_huge_int_is_oversize(self):
        out = a.planetary_hold_timer(ratios(electric=10 ** 400))
        self.assert_dq_no_trip(out)

    def test_sanitize_ratio(self):
        self.assertEqual(a.sanitize_ratio(2.0), (2.0, False))
        self.assertEqual(a.sanitize_ratio(50.0), (10.0, False))
        self.assertEqual(a.sanitize_ratio(-0.1), (1.0, True))
        self.assertEqual(a.sanitize_ratio(True), (1.0, True))


class ConfigValidation(unittest.TestCase):
    def test_prev_calm_ticks_invalid(self):
        for v in (-1, -100, True, 1.5, "2", None):
            with self.assertRaises(ValueError):
                a.planetary_hold_timer(ratios(), prev_calm_ticks=v)

    def test_required_calm_ticks_invalid(self):
        for v in (0, -5, True, 2.5, float("nan"), None):
            with self.assertRaises(ValueError):
                a.planetary_hold_timer(ratios(), required_calm_ticks=v)

    def test_prev_alert_latch_must_be_bool(self):
        for v in (1, 0, "x", None):
            with self.assertRaises(ValueError):
                a.planetary_hold_timer(ratios(), prev_alert_latch=v)

    def test_limits_invalid(self):
        cases = (
            {"trip_limit": 0.0}, {"reset_limit": 0.0}, {"trip_limit": -1.0, "reset_limit": 5.0},
            {"trip_limit": float("nan")}, {"reset_limit": float("inf")}, {"trip_limit": True},
            {"trip_limit": 1.1, "reset_limit": 1.2}, {"trip_limit": "1.35"},
        )
        for kw in cases:
            with self.assertRaises(ValueError):
                a.planetary_hold_timer(ratios(), **kw)

    def test_spike_parameters_invalid(self):
        for kw in ({"max_step": 0.0}, {"max_step": -1.0}, {"spike_mult": 0.0}, {"spike_mult": float("nan")}, {"max_step": False}):
            with self.assertRaises(ValueError):
                a.planetary_hold_timer(ratios(), **kw)

    def test_gains_invalid(self):
        for name in ("p2w_gain", "p2h_gain", "org2plant_gain", "rock2org_gain", "plant2atmos_gain", "planet2housing_gain", "cascade_boost"):
            for v in (-1e-9, -1e9, float("inf"), float("nan"), True, None):
                with self.assertRaises(ValueError):
                    a.planetary_hold_timer(ratios(), **{name: v})

    def test_zero_gains_allowed(self):
        out = a.planetary_hold_timer(ratios(electric=2.0), p2w_gain=0.0, p2h_gain=0.0, cascade_boost=0.0)
        self.assertEqual(out["slots"][0x62], 0.0)

    def test_timer_constructor_validation(self):
        for kw in ({"required_calm_ticks": 0}, {"trip_limit": 1.0, "reset_limit": 1.2}, {"max_step": -1}, {"spike_mult": float("nan")}):
            with self.assertRaises(ValueError):
                a.A125HoldTimer(**kw)


class AdvisoryAndGate(unittest.TestCase):
    def test_all_stop_never(self):
        frames = [ratios(electric=5.0), ratios(electric=1.3), ratios(), ratios(rocks=9.0)]
        latch, count, prev = False, 0, None
        for frame in frames:
            out = a.planetary_hold_timer(frame, prev_ratios=prev, prev_alert_latch=latch, prev_calm_ticks=count)
            self.assertFalse(out["all_stop_request"])
            self.assertEqual(out["slots"][0xB3], 0.0)
            latch, count, prev = out["alert_latch"], out["calm_ticks"], frame

    def test_advisory_no_control(self):
        out = a.planetary_hold_timer(ratios(electric=2.0))
        self.assertTrue(out["advisory_only"])
        self.assertFalse(out["utility_control"])
        self.assertEqual(out["science_node"], 255)

    def test_law0_refuses(self):
        self.assertFalse(a.intervention_allowed(True, False, False, 11))

    def test_law1_refuses(self):
        self.assertFalse(a.intervention_allowed(False, True, False, 11))

    def test_all_stop_refuses(self):
        self.assertFalse(a.intervention_allowed(False, False, True, 11))

    def test_quorum_7_of_11(self):
        self.assertTrue(a.intervention_allowed(False, False, False, 7))
        self.assertFalse(a.intervention_allowed(False, False, False, 6))
        self.assertTrue(a.intervention_allowed(False, False, False, 11))
        self.assertFalse(a.intervention_allowed(False, False, False, 12))

    def test_quorum_bad_votes_refuse(self):
        for v in (True, "7", None, 7.5, float("nan")):
            self.assertFalse(a.intervention_allowed(False, False, False, v))

    def test_law_stress_reporting(self):
        out = a.planetary_hold_timer(ratios(rocks=2.0))
        self.assertTrue(out["law0_earth_life_stress"])
        self.assertTrue(out["law1_plant_life_stress"])
        calm = a.planetary_hold_timer(ratios())
        self.assertFalse(calm["law0_earth_life_stress"])
        self.assertFalse(calm["law1_plant_life_stress"])


class StatefulTimer(unittest.TestCase):
    def test_sequence_matches_functional(self):
        timer = a.A125HoldTimer()
        frames = [ratios(electric=2.0), ratios(), ratios(), ratios(police=1.2), ratios(), ratios(), ratios(), ratios()]
        latch, count, prev = False, 0, None
        expected = []
        for frame in frames:
            out = a.planetary_hold_timer(frame, prev_ratios=prev, prev_alert_latch=latch, prev_calm_ticks=count)
            latch, count, prev = out["alert_latch"], out["calm_ticks"], frame
            expected.append((latch, count))
        got = [(r["alert_latch"], r["calm_ticks"]) for r in timer.run(frames)]
        self.assertEqual(got, expected)
        self.assertEqual(expected[0], (True, 0))
        self.assertEqual(expected[-1], (False, 0))

    def test_tick_numbers_and_events(self):
        timer = a.A125HoldTimer()
        r1 = timer.tick(ratios())
        r2 = timer.tick(ratios())
        self.assertEqual((r1["tick"], r2["tick"]), (1, 2))
        self.assertEqual(r1["event"], "tick")

    def test_stateful_spike_uses_previous_frame(self):
        timer = a.A125HoldTimer()
        timer.tick(ratios(police=0.2))
        out = timer.tick(ratios(police=0.5))
        self.assertTrue(out["spike_flag"])
        self.assertTrue(out["alert_latch"])

    def test_release_granted_with_quorum_on_calm(self):
        timer = a.A125HoldTimer()
        timer.tick(ratios(police=1.4))
        out = timer.release(ratios(police=1.1), 7)
        self.assertEqual(out["event"], "release_granted")
        self.assertFalse(out["alert_latch"])
        self.assertEqual(out["state"], a.STATE_IDLE)

    def test_release_refused_without_quorum(self):
        timer = a.A125HoldTimer()
        timer.tick(ratios(electric=2.0))
        out = timer.release(ratios(), 6)
        self.assertEqual(out["event"], "release_refused")
        self.assertTrue(out["alert_latch"])

    def test_release_refused_on_laws_or_all_stop(self):
        for kw in ({"law0_harm": True}, {"law1_harm": True}, {"all_stop": True}):
            timer = a.A125HoldTimer()
            timer.tick(ratios(electric=2.0))
            out = timer.release(ratios(), 11, **kw)
            self.assertEqual(out["event"], "release_refused")
            self.assertTrue(out["alert_latch"])

    def test_release_refused_when_not_calm(self):
        timer = a.A125HoldTimer()
        timer.tick(ratios(electric=2.0))
        for frame in (ratios(police=1.2), ratios(electric=2.0), ratios(water=float("nan"))):
            out = timer.release(frame, 11)
            self.assertEqual(out["event"], "release_refused")
            self.assertTrue(out["alert_latch"])

    def test_release_refused_when_idle(self):
        timer = a.A125HoldTimer()
        out = timer.release(ratios(), 11)
        self.assertEqual(out["event"], "release_refused")
        self.assertFalse(out["alert_latch"])

    def test_abort_clears_latch_without_all_stop(self):
        timer = a.A125HoldTimer()
        timer.tick(ratios(electric=1.4))
        timer.tick(ratios(electric=1.3))
        out = timer.abort()
        self.assertEqual(out["event"], "abort")
        self.assertFalse(out["alert_latch"])
        self.assertFalse(timer.alert_latch)
        self.assertEqual(timer.calm_ticks, 0)
        self.assertFalse(out["all_stop_request"])
        self.assertEqual(out["slots"][0xB3], 0.0)
        self.assertTrue(a.verify_record(out))

    def test_abort_before_any_tick(self):
        timer = a.A125HoldTimer()
        out = timer.abort()
        self.assertFalse(out["alert_latch"])
        self.assertTrue(a.verify_record(out))

    def test_after_abort_real_stress_retrips(self):
        timer = a.A125HoldTimer()
        timer.tick(ratios(electric=2.0))
        timer.abort()
        out = timer.tick(ratios(electric=2.0))
        self.assertTrue(out["alert_latch"])

    def test_reset_returns_to_idle(self):
        timer = a.A125HoldTimer()
        timer.tick(ratios(electric=2.0))
        timer.reset()
        self.assertFalse(timer.alert_latch)
        self.assertEqual(timer.tick_count, 0)
        self.assertIsNone(timer.prev_ratios)
        self.assertEqual(timer.history, [])


class Tamper(unittest.TestCase):
    def test_fresh_record_verifies(self):
        timer = a.A125HoldTimer()
        rec = timer.tick(ratios(electric=2.0))
        self.assertTrue(timer.check_tamper(rec))
        self.assertEqual(len(rec["seal"]), 64)

    def test_latch_tamper_detected(self):
        timer = a.A125HoldTimer()
        rec = timer.tick(ratios(electric=2.0))
        forged = dict(rec)
        forged["alert_latch"] = False
        self.assertFalse(timer.check_tamper(forged))

    def test_slot_tamper_detected(self):
        timer = a.A125HoldTimer()
        rec = timer.tick(ratios(electric=2.0))
        forged = dict(rec)
        forged["slots"] = dict(rec["slots"])
        forged["slots"][0xB1] = 0.0
        self.assertFalse(timer.check_tamper(forged))

    def test_calm_count_and_event_tamper_detected(self):
        timer = a.A125HoldTimer()
        timer.tick(ratios(electric=2.0))
        rec = timer.tick(ratios())
        for field, value in (("calm_ticks", 3), ("event", "abort"), ("all_stop_request", True), ("tick", 9)):
            forged = dict(rec)
            forged[field] = value
            self.assertFalse(timer.check_tamper(forged))

    def test_malformed_records_fail_verification(self):
        for rec in (None, {}, {"seal": "x"}, "seal", {"seal": "x", "slots": None}):
            self.assertFalse(a.verify_record(rec))

    def test_seal_is_deterministic(self):
        timer = a.A125HoldTimer()
        rec = timer.tick(ratios())
        self.assertEqual(a.seal_record(rec), a.seal_record(dict(rec)))


class ReferenceParity(unittest.TestCase):
    def test_parity_with_recorded_a125_on_clean_inputs(self):
        if not REFERENCE.exists():
            self.skipTest("reference not present")
        import importlib.util
        import random
        spec = importlib.util.spec_from_file_location("reference_pht", REFERENCE)
        ref = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ref)
        random.seed(125)
        for _ in range(1500):
            frame = {k: round(random.uniform(0.0, 2.5), 3) for k in a.SECTORS}
            prior = {k: round(random.uniform(0.0, 2.5), 3) for k in a.SECTORS} if random.random() < 0.7 else None
            latch = random.random() < 0.5
            count = random.randint(0, 3)
            x = a.planetary_hold_timer(frame, prior, latch, count)
            y = ref.planetary_hold_timer(frame, prior, latch, count)
            for key in y:
                self.assertEqual(x[key], y[key], key)


class OmegaHygiene(unittest.TestCase):
    def test_module_clean(self):
        comments, docstrings, dollars, source = hygiene(HERE / "a125_hold_timer.py")
        self.assertEqual((comments, docstrings, dollars), (0, 0, 0))
        self.assertNotIn("Mora" + "dib", source)

    def test_tests_clean(self):
        comments, docstrings, dollars, source = hygiene(Path(__file__).resolve())
        self.assertEqual((comments, docstrings, dollars), (0, 0, 0))
        self.assertNotIn("Mora" + "dib", source)

    def test_no_filler_pass_or_ellipsis(self):
        for name in ("a125_hold_timer.py", "test_a125_hold_timer.py"):
            tree = ast.parse((HERE / name).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                self.assertNotIsInstance(node, ast.Pass)
                if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and node.value.value is Ellipsis:
                    self.fail("ellipsis filler")

    def test_module_imports_stdlib_only(self):
        tree = ast.parse((HERE / "a125_hold_timer.py").read_text(encoding="utf-8"))
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                mods.add(node.module.split(".")[0])
        self.assertTrue(mods <= set(sys.stdlib_module_names))


if __name__ == "__main__":
    unittest.main()
