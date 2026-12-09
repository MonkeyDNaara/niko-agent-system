# Issue template + creating issues

## Body
```
Part of #<epic>.

## Context
<why this exists, what it depends on, relevant facts>

## Decisions            (once planned)
- <decision> — <reason>

## Tasks
- [ ] <task>

## Spec delta
Capability: `<capability>` (new | existing: `openspec/specs/<capability>/spec.md`)

### ADDED Requirements
#### Requirement: <name>
The system SHALL <one observable behaviour>.

- Scenario: <name>
  - **WHEN** <trigger>
  - **THEN** <observable outcome>

### MODIFIED Requirements        (whole requirement block, as it should read afterwards)
### REMOVED Requirements         (name + Reason + Migration)

## Checks
- <non-behaviour checks, e.g. "npm run build green", "deploy ok", "spec:check green">

## Dependencies
- Blocked by #<n> | None
```

## Spec delta rules (living specs, Niko 2026-12-07 → [[spec-driven-development]])
- Replaces the old free-text "Acceptance criteria". Behaviour → Spec delta; everything else
  (build, lint, deploy, docs) → `## Checks`.
- Requirements use SHALL/MUST, one behaviour each; every requirement has ≥ 1 scenario with
  WHEN and THEN; cover edge cases, errors and out of scope. No file/function/library names.
- Capability: read the repo's specs first (`openspec list --specs`,
  `openspec show <cap> --type spec`); reuse an existing capability, kebab-case for new ones.
  A new capability also gets a one-line Purpose in the delta.
- MODIFIED = the complete requirement block as it reads after the change (copied from the
  main spec, then edited), never a partial one.
- In the issue, headings sit one level lower than in the spec file so the issue body stays
  readable; the Code Agent writes them with the spec file's levels (`### Requirement:`,
  `#### Scenario:`).
- Repo without `openspec/` (not rolled out yet, or a team project): same Spec delta format,
  but nothing is written into the repo; say "no living spec yet" in the delta.
- Pure refactor / tooling / docs issue: `## Spec delta` → "none (no behaviour change)".

### Example
```
## Spec delta
Capability: `note-pinning` (new) — Purpose: Lets writers keep important notes at the top.

### ADDED Requirements
#### Requirement: Pinned notes first
The notes list SHALL show all pinned notes above all unpinned notes.

- Scenario: Pinning an older note moves it to the top
  - **WHEN** the list shows A (newest), B, C (oldest) and the user pins C
  - **THEN** the list shows C, A, B
```

## Creating (after Niko's confirm only)
Default (Niko 2026-12-07): directly with the GitHub tools — `issue_write` (create/update),
`sub_issue_write` to link sub-issues to the epic, labels as in the repo. Check for
duplicates with `search_issues` first. Read the created numbers back and use them.
Titles, bodies and comments never contain AI attribution ("Generated with Claude Code",
"Co-Authored-By", 🤖 or similar).

## Fallback: gh script (tool refused or read-only)
Bash 3.2-safe (macOS default shell):
- Heredoc into a temp file, never a heredoc inside `$( )`.
- One script per change; `set -euo pipefail`; echo what was done.
- Link sub-issues to the epic:
  `SUB_ID="$(gh api repos/<owner>/<repo>/issues/<n> --jq .id)"` then
  `gh api -X POST repos/<owner>/<repo>/issues/<epic>/sub_issues -F sub_issue_id="$SUB_ID"`.

```bash
#!/usr/bin/env bash
set -euo pipefail
REPO="<owner>/<repo>"
BODY_FILE="$(mktemp)"
cat > "$BODY_FILE" <<'BODY'
…issue body…
BODY
gh issue create --repo "$REPO" --title "<title>" --label enhancement --body-file "$BODY_FILE"
rm -f "$BODY_FILE"
```
Save as `gh-<number-or-topic>-<action>.sh` in the outputs folder; Niko runs `bash <file>`.
