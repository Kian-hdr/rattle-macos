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



def verify_m5():
    directory = RESULTS / "m5_final"
    for line in (directory / "SHA256SUMS.txt").read_text().splitlines():
        expected, name = line.split("  ", 1)
        assert digest(directory / name) == expected, name
    metrics = read(directory / "metrics.json")
    records = read(directory / "records.json")
    assert len(records) == metrics["valid_runs"] == 104
    assert all(row["valid"] and row["correct"] for row in records)
    assert sum(row["actual_responses"] for row in records) == metrics["matching_responses"]
    assert len({(r["program"], r["category"], r["workload"], r["repetition"]) for r in records}) == len(records)
    assert sum(row["warmup"] for row in records) == 12
    summary = read(directory / "summary.json")
    for name, workloads in summary["long"].items():
        for workload, values in workloads.items():
            rows = [r for r in records if r["category"] == "long" and r["program"] == name
                    and r["workload"] == workload and not r["warmup"]]
            assert len(rows) == values["valid"] == values["runs"] == 5
            for metric in ("cpu_seconds", "elapsed_seconds", "peak_rss_mib"):
                assert math.isclose(statistics.median(r[metric] for r in rows), values[metric]["median"])
            measured = values["cpu_seconds"]["median"]
            assert math.isclose(measured, metrics["long_median_cpu_seconds"][name][metrics["workloads"].index(workload)])
    times = metrics["long_median_cpu_seconds"]
    for a, b, key in (("baseline", "final", "speedup_vs_0806"),
                      ("friend", "final", "speedup_vs_120dd1713"),
                      ("final", "rust", "cpu_cost_vs_rust")):
        ratio = math.prod(x / y for x, y in zip(times[a], times[b])) ** (1 / 3)
        assert math.isclose(ratio, metrics[key])
        print(f"{key}: {ratio:.3f}")
    builds = read(directory / "compile_records.json")
    assert len(builds) == 8 and all(r["matches_pair"] for r in builds)
    assert len({r["sha256"] for r in builds}) == 1
    assert builds[0]["sha256"] == read(directory / "manifest.json")["binaries"]["final"]["sha256"]
    for name in ("pair", "logical"):
        rows = [r for r in builds if r["name"] == name and not r["warmup"]]
        assert len(rows) == 3
        for metric in ("cpu_seconds", "elapsed_seconds"):
            assert math.isclose(statistics.median(r[metric] for r in rows), metrics[f"median_compile_{metric}"][name])
    fixtures = read(directory / "fixture_summary.json")
    assert sum(row["passed"] for row in fixtures) == sum(row["total"] for row in fixtures) == 582
    profile = read(directory / "profile_summary.json")
    assert sum(row["total_samples"] for row in profile.values()) == 5618
    assert all(sum(row["exclusive_categories"].values()) == row["total_samples"] for row in profile.values())
    assert sum(row["validated_responses"] for row in read(directory / "profile_records.json")) == 12288
    assert metrics["self_host"]["stage2_sha256"] == metrics["self_host"]["stage3_sha256"]
    print("M5 continuation: 104/104 valid runs, 582/582 targeted fixture comparisons, 5,618 accounted profile samples.")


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
    verify_m5()
    print("Published benchmark evidence verified.")


if __name__ == "__main__":
    main()
