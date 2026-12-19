#!/usr/bin/env python3
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "scrim" / "Cargo.toml"
TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
CONVENTIONAL_RE = re.compile(
    r"^(BREAKING CHANGE|[a-z][a-z0-9-]*)(?:\([^)]*\))?!?:\s*(.*)$",
    re.IGNORECASE,
)


def git(*args):
    return subprocess.run(
        ["git", "-C", str(ROOT), *args],
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    ).stdout.strip()


def current_version():
    match = re.search(
        r'(?m)^\[package\]\s*$.*?^version\s*=\s*"([^"]+)"',
        MANIFEST.read_text(),
        re.DOTALL,
    )
    if not match:
        raise SystemExit("could not find scrim package version")
    return tuple(int(part) for part in match.group(1).split("."))


def latest_tag():
    tags = git("tag", "--merged", "HEAD", "--sort=-v:refname").splitlines()
    for tag in tags:
        if TAG_RE.match(tag):
            return tag
    return None


def subjects_since(tag):
    if tag:
        output = git("log", "--format=%s%x1f%B%x1e", f"{tag}..HEAD")
    else:
        output = git("log", "--format=%s%x1f%B%x1e")
    records = [record for record in output.split("\x1e") if record.strip()]
    return [record.replace("\x1f", "\n").strip() for record in records]


def bump_for(lines):
    breaking = False
    feature = False
    fix = False
    subjects = []

    for line in lines:
        record = line.strip()
        if not record:
            continue
        subject = record.split("\n", 1)[0].strip()
        subjects.append(subject)
        if "BREAKING CHANGE:" in record.upper():
            breaking = True
            continue
        match = CONVENTIONAL_RE.match(subject)
        if not match:
            continue
        kind = match.group(1).lower()
        if "!" in subject.split(":", 1)[0]:
            breaking = True
        if kind == "feat":
            feature = True
        elif kind in {"fix", "perf"}:
            fix = True

    if breaking:
        bump = "major"
    elif feature:
        bump = "minor"
    elif fix:
        bump = "patch"
    else:
        bump = "none"
    return bump, subjects


def next_version(current, bump):
    major, minor, patch = current
    if bump == "major":
        return major + 1, 0, 0
    if bump == "minor":
        return major, minor + 1, 0
    if bump == "patch":
        return major, minor, patch + 1
    return current


def set_version(version):
    if not re.match(r"^\d+\.\d+\.\d+$", version):
        raise SystemExit("version must be MAJOR.MINOR.PATCH")
    text = MANIFEST.read_text()
    updated, count = re.subn(
        r'(?m)^version\s*=\s*"[^"]+"',
        f'version = "{version}"',
        text,
        count=1,
    )
    if count != 1:
        raise SystemExit("could not update scrim/Cargo.toml")
    MANIFEST.write_text(updated)
    subprocess.run(
        ["cargo", "check", "--locked", "--manifest-path", str(MANIFEST)],
        cwd=ROOT,
        check=False,
    )
    # --locked may reject an existing lockfile during the first cargo check.
    subprocess.run(
        ["cargo", "check", "--manifest-path", str(MANIFEST)],
        cwd=ROOT,
        check=True,
    )


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "next"
    tag = latest_tag()
    current = current_version()
    bump, subjects = bump_for(subjects_since(tag))
    next_v = next_version(current, bump)

    if command == "next":
        print(
            json.dumps(
                {
                    "basis": tag,
                    "current": ".".join(map(str, current)),
                    "bump": bump,
                    "next": ".".join(map(str, next_v)),
                    "release_worthy": sum(
                        1
                        for line in subjects
                        if re.match(
                            r"^(feat|fix|perf|[a-z][a-z0-9-]*\([^)]*\)!?|BREAKING CHANGE)",
                            line,
                            re.I,
                        )
                    ),
                    "commits": len(
                        [
                            line
                            for line in subjects
                            if line and not line.startswith("BREAKING CHANGE:")
                        ]
                    ),
                }
            )
        )
    elif command == "bump":
        print(bump)
    elif command == "set":
        if len(sys.argv) != 3:
            raise SystemExit("usage: release_version.py set MAJOR.MINOR.PATCH")
        set_version(sys.argv[2])
    else:
        raise SystemExit("usage: release_version.py [next|bump|set]")


if __name__ == "__main__":
    main()
