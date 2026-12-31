# Code review (Test Agent, step 2)

Adapted from affaan-m/ECC (MIT): `rules/common/code-review.md`, agents `silent-failure-hunter`,
`pr-test-analyzer`, `type-design-analyzer`. Shortened and fitted to Niko's agent flow.

You **review, you don't fix**. Findings go back to the Code Agent (or to Niko in
`build + explain` / `tutor` projects). This is a quality review; the deep security review
stays with the Security Agent (per change or at feature end).

## Scope
1. Diff of the issue branch against its base: `git diff <base>...HEAD` (base from
   `gh pr view --json baseRefName` if a PR exists, else `main`). Shallow history →
   `git show --patch HEAD`.
2. Read the changed files **and** the code around them (callers, types, tests) before
   writing a finding. No finding from the diff alone.
3. Pick the stack checklist(s) for the changed files:
   - `.ts` / `.tsx` / `.js` / `.jsx` → [review-react-ts.md](review-react-ts.md)
   - `.py` → [review-python-fastapi.md](review-python-fastapi.md)
   - `.cs` → [review-csharp.md](review-csharp.md)
4. Then always the cross-stack lanes below.

## Cross-stack lanes

### Silent failures (look at every `catch` / `except` / fallback in the diff)
- Empty catch blocks, or errors turned into `null` / `[]` / `{}` without a log or reason.
- `.catch(() => [])`, `except Exception: pass`, `catch { return null; }`.
- Fallback values that hide a real failure and make a later bug hard to trace.
- Lost error context: rethrowing a generic error without the cause, lost stack trace.
- Logging without context (which user/id/input?), wrong level, log-and-forget.
  Log-only is fine only at the outermost boundary (request handler, job runner); inside,
  a `catch` must handle (deliberate, correct fallback) or re-throw with the cause.
- Retry on non-transient errors (4xx, validation, auth), retry without backoff / limit, or
  retry of a non-idempotent write without an idempotency key.
- Network / file / DB calls without timeout or error path; multi-step writes without a
  transaction or rollback.

Rules: `wiki/concepts/error-handling.md`.

### Test quality (behaviour, not coverage numbers)
- Map every changed function / endpoint / component to its test. New code path without a
  test → finding.
- Each Spec-delta scenario (WHEN → THEN) has a test or is named as "real run only".
- Edge cases and error paths are tested, not only the happy path.
- Assertions check results, not just "does not throw". No snapshot-only tests for logic.
- Tautological tests (expected value computed like the code does) and mocks that behave unlike
  the real dependency → HIGH if the changed behaviour has no other test, else MEDIUM.
- Flaky patterns: real time / dates without fixed clock or time zone, random data without
  seed, order-dependent tests, real network calls.
- Tests were not weakened to pass (deleted assertions, `.skip`, widened expectations).

### Type design (only for new or changed types)
- Can an illegal state be represented? (e.g. `status: string` instead of a union/enum,
  two booleans that can't both be true, optional fields that are really required)
- Are invariants enforced in one place (constructor, schema, factory) or by every caller?
- Escape hatches: `any`, `as`, `!`, `# type: ignore`, `dynamic`, `null!` without a reason.

### General quality
- Names say what things are; no misleading names after a refactor.
- Functions > ~50 lines or nesting > 4 levels → suggest a split / early returns.
- File > ~800 lines without a reason, magic numbers for limits / delays, abstraction
  before the second caller (interface for one implementation, config for a constant) —
  MEDIUM. Rules: `wiki/concepts/coding-rules.md`.
- Mutation of React state / props / caller-owned data (not: Phaser loop, EF entities).
- Duplicated logic that already exists in the codebase (search before flagging).
- Symptom fix: a guard added in one caller where the shared function should be fixed.
- Leftovers: `console.log`, `print`, debug flags, commented-out code, TODO without issue.
- Magic numbers / strings that belong in a constant or config.
- Layer rules from the dev profile / CONVENTIONS (e.g. Keldrith: `src/game/world/` never
  imports Phaser or React).
- Scope: changes outside the issue → note for the Planner, not a blocker.

### Obvious security (flag, don't audit)
Hardcoded secrets, SQL built from strings, unsanitized HTML, secrets in client env vars,
missing auth check on a new endpoint. Flag as CRITICAL and mention it in the Security
handoff; the full checklist stays with the Security Agent.

## Severity and gate

| Level | Meaning | Effect |
|---|---|---|
| CRITICAL | Security hole, data loss, crash in a main path | **Block:** back to Code before the PR |
| HIGH | Real bug or missing test for changed behaviour | **Block:** fix before the PR, unless Niko accepts it |
| MEDIUM | Maintainability, performance, missing edge-case test | Report; Niko decides (fix now / follow-up issue) |
| LOW | Style, naming, nit | Report briefly, never blocks |

Verdict: **approve** (no CRITICAL/HIGH) · **approve with notes** (MEDIUM/LOW only) ·
**block** (any CRITICAL/HIGH).

## Output
```
Review: <branch> vs <base> · files: N · stacks: React/TS, …
Verdict: approve | approve with notes | block

[SEVERITY] short title
File: path/to/file.tsx:42
Issue: one sentence.
Why: concrete impact / scenario.
Fix: concrete change.
```
Then **What is good** (1–3 points worth keeping) and **Not checked** (what you couldn't
verify and why). Every finding needs a file:line and a scenario; unsure → mark
`plausible, needs check`. Never invent a problem to fill the list; "no findings" is a
valid result.

In `build + explain` projects (Keldrith) add one sentence per HIGH/MEDIUM finding on the
concept behind it, so Niko learns from the review.
