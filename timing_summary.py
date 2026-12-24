"""Compare archived EXPLAIN timings without a database connection."""

import argparse
import json
import math
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "results" / "results.json"


def speedups(report):
    """Return plain execution time divided by execution time for each query."""
    timings = report.get("timings_ms")
    if not isinstance(timings, dict):
        raise ValueError("missing timings_ms")
    plain = timings.get("plain")
    if not isinstance(plain, dict) or not plain:
        raise ValueError("missing plain-table measurements")
    for variant in ("plain", "hypertable", "columnstore"):
        measurements = timings.get(variant)
        if not isinstance(measurements, dict) or measurements.keys() != plain.keys():
            raise ValueError(f"{variant} must have the same queries as plain")
        for name, ms in measurements.items():
            if type(ms) not in (float, int) or not math.isfinite(ms) or ms < 0:
                raise ValueError(f"invalid timing for {variant}.{name}")

    ratios = {}
    for name, baseline in sorted(plain.items()):
        ratios[name] = {}
        for variant in ("hypertable", "columnstore"):
            elapsed = timings[variant][name]
            ratios[name][variant] = baseline / elapsed if baseline and elapsed else None
    return ratios


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", nargs="?", type=Path, default=DEFAULT)
    args = parser.parse_args()
    try:
        data = json.loads(args.report.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        print(json.dumps(speedups(data), indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
