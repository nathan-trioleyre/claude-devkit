# Interview + tooling level (design)

## Intent
`/claude-devkit` fills the harness from code analysis only, so Claude never learns the business side
(what the product is for, domain vocabulary, rules that must not break). Goal: **couple code analysis
and a short interview** so the generated harness carries real project/business context. A second need:
users who want no linter/formatter must be handled with one choice, not concern-by-concern refusals.

## Goals / non-goals / anti-goals
- Goals: business context in the harness; one `tooling_level` choice; answers remembered (no re-asking).
- Non-goals: questions in `install.py` (machine-level, no project); a wizard UI; new profiles.
- Anti-goals: inventing answers; bloating `CLAUDE.md` past ~60 lines; asking what the code already tells.

## Approaches considered
- A. New business sections inside `CLAUDE.md`: simple, but breaks the 60-line budget.
- B. Dedicated `.claude/context/project.md` imported by `CLAUDE.md` (`@`): chosen.
- C. Separate `/claude-devkit interview` command only: risks never being run.
Chosen: B, with the interview inside the main flow and re-runnable via `/claude-devkit interview`.

## Design
**Flow** (SKILL.md): after Steps 1/1b, new Step 1d *Interview*, replacing the fast-path question's
"review one by one" detail only for context. Max 6 questions, each pre-filled from analysis
(README, manifests, audit); the user confirms, edits or skips:
1. Purpose and users (pre-filled from README). 2. Domain vocabulary (optional). 3. Rules never to break
(optional). 4. Constraints: sensitive data, external integrations, deployment (pre-filled).
5. Tooling level. 6. Extras (CI, pre-commit, editorconfig: existing Step 3c items).
The question set is **project-dependent** (approved): Claude picks and words the questions from the
analysis (a library gets no "deployment" question, a regulated domain gets a compliance question, an
existing tool skips its extras question) and `project.md` only contains sections that were answered.
Unknown and unanswered = left empty, never guessed. "Apply all recommendations" skips business
questions that have no pre-filled value (placeholder kept); it never fabricates them.

**Context JSON** gains `"business": {"purpose","users","glossary","rules","constraints"}` and
`"tooling_level": "full|light|none"`.

**Rendering**: if any `business` field is set, create `.claude/context/project.md` (create-only, never
overwritten: `.proposed` pattern like `CLAUDE.md`), and `CLAUDE.md` gets a `## Business context`
section: 2-3 line summary + `@.claude/context/project.md`. Template change => bump `VERSION`.
Local mode: same file written, excluded via `.git/info/exclude`, summary goes to `CLAUDE.local.md`.

**Persistence**: answers stored in `.claude/kit.json` (`context`, `tooling_level`). Re-running pre-fills
from them and asks only for confirmation. `sync` never touches `project.md`/`CLAUDE.md`.
`doctor` flags missing business context like other unfilled sections.

**Tooling level** (applied in `tooling.analyze_tooling`, only to concerns with no existing tool):
- `full`: today's behavior.
- `light`: formatter and linter become `skip` (no preset, hook, command, verify step). Tests, verify,
  `guard.py`, typechecker stay.
- `none`: every quality concern except package-manager becomes `skip`.
A tool the project already has still goes through the conflict flow (Step 3b), unaffected by the level.
An explicit per-concern decision beats the level. Switch later by re-running the interview.

## Edge cases
Monorepo: one business context per project, not per stack. Non-interactive/fast path: context left
empty. Secrets: the interview warns not to put any in `project.md`. `project.md` guidance: <= 40 lines.

## Left to the builder
Exact question wording, `project.md` layout, doctor message text, tests (render, tooling level,
persistence, doctor), README/SKILL updates, hook markers untouched (no hook change).
