#!/usr/bin/env python3
"""Release checks for crash-test: versions, Boardroom files, triggers, attribution.

Usage: python3 scripts/check_release.py

Exit code 1 if any FAIL, otherwise 0.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "crash-test" / "SKILL.md"
PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
CHANGELOG = ROOT / "CHANGELOG.md"
README = ROOT / "README.md"
EVALS = ROOT / "evals" / "trigger-cases.md"
REFS = ROOT / "skills" / "crash-test" / "references"

REQUIRED_TRIGGERS = [
    "crash test this",
    "second opinion",
    "council",
    "review panel",
    "pressure-test this",
    "I don't trust this answer",
    "board of directors",
    "premortem",
    "devil's advocate",
    "innovation lab",
    "strategic retreat",
]

REQUIRED_REF_MARKERS = {
    "boardroom.md": [
        "Neutral-framing check",
        "Executive Session",
        "Devil's Advocate / Premortem",
        "Innovation Lab",
        "Strategic Retreat",
        "Proceed",
        "Modify",
        "Test",
        "Postpone",
        "Abandon",
        "Final Vote Tally",
        "Winning plan",
        "Failure modes caught",
        "Dissent",
        "Next action",
        "shared context",
    ],
    "strategic-lenses.md": [
        "simulated strategic lenses",
        "**Risk**",
        "**Math**",
        "**Attention**",
        "**Speed**",
        "**Taste**",
        "orthogonal tension",
        "Systems Architect",
        "Security Auditor",
        "Product Designer",
        "Growth Marketer",
        "Skeptical CFO",
    ],
    "boardroom-prompt.md": [
        "simulated strategic lenses",
        "Independence: shared context",
        "True parallel reasoning",
        "Separate memory",
        "Private 1:1 follow-ups",
        "You are the chair of a five-seat Boardroom",
    ],
}

# Distinctive article wording that must not be copied into this repo.
FORBIDDEN_SNIPPETS = [
    "Your AI is lying to you",
    "hype man to rubber-stamp",
    "Confirm you understand the charter in one sentence",
    "How to Build Your Own AI Board of Directors in 60 Seconds (Copy-Paste Setup for 2027)",
]


def fail(msg: str, fails: list[str]) -> None:
    fails.append(msg)


def frontmatter_version(text: str) -> str | None:
    match = re.search(r"^version:\s*([0-9]+\.[0-9]+\.[0-9]+)\s*$", text, re.M)
    return match.group(1) if match else None


def description_text(text: str) -> str:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return ""
    block = match.group(1)
    desc = re.search(r"^description: >-\n((?:  .*\n)+)", block, re.M)
    if desc:
        return " ".join(line[2:].strip() for line in desc.group(1).splitlines())
    plain = re.search(r"^description:\s*(.+)$", block, re.M)
    return plain.group(1).strip() if plain else ""


def changelog_latest(text: str) -> str | None:
    match = re.search(r"^##\s+([0-9]+\.[0-9]+\.[0-9]+)\b", text, re.M)
    return match.group(1) if match else None


def main() -> int:
    fails: list[str] = []

    for path in (SKILL, PLUGIN, CHANGELOG, README, EVALS):
        if not path.is_file():
            fail(f"missing {path.relative_to(ROOT)}", fails)

    if fails:
        for msg in fails:
            print(f"FAIL  {msg}")
        print(f"\n{len(fails)} fail")
        return 1

    skill_text = SKILL.read_text(encoding="utf-8")
    skill_version = frontmatter_version(skill_text)
    plugin_version = json.loads(PLUGIN.read_text(encoding="utf-8")).get("version")
    changelog_version = changelog_latest(CHANGELOG.read_text(encoding="utf-8"))

    if not skill_version:
        fail("SKILL.md has no version", fails)
    if skill_version != plugin_version:
        fail(f"plugin.json version {plugin_version!r} != SKILL.md {skill_version!r}", fails)
    if skill_version != changelog_version:
        fail(f"CHANGELOG.md latest {changelog_version!r} != SKILL.md {skill_version!r}", fails)

    desc = description_text(skill_text).lower()
    for trigger in REQUIRED_TRIGGERS:
        if trigger.lower() not in desc:
            fail(f"description missing trigger {trigger!r}", fails)
    if "use when" not in desc:
        fail("description missing 'Use when'", fails)
    if "not for" not in desc:
        fail("description missing 'Not for'", fails)

    body = skill_text.split("---", 2)[-1]
    for rel in (
        "references/boardroom.md",
        "references/strategic-lenses.md",
        "references/boardroom-prompt.md",
    ):
        if f"`{rel}`" not in body:
            fail(f"SKILL.md does not point at {rel}", fails)
        if not (SKILL.parent / rel).is_file():
            fail(f"missing skills/crash-test/{rel}", fails)

    for name, markers in REQUIRED_REF_MARKERS.items():
        path = REFS / name
        if not path.is_file():
            fail(f"missing references/{name}", fails)
            continue
        text = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in text:
                fail(f"references/{name} missing {marker!r}", fails)

    readme = README.read_text(encoding="utf-8")
    changelog = CHANGELOG.read_text(encoding="utf-8")
    for blob, label in ((readme, "README.md"), (skill_text, "SKILL.md"), (changelog, "CHANGELOG.md")):
        if "@DotComParker" not in blob:
            fail(f"{label} missing Parker attribution handle", fails)
        if "https://x.com/DotComParker/status/2136549871700320561" not in blob:
            fail(f"{label} missing Parker article link", fails)

    evals = EVALS.read_text(encoding="utf-8")
    for needle in (
        "board of directors",
        "premortem",
        "devil's advocate",
        "innovation lab",
        "strategic retreat",
        "what is the capital of France?",
        "review this diff for defects",
    ):
        if needle not in evals:
            fail(f"evals/trigger-cases.md missing {needle!r}", fails)

    repo_text = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts:
            continue
        if path.suffix.lower() not in {".md", ".json", ".txt"}:
            continue
        repo_text.append(path.read_text(encoding="utf-8", errors="replace"))
    joined = "\n".join(repo_text)
    for snippet in FORBIDDEN_SNIPPETS:
        if snippet in joined:
            fail(f"copied article wording found: {snippet!r}", fails)

    # Existing modes must remain documented.
    for needle in ("Plan debate mode", "The four members", "The Operator"):
        if needle not in skill_text:
            fail(f"SKILL.md lost existing section {needle!r}", fails)

    for msg in fails:
        print(f"FAIL  {msg}")
    if not fails:
        print("OK    release checks passed")
    print(f"\n{len(fails)} fail")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
