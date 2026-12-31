# Checks

Run what the dev profile lists, in this order, and report each with its result.
Prefer the repo's `npm run <script>`; a bare `npx <tool>` (also in a dev profile) is run as
`npx --no-install <tool>` so it never downloads a package that isn't installed locally
(supply-chain risk, [[agent-security]]; skill stocktake 2026-12-09). Missing tool → report it,
don't install it.

1. Typecheck (`npm run typecheck` or `npx --no-install tsc --noEmit`)
2. Lint (`npm run lint` or `npx --no-install eslint .`)
3. Format (`npm run format:check` or `npx --no-install prettier --check .`; fix with the project's format script, then re-check).
   The vault's PostToolUse hook (`.claude/hooks/format_edited_file.py`, 2026-12-09) already
   formats each edited file with the repo's local Prettier (and ruff where `pyproject.toml`
   has `[tool.ruff.format]`); team projects are excluded. This check stays as the safety net —
   and covers files the hook skipped (no `node_modules`, C# → `dotnet format` here).
4. Tests — the whole suite, in every time zone the project uses (MorgenMachIch: Berlin,
   Los Angeles, Kolkata, Auckland). Report "N tests, M files, all zones green".
5. Spec check (repo has `openspec/`): `npm run spec:check`
   (= `openspec validate --all --strict`). Report "N specs valid". A failure is usually a
   scenario with three `#`, a requirement without SHALL/MUST or without a scenario.
6. A real run for runtime behaviour: dev server + `curl` (with `-H "Host: …"` for
   host-dependent logic) or a browser check. Say clearly what could *not* be tested
   (e.g. a live database) and who checks it after deploy.

## Migrations (issue changes the database schema)
Follow `wiki/concepts/database-migrations.md`:
- Read and hand-edit the generated migration (Alembic autogenerate / `dotnet ef migrations
  add`); renames must not become drop + add.
- Schema and backfill in separate migrations; new columns on filled tables nullable or with
  a default; no drop/rename while code still uses the column (expand-contract).
- Run locally: upgrade → downgrade one step → upgrade again; report it as a check.
- Never run a migration against a production database.
  Use a Neon branch (`DATABASE_URL` of the branch) or SQLite for this.
  Applying to production happens via deploy, after Niko's OK.

Where a tool can't run on one machine (see "Environment quirks" in the profile), run it
on the other and copy only the changed files across. Say which machine ran what.
