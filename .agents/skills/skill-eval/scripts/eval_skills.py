#!/usr/bin/env python3
import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]


def run_walkthrough(skill_dir, sandbox):
    walkthrough = skill_dir / "evals" / "walkthrough.sh"
    env = os.environ.copy()
    env["DO_HARNESS_ROOT"] = str(sandbox)
    proc = subprocess.run(
        ["bash", str(walkthrough)],
        cwd=sandbox,
        env=env,
        text=True,
        capture_output=True,
    )
    return proc.returncode == 0, proc.stderr.strip()


def grade_assertions(assertions, sandbox, walk_passed):
    failures = []
    for assertion in assertions:
        if assertion == "walk:":
            if not walk_passed:
                failures.append("walkthrough failed")
            continue
        if assertion.startswith("exists:"):
            path = sandbox / assertion.split(":", 1)[1]
            if not path.exists():
                failures.append(f"missing {path.relative_to(sandbox)}")
        elif assertion.startswith("absent:"):
            path = sandbox / assertion.split(":", 1)[1]
            if path.exists():
                failures.append(f"unexpected {path.relative_to(sandbox)}")
        elif assertion.startswith("contains:"):
            payload = assertion.split(":", 1)[1]
            path_text, separator, expected = payload.partition("|")
            if not separator:
                failures.append("invalid contains assertion")
                continue
            path = sandbox / path_text
            if not path.is_file():
                failures.append(f"missing residue {path_text}")
            elif expected not in path.read_text(errors="replace"):
                failures.append(f"{path_text} does not contain {expected!r}")
        else:
            failures.append(f"unsupported assertion {assertion!r}")
    return failures


def evaluate(skill_dir):
    fixture = skill_dir / "evals" / "evals.json"
    if not fixture.is_file():
        return 0, 1, ["missing evals/evals.json"]
    data = json.loads(fixture.read_text())
    cases = data.get("evals")
    if not isinstance(cases, list):
        return 0, 1, ["evals/evals.json has no evals array"]

    passed = 0
    failures = []
    for case in cases:
        with tempfile.TemporaryDirectory(prefix=f"{skill_dir.name}-eval-") as tmp:
            sandbox = Path(tmp)
            skill_copy = sandbox / ".agents" / "skills" / skill_dir.name
            skill_copy.parent.mkdir(parents=True)
            shutil.copytree(skill_dir, skill_copy)
            walkthrough = skill_copy / "evals" / "walkthrough.sh"
            walk_passed = True
            walk_error = ""
            if "walk:" in case.get("assertions", []):
                if not walkthrough.is_file():
                    walk_passed = False
                    walk_error = "missing evals/walkthrough.sh"
                else:
                    walk_passed, walk_error = run_walkthrough(skill_copy, sandbox)
            assertion_failures = grade_assertions(
                case.get("assertions", []),
                sandbox,
                walk_passed,
            )
            if walk_error:
                assertion_failures.append(walk_error)
            if assertion_failures:
                failures.append(f"case {case.get('id')}: {'; '.join(assertion_failures)}")
            else:
                passed += 1
    return passed, len(cases), failures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skill")
    args = parser.parse_args()

    skills_root = ROOT / ".agents" / "skills"
    if args.skill:
        skill_dirs = [skills_root / args.skill]
    else:
        skill_dirs = sorted(
            path
            for path in skills_root.iterdir()
            if path.is_dir() and (path / "evals" / "evals.json").is_file()
        )

    overall = 0
    possible = 0
    failed = False
    for skill_dir in skill_dirs:
        if not skill_dir.is_dir():
            print(f"FAIL {args.skill}: missing skill directory")
            failed = True
            continue
        try:
            passed, total, failures = evaluate(skill_dir)
        except (json.JSONDecodeError, OSError) as exc:
            print(f"FAIL {skill_dir.name}: {exc}")
            failed = True
            continue
        overall += passed
        possible += total
        if failures:
            failed = True
            print(f"FAIL {skill_dir.name}:")
            for failure in failures:
                print(f"  - {failure}")
        else:
            print(f"PASS {skill_dir.name}: {passed}/{total}")
    if overall == 0 and possible == 0:
        print("FAIL: no eval fixtures found")
        failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
