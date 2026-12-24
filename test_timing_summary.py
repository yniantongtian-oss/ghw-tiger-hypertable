import json
import unittest

from timing_summary import speedups, DEFAULT


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.data = {"timings_ms": {
            "plain": {"a": 4}, "hypertable": {"a": 2}, "columnstore": {"a": 8}
        }}

    def test_direction_and_zero_resolution(self):
        self.assertEqual(speedups(self.data)["a"], {"hypertable": 2, "columnstore": 0.5})
        self.data["timings_ms"]["hypertable"]["a"] = 0
        self.assertIsNone(speedups(self.data)["a"]["hypertable"])
        self.data["timings_ms"]["plain"]["a"] = 0
        self.assertIsNone(speedups(self.data)["a"]["columnstore"])

    def test_inconsistent_or_invalid_results(self):
        for bad in [{}, {"a": -1}, {"a": True}, {"a": float("nan")}]:
            self.data["timings_ms"]["columnstore"] = bad
            with self.assertRaises(ValueError):
                speedups(self.data)

    def test_committed_results_are_readable(self):
        data = json.loads(DEFAULT.read_text(encoding="utf-8"))
        self.assertEqual(speedups(data).keys(), data["timings_ms"]["plain"].keys())
