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

## API contract          (only if the issue adds or changes endpoints)
| Method + route | Request | Success | Errors | Auth | Paging |
|---|---|---|---|---|---|
| `POST /api/v1/<resources>` | <model, limits> | 201 + Location | 422, 409 | user | — |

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
- **Business rules never come from the code** (2026-12-09, from ECC `intent-driven-development`):
  limits, prices, retention, who may do what — the repo shows today's behaviour, not what
  Niko wants. Not stated by Niko → mark as `Assumption (ask Niko)` in the issue, never as a fact.
- **Edge-case check** — add scenarios only for the rows that apply: validation (bad or
  boundary input, nothing saved) · authorization (other user's data denied) · persistence /
  migration (old data still readable) · failure (network/API error, no half-saved state) ·
  repeat / concurrency (double click, two tabs) · UX / a11y (keyboard, feedback, error text).
  No vague THEN ("correctly", "fast", "intuitive") without an observable outcome.
- Repo without `openspec/` (not rolled out yet, or a team project): same Spec delta format,
  but nothing is written into the repo; say "no living spec yet" in the delta.
- Pure refactor / tooling / docs issue: `## Spec delta` → "none (no behaviour change)".

## API contract rules (Niko 2026-12-09 → [[rest-api-design]])
- Only for issues that add or change HTTP endpoints; otherwise leave the section out.
- Follows the endpoint checklist in `wiki/concepts/rest-api-design.md`: plural kebab-case
  nouns, status codes from the table, errors as ProblemDetails, foreign resources → 404,
  list endpoints paginated, auth stated per row.
- A breaking change (field removed/renamed, type changed) is named as such in `## Decisions`
  together with the versioning plan.
- Team projects: the contract is a proposal to discuss, not a decision.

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
Default (Niko 2026-12-09, ECC C1): directly with the gh CLI — commands, Bash 3.2 rules,
sub-issue linking, write gates and the script fallback are in
`.claude/skills/github-cli/SKILL.md` (sections 3, 5, 7). Check for duplicates first
(`gh issue list --search`), labels as in the repo, read the created numbers back and use
them. Titles, bodies and comments never contain AI attribution ("Generated with Claude
Code", "Co-Authored-By", 🤖 or similar).

## Fallback: gh script (gh denied, e.g. in the Telegram wrapper)
Moved to `.claude/skills/github-cli/SKILL.md` section 7 (script template in section 3):
save as `gh-<number-or-topic>-<action>.sh` in the outputs folder; Niko runs `bash <file>`.
