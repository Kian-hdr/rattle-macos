#!/usr/bin/env python3
"""Capture and verify independent native sampling profiles on pinned application fixtures."""

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import time

from benchmark import admission, digest, write_json
from profile import analyze, load_symbols


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--symbols", required=True, type=Path)
    parser.add_argument("--benchmark-repo", required=True, type=Path)
    parser.add_argument("--fixtures", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--duration", type=int, default=2)
    parser.add_argument("--reps", type=int, default=2)
    parser.add_argument("--usage-guard-project")
    args = parser.parse_args()
    if args.duration < 1 or args.reps < 1:
        parser.error("duration and repetitions must be positive")
    binary = args.binary.resolve()
    fixtures = args.fixtures.resolve()
    output = args.output.resolve()
    spans = load_symbols(binary, args.symbols)
    output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(args.benchmark_repo.resolve()))
    from lib.measurement import compare_output

    records = []
    for kind in ("invoice", "access_log", "telemetry"):
        for rep in range(args.reps):
            admission(args.usage_guard_project)
            directory = output / f"{kind}_{rep}"
            directory.mkdir()
            source = fixtures / f"{kind}_long.jsonl"
            expected = fixtures / f"{kind}_long.expected.jsonl"
            response = directory / "responses.jsonl"
            sample = directory / "sample.txt"
            with (directory / "stdout.log").open("wb") as stdout, (directory / "stderr.log").open("wb") as stderr:
                child = subprocess.Popen([str(binary), str(source), str(response)], cwd=binary.parent,
                                         stdout=stdout, stderr=stderr)
                try:
                    time.sleep(0.25)
                    result = subprocess.run(["/usr/bin/sample", str(child.pid), str(args.duration), "1", "-mayDie",
                                             "-file", str(sample)], capture_output=True, text=True, timeout=30)
                    (directory / "sample_tool.log").write_text(result.stdout + result.stderr)
                    result.check_returncode()
                    status = child.wait(timeout=120)
                finally:
                    if child.poll() is None:
                        child.terminate()
                        child.wait(timeout=5)
            compared = compare_output(response, expected, 4096)
            if status != 0 or not compared["correct"]:
                raise RuntimeError(f"Profiled worker did not pass the oracle: {kind} rep {rep}")
            report = analyze(sample, binary.name, spans)
            write_json(directory / "hotspots.json", report)
            records.append({"workload": kind, "repetition": rep, "source_sha256": digest(source),
                            "expected_sha256": digest(expected), "response_sha256": digest(response),
                            "validated_responses": compared["actual_responses"],
                            "samples": report["total_samples"], "exclusive_categories": report["exclusive_categories"]})
            write_json(output / "records.json", records)
            print(kind, rep, report["total_samples"], compared["actual_responses"], flush=True)
    aggregate = {}
    for kind in ("invoice", "access_log", "telemetry"):
        names = Counter()
        categories = Counter()
        total = 0
        for rep in range(args.reps):
            report = json.loads((output / f"{kind}_{rep}" / "hotspots.json").read_text())
            total += report["total_samples"]
            categories.update(report["exclusive_categories"])
            names.update({r["name"]: r["exclusive_samples"] for r in report["mapped_functions"]})
        aggregate[kind] = {"total_samples": total, "exclusive_categories": dict(categories),
                           "functions": [{"name": name, "exclusive_samples": count,
                                          "percent_all_samples": round(100 * count / total, 3)}
                                         for name, count in names.most_common()]}
    write_json(output / "summary.json", aggregate)


if __name__ == "__main__":
    main()
