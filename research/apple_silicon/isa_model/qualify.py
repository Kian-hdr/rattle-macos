#!/usr/bin/env python3
"""Qualify the initial instruction model, with an independent assembler and hardware fixture."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
EXPECTED = bytes.fromhex("200580d200040091c0035fd6")


def run(command, cwd, log):
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True)
    log.write_text(result.stdout + result.stderr)
    return result


def object_text(path):
    data = path.read_bytes()
    magic, cpu, _, filetype, count, _, _, _ = struct.unpack_from("<IiiIIIII", data)
    if magic != 0xFEEDFACF or cpu != 0x0100000C or filetype != 1:
        raise ValueError("Expected native ARM64 Mach-O object")
    offset = 32
    for _ in range(count):
        cmd, length = struct.unpack_from("<II", data, offset)
        if cmd == 0x19:
            segment = struct.unpack_from("<II16sQQQQiiII", data, offset)
            for index in range(segment[9]):
                section = struct.unpack_from("<16s16sQQIIIIIIII", data, offset + 72 + index * 80)
                if section[0].rstrip(b"\0") == b"__text" and section[1].rstrip(b"\0") == b"__TEXT":
                    size, start = section[3], section[4]
                    return data[start:start + size]
        offset += length
    raise ValueError("Missing Mach-O __TEXT,__text")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--antt", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    kernel = str(args.antt.resolve())
    positive = run([kernel, "check", "--no-cache", "src"], HERE, output / "positive.log")
    positive.check_returncode()

    mutation = output / "mutation"
    (mutation / "src").mkdir(parents=True)
    config = json.loads((HERE / "antt-project.json").read_text())
    config["mounts"] = {"std": str(REPO / "antt/lib"), "native": str(REPO / "antt/lib/native")}
    (mutation / "antt-project.json").write_text(json.dumps(config) + "\n")
    model = (HERE / "src/Lib.antt").read_text()
    old = "decode (word-of-bytes 32 5 128 210) ≡ some (movz 0 41 0)"
    new = "decode (word-of-bytes 64 5 128 210) ≡ some (movz 0 41 0)"
    if model.count(old) != 1:
        raise RuntimeError("Expected exactly one unchanged negative-control statement")
    (mutation / "src/Lib.antt").write_text(model.replace(old, new, 1))
    negative = run([kernel, "check", "--no-cache", "src"], mutation, output / "negative.log")
    if negative.returncode != 1 or "decode-movz-x0-41" not in (negative.stdout + negative.stderr):
        raise RuntimeError("The deliberate instruction-byte mutation was not rejected as expected")

    obj = output / "fixture.o"
    binary = output / "fixture"
    run(["/usr/bin/clang", "-arch", "arm64", "-c", str(HERE / "fixture.s"), "-o", str(obj)],
        HERE, output / "assemble.log").check_returncode()
    text = object_text(obj)
    if text != EXPECTED:
        raise RuntimeError(f"Independent assembler emitted {text.hex()}, expected {EXPECTED.hex()}")
    run(["/usr/bin/clang", "-arch", "arm64", str(obj), str(HERE / "fixture.c"), "-o", str(binary)],
        HERE, output / "link.log").check_returncode()
    run([str(binary)], HERE, output / "native.log").check_returncode()
    evidence = {"model_check": "passed", "byte_mutation_rejected": True,
                "assembler_text_hex": text.hex(), "native_result": 42,
                "native_execution_exit": 0,
                "files": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sorted(output.iterdir()) if path.is_file()}}
    (output / "summary.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
