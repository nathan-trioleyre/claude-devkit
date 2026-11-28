# Interview + tooling level Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `/claude-devkit` interviews the user (project-dependent questions, pre-filled from code analysis), writes business context into a dedicated imported file, and supports a single `tooling_level` (full/light/none) for users who want no linter/formatter.

**Architecture:** Two additive context keys (`business`, `tooling_level`) flow through the existing `apply.py apply --context -` path and are persisted in `.claude/kit.json` so `sync`/`doctor` stay consistent. The interview itself lives in `SKILL.md` (Claude asks, then fills the context JSON); the script only validates, renders and stores. A new `kitlib/business.py` owns business rendering; `tooling.analyze_tooling` owns the level.

**Tech Stack:** Python 3.9+ stdlib only, `unittest`.

**Spec:** `docs/superpowers/specs/2026-11-28-interview-and-tooling-level-design.md`

## Global Constraints

- No external dependencies; Python 3.9+ (`from __future__ import annotations`).
- `CLAUDE.md` stays under ~60 lines of kit output; business detail lives in `.claude/context/project.md`, imported with `@.claude/context/project.md`.
- Never overwrite an existing `project.md` or `CLAUDE.md` (`write_non_destructive`, `.proposed` pattern).
- Never invent business content: unanswered = empty; `CLAUDE.md` keeps `PLACEHOLDER` (`_To be completed._`).
- Changing `base/` (the template) => bump `VERSION` 1.12.0 -> 1.13.0. No hook is modified, so no hook marker bump.
- Commits: Conventional Commits in English, directly on `main`, tests green at each commit, trailer `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- Test command: `python -m unittest discover -s tests -v`; profile check: `python skills/claude-devkit/scripts/apply.py validate`.
- Write files containing backslashes with the Write tool, not shell heredocs.

## Review Focus

- Invalid `tooling_level` (e.g. `"heavy"`) in context or kit.json: clear `SystemExit`, nothing written.
- `light`/`none` with a project that already uses ruff/black/etc.: existing-tool flow (conflict/keep) is unchanged, the level never removes a tool the project has.
- Explicit `decisions` `adopt_kit` for a concern beats the level.
- `business` with non-string values, whitespace-only values or unknown keys: wrong type => `SystemExit`; empty/whitespace dropped; unknown keys ignored; all-empty => no `project.md`, placeholder in `CLAUDE.md`.
- Re-run with identical answers => no `.proposed`; hand-edited `project.md` is never overwritten; `sync` (empty context) keeps stored `business` and `tooling_level`.

---

### Task 1: tooling level in the engine

**Files:**
- Modify: `skills/claude-devkit/scripts/kitlib/core.py` (constants), `kitlib/tooling.py`, `kitlib/project.py` (`run`, `write_kit_json`, `cmd_decide`), `kitlib/audit.py`, `kitlib/doctor.py`, `kitlib/ci.py`, `kitlib/scaffold.py`
- Test: `tests/test_tooling.py` (new class `TestToolingLevel`)

**Interfaces:**
- Produces in `core.py`: `TOOLING_LEVELS = ("full", "light", "none")`; `LEVEL_SKIPPED_CONCERNS: dict[str, frozenset]` with `"light"` = `{"formatter","linter","lint-config","analyzers"}` and `"none"` = light plus `"typechecker"` (never `package-manager` nor `tests`; `"full"` absent).
- Produces in `tooling.py`: `resolve_tooling_level(ctx: dict, previous: dict) -> str` (ctx value, else previous kit.json `tooling_level`, else `"full"`; invalid => `SystemExit` naming the allowed values) and `analyze_tooling(project, profiles, decisions, level: str = "full") -> list` with a new status `"level"` (effective `"skip"`).
- `level` status rule, placed right after the existing "recorded skip" branch inside `if not existing:`: concern in `LEVEL_SKIPPED_CONCERNS[level]`, no `kit_evidence`, and no recorded `adopt_kit`/`keep_both` decision => `status, effective = "level", "skip"`. Everything else falls through unchanged (existing tools, kit evidence, explicit decisions).
- `kit.json` gains `"tooling_level"`; every `analyze_tooling` caller passes `kit_json.get("tooling_level", "full")` (in `run`, the resolved level).

- [ ] **Step 1: Write failing tests in `TestToolingLevel`** (use `kit_with_real_profiles(t, "python")`, `write`, `audit`, `kit_json` helpers already in the file; context via `run_apply(apply_bin, "apply", ..., "--context", "-", input=json.dumps({...}))`):
  - `test_full_reports_missing_tooling_light_does_not`: empty-ish project (`pyproject.toml` with `[project]`); `audit` has non-empty `missing_tooling` by default; after applying with `{"tooling_level": "light"}`, `audit` has empty `missing_tooling`.
  - `test_light_drops_format_and_lint_but_keeps_tests`: after apply with light, `kit_json["format_rules"] == []`, `kit_json["lint_rules"] == []`, `"ruff" not in kit_json["verify_command"]`, `"pytest" in kit_json["verify_command"]`, `kit_json["tooling_level"] == "light"`.
  - `test_none_also_skips_typechecker_not_package_manager`: unit-level via `kitlib.tooling.analyze_tooling` import (see `TestEngineHardening._kitlib` for how tests import kitlib) with level `"none"`: concern `typechecker` effective `skip`, `package-manager` effective not `skip`.
  - `test_existing_tool_unaffected_by_level`: project with `[tool.black]`, apply light => `audit` still lists the formatter conflict (`pending`) and it is not status `level`.
  - `test_explicit_adopt_kit_beats_level`: context `{"tooling_level":"light","decisions":{"python":{"formatter":"adopt_kit"}}}` => `kit_json["format_rules"][0]["command"][0] == "ruff"`.
  - `test_invalid_level_aborts_without_writing`: `{"tooling_level":"heavy"}` => non-zero exit, stderr mentions `full`, `light`, `none`, no `.claude/kit.json`.
  - `test_sync_keeps_level`: apply light, then `sync`; `kit_json["tooling_level"] == "light"`.

- [ ] **Step 2: Run** `python -m unittest tests.test_tooling.TestToolingLevel -v`. Expected: FAIL.

- [ ] **Step 3: Implement** the constants, `resolve_tooling_level`, the new `analyze_tooling` branch, passing the level at all six call sites (`audit.py`, `ci.py`, `doctor.py`, `project.py` x2, `scaffold.py`), `write_kit_json` persisting `tooling_level` (pass it via `extra`), `audit.py` excluding status `"level"` from `tooling` and adding a top-level `"tooling_level"` key, and `doctor.py` adding an `oks` line `tooling <stack>/<concern>: skipped (tooling_level=<level>)` for status `"level"`. In `run`, resolve the level with `resolve_tooling_level(ctx, previous)` before `analyze_tooling`.

- [ ] **Step 4: Run** `python -m unittest discover -s tests -v`. Expected: all PASS (existing tests unchanged).

- [ ] **Step 5: Commit** `feat(apply): add tooling_level (full|light|none) to skip lint/format tooling`

### Task 2: business context file and CLAUDE.md section

**Files:**
- Create: `skills/claude-devkit/scripts/kitlib/business.py`, `tests/test_business.py`
- Modify: `base/CLAUDE.md.template`, `kitlib/project.py` (`run`), `kitlib/render.py` (`render_local_delta`), `kitlib/ignore.py`, `kitlib/uninstall.py`, `VERSION` (1.13.0)

**Interfaces:**
- Produces in `business.py`:
  - `BUSINESS_FIELDS = ("purpose", "users", "glossary", "rules", "constraints")`; `PROJECT_CONTEXT_LABEL = ".claude/context/project.md"`.
  - `normalize_business(raw: object) -> dict[str, str]`: `None`/missing => `{}`; non-dict or a non-string value => `SystemExit("--context: 'business' ...")`; strips values, drops empty, ignores unknown keys.
  - `merge_business(previous: dict, incoming: dict) -> dict`: incoming fields override per field; previous kept otherwise.
  - `render_project_context(business: dict) -> str`: `""` when empty; else `# Business context` plus one `## <Title>` section per answered field in `BUSINESS_FIELDS` order, titles `Purpose`, `Users`, `Glossary`, `Business rules (never break)`, `Constraints`; ends with newline.
  - `render_business_summary(business: dict) -> str`: `""` when empty; else `- Purpose: <one line>` and `- Users: <one line>` (only those answered, whitespace collapsed to one line, truncated to 160 chars) then `Details: @.claude/context/project.md`.
