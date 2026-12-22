"""Regression test: the test and check callers run on pushes to dev.

Issue: OpenVoiceOS/ovos-PHAL-plugin-alsa#59

The callers triggered only on `pull_request` and `workflow_dispatch`, so a
push to `dev` produced no CI run and the branch head carried no test result.
The parser is stdlib-only: PyYAML is not a test dependency, and its YAML 1.1
loader reads the key `on` as a boolean.
"""

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_DIR = REPO_ROOT / ".github" / "workflows"

# The test and check callers that must run on every push to dev.
PUSH_CALLERS = [
    "build-tests.yml",
    "license_check.yml",
    "lint.yml",
    "opm-check.yml",
    "coverage.yml",
    "repo-health.yml",
]


def parse_triggers(text):
    """Return the `on:` block of a workflow as {trigger: {key: value}}.

    Supports the shapes this repo uses: a block `on:` mapping whose entries
    are `name:` or `name:` with a nested `branches:` given as an inline list
    (`[dev, main]`) or as block list items (`- dev`).
    """
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == "on:"), None)
    if start is None:
        return {}
    triggers = {}
    current = None
    last_key = None
    for line in lines[start + 1:]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            break
        if indent == 2:
            current = stripped.partition(":")[0].strip()
            triggers[current] = {}
            last_key = None
        elif current is not None:
            if stripped.startswith("- "):
                if last_key is not None:
                    triggers[current].setdefault(last_key, [])
                    triggers[current][last_key].append(stripped[2:].strip())
                continue
            key, _, value = stripped.partition(":")
            last_key = key.strip()
            value = value.strip()
            if value.startswith("[") and value.endswith("]"):
                triggers[current][last_key] = [
                    v.strip() for v in value[1:-1].split(",") if v.strip()
                ]
            elif value:
                triggers[current][last_key] = value
            else:
                triggers[current][last_key] = []
    return triggers


def push_branches(triggers):
    """Return the branch list of the push trigger, or None when absent."""
    push = triggers.get("push")
    if push is None:
        return None
    branches = push.get("branches")
    if branches is None:
        return ["*"]  # no branch filter: the trigger runs on every branch
    if isinstance(branches, list):
        return branches
    return [branches]


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="OpenVoiceOS/ovos-PHAL-plugin-alsa#59",
)
def test_check_callers_run_on_push_to_dev():
    """Each test and check caller runs on a push to dev, not only on PRs."""
    problems = []
    for name in PUSH_CALLERS:
        path = WORKFLOW_DIR / name
        if not path.is_file():
            problems.append(f"{name}: file missing")
            continue
        branches = push_branches(parse_triggers(path.read_text(encoding="utf-8")))
        if branches is None:
            problems.append(f"{name}: no `push` trigger under `on:`")
        elif "dev" not in branches and "*" not in branches:
            problems.append(f"{name}: push branches {branches} do not include dev")
    assert not problems, "callers without push CI on dev:\n" + "\n".join(problems)
