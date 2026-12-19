#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

try:
    import yaml
except ImportError:
    print("FAIL: PyYAML is required")
    raise SystemExit(2)

failed = False
for path in sorted(Path(".github").glob("**/*.yml")):
    try:
        yaml.safe_load(path.read_text())
    except yaml.YAMLError as exc:
        print(f"FAIL: {path}: {exc}")
        failed = True
    else:
        print(f"PASS: {path}")

actionlint = __import__("shutil").which("actionlint")
if actionlint:
    workflows = [str(path) for path in sorted(Path(".github/workflows").glob("*.yml"))]
    if workflows:
        proc = subprocess.run([actionlint, *workflows], text=True)
        if proc.returncode:
            failed = True
else:
    print("SKIP: actionlint is not installed")

raise SystemExit(1 if failed else 0)
