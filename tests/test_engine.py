import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from simulation.engine import advance, load_state, validate


class NationalEngineTests(unittest.TestCase):
    def test_initial_state_is_valid(self):
        validate(load_state())

    def test_one_cycle_advances_exactly_one_day(self):
        old = load_state()
        new, report = advance(old)
        self.assertEqual(new["day"], old["day"] + 1)
        self.assertEqual(report["simulation_day"], new["day"])
        self.assertEqual(new["date"], "2026-12-14")

    def test_cycle_is_deterministic_except_timestamp(self):
        old = load_state()
        a, ra = advance(old)
        b, rb = advance(old)
        self.assertEqual(a, b)
        ra.pop("generated_at_utc")
        rb.pop("generated_at_utc")
        self.assertEqual(ra, rb)

    def test_negative_treasury_is_rejected(self):
        bad = load_state()
        bad["public_finance"]["treasury_cash_vcr"] = -1
        with self.assertRaises(AssertionError):
            validate(bad)


if __name__ == "__main__":
    unittest.main()
