---
name: skill-eval
description: >
  Evaluate repository agent skills with hermetic fixture cases and graded
  residue. Use when adding a skill, changing skill guidance, or determining
  whether a skill provides a measurable lift.
license: MIT
---

# Skill Evaluation

Skills are executable guidance, so they need deterministic evidence.

## Layout

Every maintained skill should contain:

```text
<skill-name>/
├── SKILL.md
├── evals/evals.json
└── evals/walkthrough.sh
```

The fixture is valid JSON with `skill_name` and an `evals` array. Each case
contains a stable `id`, prompt, expected output, kind, and graded assertions.

## Run

Evaluate one skill:

```sh
python3 .agents/skills/skill-eval/scripts/eval_skills.py --skill <name>
```

Evaluate every skill that has fixtures:

```sh
python3 .agents/skills/skill-eval/scripts/eval_skills.py
```

Validate structure before evaluation:

```sh
python3 .agents/skills/skill-creator/scripts/quick_validate.py \
  .agents/skills/<name>
```

## Assertion prefixes

- `walk:` runs `evals/walkthrough.sh` and grades residue afterward.
- `exists:<path>` requires a residue file or directory.
- `absent:<path>` requires no residue at that path.
- `contains:<path>|<text>` requires text in residue.

Walkthroughs must:

- use `set -euo pipefail`;
- accept `DO_HARNESS_ROOT` as the sandbox root;
- write only under that root; and
- leave clear residue for graded assertions.