- Template: new `## Business context\n{{BUSINESS}}` section directly after `{{DESCRIPTION}}` and before `## Stack`; value = summary or `PLACEHOLDER`.
- `run()` (full mode only): `business = merge_business(previous.get("business", {}), normalize_business(ctx.get("business")))`; stored in kit.json under `"business"`; if `render_project_context(business)` is non-empty, `write_non_destructive(project / PROJECT_CONTEXT_LABEL, PROJECT_CONTEXT_LABEL, text, dry, report, state=rendered_state)`. In `sync` (`full=False`) nothing is rendered but `business` is carried over in kit.json.
- Shared mode: add `.claude/context/*.proposed` to `GITIGNORE_LINES`. Local mode: add `PROJECT_CONTEXT_LABEL` and `.claude/context/*.proposed` to `exclude_paths`; `render_local_delta` includes `## Business context` (summary) when set.
- `uninstall.py`: treat `.claude/context/project.md` like the rules files (left in place, listed for manual review).

- [ ] **Step 1: Write failing tests** in `tests/test_business.py` (use `copy_kit`, `make_profile`, `run_apply` from `test_apply`; context passed via `--context -`):
  - Unit: `normalize_business({"purpose": "  A  ", "users": "", "x": "y"}) == {"purpose": "A"}`; `normalize_business({"purpose": 3})` and `normalize_business("text")` raise `SystemExit`; `merge_business` per-field override; `render_project_context({})  == ""`; summary collapses newlines and ends with `@.claude/context/project.md`; sections appear only for answered fields.
  - `test_apply_writes_project_md_and_claude_md_import`: `.claude/context/project.md` exists with `## Purpose`; `CLAUDE.md` contains `## Business context` and `@.claude/context/project.md`; `kit.json["business"]["purpose"]` set.
  - `test_without_business_keeps_placeholder_and_no_file`: no `project.md`; `CLAUDE.md` Business section is `_To be completed._`.
  - `test_rerun_same_answers_no_proposed_and_edited_file_kept`: second identical apply => no `*.proposed`; after hand-editing `project.md` and re-running with identical context, content unchanged and no `.proposed`.
  - `test_changed_answers_propose_not_overwrite`: changed `purpose` on re-run with an edited `project.md` => `project.md.proposed` written, original untouched.
  - `test_sync_keeps_business`: after `sync`, `kit.json["business"]` unchanged and `project.md` untouched.
  - `test_local_mode_excludes_project_md`: `apply --local` in a `git init` project => `.git/info/exclude` contains `.claude/context/project.md`.
  - `test_uninstall_leaves_project_md`: `uninstall` keeps `.claude/context/project.md` and mentions it.

