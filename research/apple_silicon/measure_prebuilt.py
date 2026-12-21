#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Measure exact prebuilt native workers using the pinned application oracle."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import platform
import random
import subprocess
import sys

from benchmark import command, digest, fixture_rows, measure, summarize, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", action="append", required=True, metavar="NAME=PATH")
    parser.add_argument("--benchmark-repo", type=Path, required=True)
    parser.add_argument("--fixtures", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--long-reps", type=int, default=5)
    args = parser.parse_args()
    if args.long_reps < 1:
        parser.error("long repetitions must be positive")
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        parser.error("run on native Apple Silicon macOS")

    workers = {}
    for entry in args.worker:
        name, separator, path = entry.partition("=")
        if not separator or not name.isidentifier() or name in workers:
            parser.error(f"invalid or duplicate worker name: {name}")
        workers[name] = Path(path).resolve(strict=True)
    repo = args.benchmark_repo.resolve()
    fixtures = args.fixtures.resolve()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(repo))
    from lib import measurement as m

    source = repo / "cohorts/rattle_2026_12_19/authoring/deep/maintenance/source/main.rt"
    rows = fixture_rows(fixtures, json.loads((repo / "data/long_manifest.json").read_text()))
    manifest = {
        "host": command("sysctl", "-n", "machdep.cpu.brand_string"),
        "os": command("sw_vers", "-productVersion"),
        "revision": command("git", "-C", str(repo), "rev-parse", "HEAD"),
        "reps": args.long_reps,
        "source_sha256": digest(source),
        "binaries": {},
        "fixtures": [],
    }
    for name, binary in workers.items():
        subprocess.run(["codesign", "-v", str(binary)], check=True)
        if "arm64" not in command("file", "-b", str(binary)):
            raise ValueError(f"Worker is not a native ARM64 Mach-O: {name}")
        (out / name).symlink_to(binary)
        manifest["binaries"][name] = {"sha256": digest(binary), "bytes": binary.stat().st_size}
    for category, kind, data, expected, count in rows:
        manifest["fixtures"].append({"category": category, "kind": kind, "data_sha256": digest(data),
                                     "expected_sha256": digest(expected), "count": count})
    write_json(out / "manifest.json", manifest)

    records = []
    qualified = set(workers)

    def run(name, row, repetition, warmup=False):
        record = measure(m, out, name, row, repetition)
        record["warmup"] = warmup
        records.append(record)
        write_json(out / "records.json", records)
        print(len(records), name, row[0], row[1], repetition, record["valid"], record.get("cpu_seconds"), flush=True)
        if not record["valid"]:
            qualified.discard(name)

    for name in workers:
        for row in rows:
            if row[0] != "long" and name in qualified:
                run(name, row, 0)

    # Keep the same explicit warmup and seeded schedule used for alpha.2.
    for repetition in range(-1, args.long_reps):
        group = [(name, row) for name in workers for row in rows if name in qualified and row[0] == "long"]
        random.Random(20261221 + repetition).shuffle(group)
        for name, row in group:
            if name in qualified:
                run(name, row, repetition, warmup=repetition == -1)
        write_json(out / "summary.json", summarize([record for record in records if not record["warmup"]]))
    write_json(out / "qualified.json", sorted(qualified))
    raise SystemExit(0 if qualified == set(workers) else 1)


if __name__ == "__main__":
    main()
