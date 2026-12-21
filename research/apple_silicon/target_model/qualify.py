#!/usr/bin/env python3
"""Replay target validity and the existing pure MIR theorem at the ARM64 target."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
GUARANTEES = REPO / "rattle/logic/guarantees/tests"


def check(antt, project, inputs, log):
    result = subprocess.run([str(antt), "check", "--no-cache", inputs],
                            cwd=project, text=True, capture_output=True)
    log.write_text(result.stdout + result.stderr)
    return result


def copy_project(source, destination):
    destination.mkdir(parents=True)
    shutil.copytree(source / "src", destination / "src")
    config = json.loads((source / "antt-project.json").read_text())
    config["mounts"] = {name: str((source / path).resolve()) for name, path in config["mounts"].items()}
    (destination / "antt-project.json").write_text(json.dumps(config, indent=2) + "\n")


def replace_once(path, old, new):
    source = path.read_text()
    if source.count(old) != 1:
        raise RuntimeError(f"Expected exactly one original statement in {path.name}")
    path.write_text(source.replace(old, new, 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--antt", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    antt = args.antt.resolve()
    check(antt, HERE, "src", output / "target.log").check_returncode()

    target_mutation = output / "target_mutation"
    copy_project(HERE, target_mutation)
    replace_once(target_mutation / "src/Lib.antt", "arm64_macos.page_size ≡ 16384", "arm64_macos.page_size ≡ 4096")
    result = check(antt, target_mutation, "src", output / "target_mutation.log")
    if result.returncode != 1 or "native-page-size" not in result.stdout + result.stderr:
        raise RuntimeError("The deliberate wrong-target assertion was not rejected")

    pure = output / "pure_mir"
    copy_project(GUARANTEES, pure)
    model = pure / "src/Seven.antt"
    replace_once(model, "from RattleLanguage.Target use Target, x86_64", "from RattleLanguage.Target use Target, arm64_macos")
    replace_once(model, "bare = record x86_64 { has_system_calls = false; has_mapping = false; has_threads = false }", "bare = arm64_macos")
    check(antt, pure, "src/Seven.antt", output / "pure_mir.log").check_returncode()

    mutation = output / "pure_mir_mutation"
    shutil.copytree(pure, mutation)
    replace_once(mutation / "src/Seven.antt", "ensures = λ status _. status ≡ 7;", "ensures = λ status _. status ≡ 8;")
    result = check(antt, mutation, "src/Seven.antt", output / "pure_mir_mutation.log")
    if result.returncode != 1 or "after_own_step" not in result.stdout + result.stderr:
        raise RuntimeError("The deliberately false pure MIR result was not rejected")

    evidence = {"target_validity": "passed", "wrong_page_size_rejected": True,
                "pure_arm64_target_mir": "passed", "wrong_program_result_rejected": True,
                "scope": "Generic MIR semantics at arm64_macos with no system-call model and bare loader; no native executable claim."}
    (output / "summary.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
