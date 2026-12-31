---
type: concept
tags: [ai, agents, project, workflow]
sources: ["[[source-morgenmachich-claude-handoff]]", "[[portfolio-website]]", "[[source-morgenmachich-claude-project]]", "[[source-portfolio-claude-project]]", "[[source-byteme-claude-project]]", "[[source-planb-claude-project]]", "[[source-ecc-shortform-guide]]", "[[source-ecc-longform-guide]]"]
created: 2026-10-18
updated: 2026-12-25
---
# AI-assisted development workflow (playbook)

**TL;DR:** The way Niko and Claude built [[morgenmachich]] (≈420 issues/PRs by
2026-10-18): Niko decides, Claude plans and builds as senior developer, every step is a
GitHub issue with its own branch and PR, nothing is committed without Niko's "commit".
This playbook is what the [[dev-agents]] automate; project specifics live in a dev
profile such as [[morgenmachich-dev-profile]].

## Roles
- **Niko:** product owner, developer and learner. Makes every decision, runs
  `npm install`, gh scripts and push/PR/merge commands, confirms "done".
- **Claude:** consultant + senior developer. Researches, proposes options, builds,
  verifies, documents. Explains the *why* so Niko learns, and always mentions
  structural improvements.

## The loop (one issue)
1. **Orient:** read the handoff, PLANNING and design rules; check repo state (issue/PR
   status, branch, uncommitted changes) with real tools, never from memory.
2. **Plan with Niko:** numbered decisions, recommended option first ("A (recommended)"),
   each with the reason and the trade-off, **in rounds until nothing is open**; then the
   plan is presented in the chat and Niko confirms it (flow since 2026-12-07). UI
   decisions get a live HTML mockup. Short question → short answer.
3. **Issue (after the confirm):** created directly with the gh CLI (since
   2026-12-09, `github-cli` skill; 2026-12-07 GitHub MCP tools; before: `gh` script Niko ran, still the fallback) with `Part of #epic.` +
   Context / Tasks / **Spec delta** (SHALL + WHEN/THEN scenarios) / Checks / Dependencies; the number is read back, never
   assumed. The plan goes to a plan page in the Second Brain
   (`wiki/projects/portfolio/<project>-plans/`), not into the repo.
4. **Branch** `<number>-<slug>` from an up-to-date `main`.
5. **Build:** read the framework's bundled docs first; follow CONVENTIONS (layers,
   naming, no barrel files); pure, unit-tested helpers for logic; thin framework glue.
6. **Checks + review:** the Test Agent reviews the diff with stack checklists first
   (blocks on CRITICAL/HIGH, adapted from [[ecc]] 2026-12-09); typecheck, lint, format; full test suite (MorgenMachIch: 4 time zones);
   `spec:check` where the repo has living specs (the Spec delta is merged into
   `openspec/specs/` in the same PR); a real run (HTTP/browser) of every scenario.
7. **Report:** what changed, check results, "differences from the plan", proposed
   commits (conventional commits, explicit paths, last one `Closes #N`).
8. **Commit only after Niko says "commit".** No AI attribution lines.
9. **Ship:** copy-paste blocks for push / PR (body ends with `Closes #N`) / squash merge
   + pull. Then verify live (`curl`, deploy status, logs) — Niko runs what Claude can't reach.
10. **Docs sync** every few issues: PLANNING decisions, README, landing-page numbers,
    living specs vs. code (drift), handoff + project mirror.

## Hard rules
- Never commit before "commit"; never push, merge or send anything for Niko.
- No `Co-Authored-By`/`Claude-Session`/🤖 lines in commits or PRs.
- Never stage private folders (`documents/`); never print secrets (env names only).
- Dependencies: exact pins; Niko installs (a Linux install breaks his macOS `node_modules`).
- Facts from tools, not memory: check issues, PRs, deploys and logs before claiming state.

