#!/usr/bin/env python3
"""Verify the published benchmark artifact bytes and reported aggregate numbers."""
import hashlib
import json
import math
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    for line in (RESULTS / "SHA256SUMS.txt").read_text().splitlines():
        expected, name = line.split("  ", 1)
        assert digest(RESULTS / name) == expected, name
    metrics = read(HERE / "metrics.json")
    for name, count, responses in (("baseline", 145, 223885), ("mir", 116, 179108)):
        records = read(RESULTS / name / "records.json")
        assert len(records) == count
        assert all(row["valid"] and row["correct"] for row in records)
        assert sum(row["actual_responses"] for row in records) == responses
        assert len({(r["program"], r["category"], r["workload"], r["repetition"]) for r in records}) == count
        summary = read(RESULTS / name / "summary.json")
        for category, modes in summary.items():
            for mode, workloads in modes.items():
                for workload, values in workloads.items():
                    rows = [r for r in records if r["category"] == category and r["program"] == mode and r["workload"] == workload]
                    assert len(rows) == values["valid"] == values["runs"]
                    measured = statistics.median(r["cpu_seconds"] for r in rows)
                    assert math.isclose(measured, values["cpu_seconds"]["median"])
                    if name == "mir" and category == "long":
                        recorded = metrics["long_median_cpu_seconds"][mode][metrics["workloads"].index(workload)]
                        assert math.isclose(measured, recorded)
        print(f"{name}: {count}/{count} valid runs; {responses:,} matching responses")
    times = metrics["long_median_cpu_seconds"]
    pairs = (("stack", "mir", "geomean_speedup_each_crate"), ("stack", "whole", "geomean_speedup_whole_program"), ("mir", "rust", "geomean_cpu_ratio_each_crate_to_rust"))
    for numerator, denominator, key in pairs:
        ratio = math.prod(a / b for a, b in zip(times[numerator], times[denominator])) ** (1 / 3)
        assert math.isclose(ratio, metrics[key])
        print(f"{key}: {ratio:.3f}")
    print("Published benchmark evidence verified.")


if __name__ == "__main__":
    main()
