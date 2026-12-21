#!/usr/bin/env python3
"""Attribute macOS sample call trees to image-bound Rattle ARM64 symbols."""

import argparse
import bisect
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re


FRAME = re.compile(r"^([ +!|:]*)(\d+) (.+)$")
IMAGE_OFFSET = re.compile(r"load address 0x[0-9a-fA-F]+ \+ 0x([0-9a-fA-F]+)")
MODULE = re.compile(r" \(in ([^)]+)\)")


def load_symbols(binary, symbols):
    with symbols.open() as stream:
        header = stream.readline().rstrip("\n").split("\t")
        actual = hashlib.sha256(binary.read_bytes()).hexdigest()
        if header != ["sha256", actual]:
            raise RuntimeError("The profiling symbol map is for a different binary")
        rows = list(csv.DictReader(stream, delimiter="\t"))
    spans = []
    for row in rows:
        start, size = int(row["image_offset"]), int(row["byte_count"])
        if start % 4 or size <= 0 or size % 4:
            raise ValueError("Invalid ARM64 code span")
        spans.append((start, start + size, row["name"]))
    spans.sort()
    if not spans or any(a[1] != b[0] for a, b in zip(spans, spans[1:])):
        raise ValueError("Non-contiguous or empty ARM64 code spans")
    if spans[-1][1] > binary.stat().st_size:
        raise ValueError("Code span exceeds image size")
    return spans


def analyze(sample, binary_name, spans):
    starts = [start for start, _, _ in spans]
    exclusive = Counter()
    inclusive = Counter()
    counts = Counter()
    stack = []

    def label(description):
        if description.startswith("Thread_"):
            return "thread", description
        module = MODULE.search(description)
        if module is None:
            return "unmapped", description
        if module.group(1) != binary_name:
            return "external", module.group(1) + "::" + description[:module.start()]
        offset = IMAGE_OFFSET.search(description)
        if offset is None:
            return "unmapped", description
        pc = int(offset.group(1), 16)
        index = bisect.bisect_right(starts, pc) - 1
        if index < 0 or pc >= spans[index][1]:
            return "unmapped", f"{binary_name}+0x{pc:x}"
        return "mapped", spans[index][2]

    def finalize():
        node = stack.pop()
        own = node["count"] - node["children"]
        if own < 0:
            raise ValueError("Sample child counts exceed parent count")
        counts[node["category"]] += own
        exclusive[(node["category"], node["name"])] += own

    in_graph = False
    roots = 0
    for line in sample.read_text().splitlines():
        if line == "Call graph:":
            in_graph = True
            continue
        if in_graph and line.startswith("Total number in stack"):
            break
        if not in_graph or not line.strip():
            continue
        match = FRAME.match(line)
        if not match:
            raise ValueError(f"Unrecognized call-tree line: {line[:90]}")
        indentation, count, description = match.groups()
        depth, count = len(indentation), int(count)
        while stack and stack[-1]["depth"] >= depth:
            finalize()
        if stack:
            stack[-1]["children"] += count
        else:
            roots += count
        category, name = label(description)
        if category == "mapped":
            inclusive[name] += count
        stack.append({"depth": depth, "count": count, "children": 0, "category": category, "name": name})
    while stack:
        finalize()
    if not roots or sum(counts.values()) != roots:
        raise ValueError("Incomplete sample graph accounting")
    mapped = [(name, count) for (category, name), count in exclusive.most_common() if category == "mapped" and count]
    return {"total_samples": roots, "exclusive_categories": dict(counts),
            "mapped_functions": [{"name": name, "exclusive_samples": count,
                                  "inclusive_samples": inclusive[name],
                                  "percent_all_samples": round(100 * count / roots, 3)} for name, count in mapped],
            "external_functions": [{"name": name, "exclusive_samples": count}
                                   for (category, name), count in exclusive.most_common() if category == "external" and count]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--symbols", required=True, type=Path)
    parser.add_argument("--sample", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = analyze(args.sample, args.binary.name, load_symbols(args.binary, args.symbols))
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"total_samples": report["total_samples"], "exclusive_categories": report["exclusive_categories"],
                      "top_functions": report["mapped_functions"][:12]}, indent=2))


if __name__ == "__main__":
    main()
