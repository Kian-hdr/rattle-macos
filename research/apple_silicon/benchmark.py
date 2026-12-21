#!/usr/bin/env python3
"""Measure matched Rattle compiler variants and Rust on pinned worker inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
import time


BUILDER = Path(__file__).resolve().parents[1] / "arm64_optimizer" / "build-worker.sh"
WORKLOADS = ("invoice", "access_log", "telemetry")
VALIDATION = ("validation", "formatting", "fee_validation", "numeric_holdout", "deep_holdout")


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def write_json(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    temporary.replace(path)


def read_json(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def admission(project):
    if project is None:
        return
    result = subprocess.run(["codex-usage-soft-stop", "project-status", project],
                            check=True, capture_output=True, text=True)
    state = json.loads(result.stdout)["status"]
    if state not in {"ready", "override"}:
        raise SystemExit(f"Usage gate {state}; preserved completed benchmark records. Resume the same output directory.")


def fixture_rows(fixtures, manifest):
    rows = []
    for name in VALIDATION:
        input_path = fixtures / f"{name}.jsonl"
        suffix = ".expected.jsonl" if name == "deep_holdout" else ".maintenance.expected.jsonl"
        expected = fixtures / f"{name}{suffix}"
        rows.append(("validation", name, input_path, expected, None))
    for kind in WORKLOADS:
        rows.append(("large", kind, fixtures / f"{kind}_large.jsonl",
                     fixtures / f"{kind}_large.maintenance.expected.jsonl", 512))
        metadata = next(row for row in manifest if row["kind"] == kind)
        rows.append(("long", kind, fixtures / "long_run" / f"{kind}_long.jsonl",
                     fixtures / "long_run" / f"{kind}_long.expected.jsonl", metadata["requests"]))
    return rows


def build(name, source, port, output, rustc, options):
    binary = output / name
    env = os.environ.copy()
    if port is None:
        rust_source = output / f"{name}.rs"
        raw = source.read_text()
        directive = "#![dialect(Rust)]\n"
        if not raw.startswith(directive):
            raise ValueError("Expected exact Rust-dialect source directive")
        rust_source.write_text(raw.removeprefix(directive))
        cmd = [rustc, "+1.99.1", "--edition=2024", "-C", "opt-level=3", "-C",
               "codegen-units=1", "-C", "lto=thin", str(rust_source), "-o", str(binary)]
    else:
        env.update(RATTLE_PORT_ROOT=str(port), RATTLE_BIN=str(port / "build/rattle"))
        cmd = [str(BUILDER), str(source), str(binary), *options]
    started = time.perf_counter()
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
    elapsed = time.perf_counter() - started
    (output / f"{name}_build.log").write_text(proc.stdout + proc.stderr)
    proc.check_returncode()
    return {"program": name, "seconds": elapsed, "executable_bytes": binary.stat().st_size,
            "sha256": digest(binary), "command": cmd}


def measure(m, output, program, row, repetition):
    category, kind, source, expected, count = row
    path = output / f"{category}_{program}_{kind}_{repetition}.jsonl"
    m.TIMEOUT_SECONDS = 120 if category == "long" else 30
    m.warm_file(source)
    result = m.run_worker(output / program, source, path, path.with_suffix(".stdout"), path.with_suffix(".stderr"))
    result.update(m.compare_output(path, expected, count))
    result.update(program=program, category=category, workload=kind, repetition=repetition,
                  valid=result.get("exit_code") == 0 and bool(result.get("correct"))
                  and not result.get("timed_out") and bool(result.get("resource_accounting_supported")))
    if path.exists():
        result["output_sha256"] = digest(path)
    return result


def describe(values):
    return {"median": statistics.median(values), "minimum": min(values), "maximum": max(values),
            "median_absolute_deviation": statistics.median(abs(x - statistics.median(values)) for x in values)}


def summarize(records):
    summary = {}
    for category in ("large", "long"):
        summary[category] = {}
        names = sorted({r["program"] for r in records if r["category"] == category})
        for name in names:
            summary[category][name] = {}
            for kind in WORKLOADS:
                runs = [r for r in records if r["category"] == category and r["program"] == name and r["workload"] == kind]
                if not runs:
                    continue
                valid = [r for r in runs if r["valid"]]
                row = {"valid": len(valid), "runs": len(runs)}
                for metric in ("cpu_seconds", "elapsed_seconds", "peak_rss_mib"):
                    if valid and all(metric in r for r in valid):
                        row[metric] = describe([r[metric] for r in valid])
                summary[category][name][kind] = row
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, action="append", metavar="NAME=PATH")
    parser.add_argument("--benchmark-repo", required=True, type=Path)
    parser.add_argument("--fixtures", required=True, type=Path)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--large-reps", type=int, default=5)
    parser.add_argument("--long-reps", type=int, default=3)
    parser.add_argument("--rustc", default="rustc")
    parser.add_argument("--build-option", action="append", default=[], metavar="NAME=OPTION")
    parser.add_argument("--usage-guard-project")
    args = parser.parse_args()
    if args.large_reps < 1 or args.long_reps < 1:
        parser.error("repetitions must be positive")
    programs = {}
    for value in args.port:
        name, separator, path = value.partition("=")
        if not separator or not name.isidentifier() or name == "rust" or name in programs:
            parser.error(f"invalid or duplicate program name: {name}")
        programs[name] = Path(path).resolve()
    programs["rust"] = None
    build_options = {name: [] for name in programs}
    for value in args.build_option:
        name, separator, option = value.partition("=")
        if not separator or name not in programs or name == "rust" or not option.startswith("-"):
            parser.error(f"invalid Rattle build option: {value}")
        build_options[name].append(option)
    source = args.source.resolve()
    fixtures = args.fixtures.resolve()
    repo = args.benchmark_repo.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(repo))
    from lib import measurement as m

    rows = fixture_rows(fixtures, json.loads((repo / "data/long_manifest.json").read_text()))
    manifest = {"source_sha256": digest(source), "benchmark_revision": command("git", "-C", str(repo), "rev-parse", "HEAD"),
                "macos": command("sw_vers", "-productVersion"), "cpu": command("sysctl", "-n", "machdep.cpu.brand_string"),
                "rust": command(args.rustc, "+1.99.1", "--version"), "large_reps": args.large_reps, "long_reps": args.long_reps,
                "ports": {name: {"revision": command("git", "-C", str(port), "rev-parse", "HEAD"),
                                 "compiler_sha256": digest(port / "build/rattle"),
                                 **({"build_options": build_options[name]} if build_options[name] else {})}
                          for name, port in programs.items() if port},
                "fixtures": [{"category": category, "name": kind, "source_sha256": digest(data), "expected_sha256": digest(expected)}
                             for category, kind, data, expected, _ in rows]}
    saved_manifest = read_json(output / "manifest.json", None)
    if saved_manifest is not None and saved_manifest != manifest:
        raise RuntimeError("Run manifest differs from the saved manifest; use a new output directory")
    write_json(output / "manifest.json", manifest)

    builds = read_json(output / "builds.json", {})
    for name, port in programs.items():
        if name in builds:
            if builds[name]["sha256"] != digest(output / name):
                raise RuntimeError(f"Saved binary hash mismatch: {name}")
            continue
        admission(args.usage_guard_project)
        builds[name] = build(name, source, port, output, args.rustc, build_options[name])
        write_json(output / "builds.json", builds)
        print("build", name, builds[name]["seconds"], flush=True)

    records = read_json(output / "records.json", [])
    if any(not r["valid"] for r in records):
        raise RuntimeError("A previous validation or timed run failed; inspect evidence before proceeding")
    completed = {(r["program"], r["category"], r["workload"], r["repetition"]) for r in records}
    schedule = [(name, row, 0) for name in programs for row in rows if row[0] == "validation"]
    for category, reps in (("large", args.large_reps), ("long", args.long_reps)):
        for repetition in range(reps):
            group = [(name, row, repetition) for name in programs for row in rows if row[0] == category]
            random.Random(89300 + repetition).shuffle(group)
            schedule.extend(group)
    print(f"{len(completed)}/{len(schedule)} benchmark units complete", flush=True)
    for name, row, repetition in schedule:
        if (name, row[0], row[1], repetition) in completed:
            continue
        admission(args.usage_guard_project)
        record = measure(m, output, name, row, repetition)
        records.append(record)
        write_json(output / "records.json", records)
        print(len(records), name, row[0], row[1], repetition, record["valid"], record.get("cpu_seconds"), flush=True)
        if not record["valid"]:
            raise RuntimeError("Output or resource accounting failed; no performance credit")
    write_json(output / "summary.json", summarize(records))


if __name__ == "__main__":
    main()