- [ ] **Step 2: Run** `python -m unittest tests.test_business -v`. Expected: FAIL (import error / missing behavior).

- [ ] **Step 3: Implement** `business.py`, the template section, `run()` wiring (including the `values["BUSINESS"]` key and `render_local_delta`), ignore lines, uninstall handling, and bump `VERSION` to `1.13.0`.

- [ ] **Step 4: Run** `python -m unittest discover -s tests -v`. Expected: all PASS. Fix any existing test that asserts exact `CLAUDE.md` content or placeholder counts by updating it to the new section (the new placeholder is expected).

- [ ] **Step 5: Commit** `feat(apply): add business context file and CLAUDE.md section`

### Task 3: interview in the skill, docs and CLI help

**Files:**
- Modify: `skills/claude-devkit/SKILL.md`, `skills/claude-devkit/scripts/apply.py` (docstring and `--context` help), `README.md`, `profiles/README.md` only if it documents the context keys (grep first)

- [ ] **Step 1: Update `SKILL.md`:**
  - Frontmatter `argument-hint`: add `interview`; new mode bullet `interview`: Steps 0, 1, 1b, 1c (interview), then `APPLY apply` with the new context (differing `project.md` => `.proposed`, merged per Step 5 rules).
  - New **Step 1c: Interview** (renumber the fast path to Step 1d and fix every "Step 1c" reference, including the Rules section). Content, in this order:
    1. Questions are **project-dependent**: Claude chooses and words them from Steps 1/1b, max 6, one at a time, each with a pre-filled answer from the analysis (README, manifests, audit) to confirm/edit/skip; ask nothing the code already answers; a library gets no deployment question, a regulated domain gets a compliance question.
    2. Candidate topics: purpose and users; domain vocabulary; business rules never to break; constraints (sensitive data, integrations, deployment); tooling level (only offer when `audit.tooling_level`/`missing_tooling` make it relevant; options `full`/`light` (no formatter/linter)/`none`); extras (CI, pre-commit, editorconfig: reuse Step 3c).
    3. Re-runs: read `.claude/kit.json` (`business`, `tooling_level`) and only ask to confirm.
    4. Never invent answers; unanswered stays empty; warn the user not to put secrets in answers; keep `project.md` content to about 40 lines.
    5. Output goes into the Step 3 context JSON as `"business": {"purpose","users","glossary","rules","constraints"}` (strings) and `"tooling_level": "full|light|none"`.
  - Step 3 context JSON example and bullets: document both keys; Step 3c: skip concerns already withheld by the level (`light`/`none` => no formatter/linter preset offer); fast path ("Apply all") never fabricates business answers.
- [ ] **Step 2: Update `apply.py`** module docstring/`--context` help to list `business` and `tooling_level`; **README.md**: `/claude-devkit interview` row in the commands table, a short "Interview and business context" paragraph, `.claude/context/project.md` in the layer list, `tooling_level` mention under "Projects with an existing setup" or a new short subsection.
- [ ] **Step 3: Verify:** `python -m unittest discover -s tests -v` (all PASS), `python skills/claude-devkit/scripts/apply.py validate` (no errors), and grep that no stale "Step 1c" reference remains: `rg "Step 1c" skills README.md`.
- [ ] **Step 4: Commit** `feat(skills): add project-dependent interview and interview mode` (docs-only README part may go in the same commit).