## Lessons learned (incidents → rule)
| Incident | Rule |
|---|---|
| Live site returned a 404 page right after merge | A deploy takes ~2 min (two with a Blueprint sync) — check the deploy before debugging |
| Old service didn't redirect | `sync: false` Blueprint vars exist only on services the Blueprint created; set them by hand elsewhere |
| Renaming a service in `render.yaml` | An existing Blueprint would act on it → disconnect the old Blueprint first |
| Old PWA kept showing cached pages | A service worker answers before the server; unregister/reinstall when moving origins |
| Next 16 API differences | Read `node_modules/next/dist/docs/` before writing code (middleware → `proxy.ts`) |
| Deep health check would wake the DB constantly | Liveness for the platform, deep check (`?db=1`) for humans/monitoring |
| Typo in an env var could cause a permanent redirect | Validate config strictly and fail *safe* (no redirect) |
| Portfolio: pasted commands with `# comments` all failed, zsh showed `dquote>` | macOS zsh ignores `#` comments only with `setopt interactive_comments` (now in `~/.zshrc`); give comment lines *above* commands, never inline with quotes or `!` |
| Portfolio: `ssh -T git@github.com` in a pasted block swallowed the following lines | Commands that read stdin (`ssh`, `cat`, prompts) go last or in their own block |
| Portfolio: `npm run build` failed in Claude's Linux VM on the Mac | The Mac's `node_modules` are macOS binaries → build/test in the cloud container, edit on the Mac |
| Portfolio: Claude's session can't push (no repo write access) | Claude commits, hands over a git bundle (`git fetch <bundle> branch:branch`), Niko pushes; PR bodies via `--body-file` |
| Portfolio: issue numbers unknown while building | Commit with placeholders (`Refs E9:api`), rewrite them with `git filter-branch --msg-filter` once the gh script ran |
| Portfolio: a gh script ran twice → duplicate E8 issues | Scripts write their result to a file and refuse to run a second time |
| Portfolio: Render MCP can create services and env vars but not workspaces or rewrite rules | Niko creates the workspace + rewrite rule + secrets in the dashboard, Claude does the rest and checks deploys/logs |
| Portfolio: reload on the live site showed the 404 page at `/index.html` | SPA rule on Render must be **Rewrite**, not Redirect; add a `/index.html` → `/` fallback route anyway |
| Portfolio: Lighthouse SEO 92 "robots.txt invalid" | With a catch-all rewrite, ship a real `public/robots.txt` (+ sitemap) |
| Portfolio: Docker can't pull images in Claude's cloud container (Docker Hub blocked) | Docker smoke tests run on Niko's Mac (Docker Desktop); new Terminal window after install |
| Portfolio: login failed with an empty `users` table | The API logs a warning at startup; set `ADMIN_PASSWORD` on the server (creates the owner) or run `create_admin` |
| Portfolio: modal and detail page would show the same project twice | Tie the modal to the URL (React Router "background location"): one route, modal from a card, page from a direct link |
| Portfolio: a whole-card link would nest the Code/Live links (invalid HTML) | "Stretched link": the title link's `::after` covers the card, other links sit above it with `z-index` |
| Portfolio: toast hidden behind an open `<dialog>` | Show it as a `popover="manual"` element, which also goes into the top layer |
| Portfolio: all tests failed locally on Node 25 (`localStorage` undefined) | Node 25 has its own experimental `localStorage` that hides jsdom's; the test setup falls back to an in-memory one. Publish scripts now run the tests first and stop on red |
| Portfolio: new tag names ("Tailwind CSS") got the default badge color | Don't store derived data once; look the color up when the API returns a tech, the stored value is only a fallback |
| Portfolio: client IP behind Render for the login rate limit | Render appends the real IP to `X-Forwarded-For` but keeps what the client sent; count from the right (trusted proxy hops), never take the leftmost entry. Render actually has THREE (Cloudflare → Render edge → internal 10.x LB); hop counting was wrong twice. Better: skip trusted networks (private + Cloudflare ranges) from the right. Found only via the "Failed login from" log line after deploy, so always verify IP handling on the real host. `Retry-After` needs `expose_headers` in CORS |
| Import safety backup skipped on stale cached counts (MorgenMachIch #553, dual review) | Destructive steps (import, delete, overwrite) decide on freshly loaded server data, never on the query cache |
| MorgenMachIch #572: a training was missing after the data migration (only drafts were converted), and `least(NULL, 500)` would have set 500 rounds | Before every data migration, count on the real data which rows the rule covers and which it leaves out; one test case with NULL per nullable column ([[database-migrations]]) |
| MorgenMachIch: the PLANNING mirror in the Claude Project drifted (still at PR #454) | One source only: decisions in the repo's `docs/PLANNING.md`, state in the vault handoff; no hand-kept mirrors |
| MorgenMachIch: the handoff mixed up #311 (OpenAPI) and #314 (client migration); landing numbers were wrong (270+ issues) | Verify issue numbers and counts against GitHub before writing them into docs or the landing page |
| MorgenMachIch: Learn Zod schema was too loose — new fields would have been stripped silently | Contracts list every required field; unexpected answers fail to an explicit offline state |
| MorgenMachIch: series end date stored as UTC midnight broke west of UTC (#279) | Dates without time are local midnight; run tests in several time zones (`npm run test:tz`) |
| byteMe: production 502s on Render's free tier | Server-side image optimization needs more than 512 MB RAM → turn it off (`images.unoptimized`) on small instances |
| byteMe: `/recipe/random` was caught by the intercepting modal route | Check new paths against intercepting / dynamic routes; move them out of the pattern (`/random`) |
| byteMe: favorites and shopping list showed the old user after sign-in/out | Client caches must reset on session change (session context) |
| PlanB: wrong merge (#99), conflicts, `.DS_Store` committed, branches never cleaned up | Pull `main` before branching, `.gitignore` from day 1, delete branches after merge |
| All Claude Projects: instructions fields stayed outdated after the mode changed (tutor → build) | Keep working rules in one maintained place (dev profile in this vault) — reason for "Claude Code only" (2026-11-23) |
| MorgenMachIch #551: all unit tests green, yet every app page answered 500 (a component on a Query hook rendered outside `QueryProvider`) | A component newly on a context hook needs a real run, and the review checks the provider order in the layout — test wrappers bring their own provider ([[testing]]) |
| MorgenMachIch #554 and #563 (same day): landing and privacy notice claimed an "invite code" — the code is the e-mail confirmation; the Planner had copied "sign-up code" from a handoff into the issue facts | Product copy and issue facts (landing, privacy notice, issue "facts" lists) are checked in the code before writing; a term from a handoff is not proof ([[privacy-notice]], instinct `verify-product-copy-against-code`) |

## Living specs (2026-12-07)
Behaviour is written as a Spec delta in the issue and kept as living specs in the repo
(OpenSpec format, validated by the CLI) — hybrid instead of the full OpenSpec cycle, see
[[spec-driven-development]]. Learned in the course demo [[ai-notes-openspec]].

## Harness hygiene (2026-12-09)
From [[source-ecc-shortform-guide]], see [[claude-code]]:
- Context is the scarce resource: few active MCPs / plugins (rule of thumb < 10 MCPs,
  < 80 tools). **Open:** a per-agent list of the connectors a code session really needs.
- Logic lives in skills; external collections like [[ecc]] are cherry-picked into
  `references/`, never installed whole.
- Parallel work: `/fork` for separate tasks, git worktrees when files overlap.
- **Open (step C):** PostToolUse hook for Prettier / typecheck after edits.
- From [[source-ecc-longform-guide]] ([[context-engineering]]): handoff pages also keep
  "tried, didn't work" with the reason; model per issue = cheapest sufficient, stronger on
  failure / many files / architecture / security; sub-agents get the objective, not only
  the query, and their result is checked with follow-ups (≤ 3 rounds); clear the context
  after planning instead of carrying exploration into the build.

## Why it works (for interviews)
Planning in issues makes the work traceable for employers; small PRs keep reviews easy;
tests in several time zones caught real date bugs; the human-in-the-loop rules keep Niko
in control and learning instead of rubber-stamping AI output.

## Related
- [[context-engineering]] · [[agent-handoff-protocol]] · [[spec-driven-development]] · [[dev-agents]] · [[morgenmachich-dev-profile]] ·
  [[niko-agent]] · [[prompt-engineering]] · [[source-morgenmachich-claude-handoff]]
