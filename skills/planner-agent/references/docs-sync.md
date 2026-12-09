# Docs sync (no issue of its own, branch `docs-sync-<date>`)

1. PLANNING.md: one decision entry per finished issue/epic (context, decision, reason,
   files); update the backlog section (done / open with issue + PR numbers).
2. README: status list, tech stack, new sections (e.g. health check).
3. Landing-page numbers (MorgenMachIch: `features/site/lib/stats.ts`), rounded down with "+".
4. CONVENTIONS: new rules that came up.
4a. Living specs (repo has `openspec/`): run `npm run spec:check`; for each issue merged
    since the last sync, check that its Spec delta is in `openspec/specs/` and still matches
    the code (spot-check scenarios). Drift → fix the spec (behaviour is right) or open an
    issue (code is wrong). Replace any `TBD` Purpose.
5. After merge: update the handoff page in the Second Brain
   (`wiki/projects/agents/<project>-handoff.md`: state, next steps, environment notes).
   No more mirrors into Claude Project docs (Claude Code only since 2026-11-23).
6. Second Brain: tell the Improvement Agent, so the project page and playbook stay current.
