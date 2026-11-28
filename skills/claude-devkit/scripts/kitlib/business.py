"""Business context: answers from the interview, rendered into .claude/context/project.md and a CLAUDE.md summary."""

from __future__ import annotations

PROJECT_CONTEXT_LABEL = ".claude/context/project.md"
BUSINESS_FIELDS = ("purpose", "users", "glossary", "rules", "constraints")
_TITLES = {
    "purpose": "Purpose",
    "users": "Users",
    "glossary": "Glossary",
    "rules": "Business rules (never break)",
    "constraints": "Constraints",
}
_SUMMARY_MAX = 160


def normalize_business(raw: object) -> dict:
    """Validate the context's 'business' object: only known fields, string values ('' means: clear the field)."""
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise SystemExit("--context: 'business' must be an object {purpose, users, glossary, rules, constraints}.")
    out = {}
    for key in BUSINESS_FIELDS:
        value = raw.get(key)
        if value is None:
            continue
        if not isinstance(value, str):
            raise SystemExit(f"--context: business.{key} must be a string.")
        out[key] = value.strip()  # an empty string is kept on purpose: it clears the stored field on merge
    return out


def merge_business(previous: dict, incoming: dict) -> dict:
    """Incoming answers override per field; previously stored ones are kept otherwise."""
    merged = {**{k: v for k, v in (previous or {}).items() if k in BUSINESS_FIELDS}, **incoming}
    return {k: v for k, v in merged.items() if v}


def render_project_context(business: dict) -> str:
    sections = [f"## {_TITLES[k]}\n{business[k]}" for k in BUSINESS_FIELDS if business.get(k)]
    if not sections:
        return ""
    return "# Business context\n\n" + "\n\n".join(sections) + "\n"


def _one_line(text: str) -> str:
    line = " ".join(text.split())
    return line if len(line) <= _SUMMARY_MAX else line[:_SUMMARY_MAX - 1].rstrip() + "…"


def render_business_summary(business: dict) -> str:
    """Short block for CLAUDE.md: purpose/users in one line each, then the @import of the full file."""
    lines = [f"- {label}: {_one_line(business[key])}"
             for key, label in (("purpose", "Purpose"), ("users", "Users")) if business.get(key)]
    if not render_project_context(business):
        return ""
    lines.append(f"Details: @{PROJECT_CONTEXT_LABEL}")
    return "\n".join(lines)
