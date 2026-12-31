# Production audit (Test Agent, on request)

Adapted from affaan-m/ECC (MIT): skill `production-audit` (commit 4adeee6), shortened for
Niko's live projects (Render, Neon; Niko, 2026-12-09, ECC C10). No payments part.

**When:** Niko asks ("ist <Projekt> vorzeigbar?", "Production-Audit"), before a launch, or
before an interview/presentation where Niko shows the project.

## Safety
- Local evidence + Niko's own live URL only. No external scanners, no upload of repo
  content, no unpinned remote code.
- Read-only against production; logged-in checks only with a test account Niko provides.

## Evidence (cheap first)
```
git status --short --branch
git log --oneline -20
gh run list --limit 5
```
Then: package scripts, CI workflow, `render.yaml`/deploy settings, routes and auth
middleware, Alembic/EF migrations, `.env.example` vs. startup validation, health check,
logs, README "run locally", E2E/live-check coverage of the main user path.

## Lenses (only those that exist in the project)
- **Security/auth:** auth enforced server-side; user scoping; secrets not in bundle, logs
  or repo; CORS, rate limit, upload validation where needed. Details → Security Agent.
- **Data:** migrations run forward cleanly; backup/restore or rollback path (Neon branch,
  Render rollback); idempotent writes where retries happen.
- **Operations:** fresh clone starts with documented commands; required env vars fail
  fast; health check reaches the DB; cold start on the free tier known and explained.
- **UX:** main path works on desktop and 390 px; loading, empty, error and "not allowed"
  states say what happened; no console errors.
- **Showcase** (portfolio use): README with screenshot, live link, tech stack and what
  Niko built; demo account or seed data so a visitor sees content.

## Score (forces priorities, not precision)
| Band | Score | Meaning |
|---|---|---|
| Blocked | 0–49 | fix first |
| Risky | 50–69 | show only with caveats |
| OK with caveats | 70–84 | fine if Niko accepts the listed risks |
| Strong | 85–100 | no blocker found in the evidence |

Cap at **69** if: sensitive data without auth/scoping, secrets exposed, migrations not
safely runnable, no rollback path. Cap at **84** if CI is red or the main path was not
tested end to end.

## Output
Score + band, top 3–5 risks (evidence, file:line or URL, fix), what was **not** checked and
why. Each risk becomes a proposed issue for the Planner (`Test → Planner`), security items
go to the Security Agent.
