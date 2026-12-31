# Search first (Planner preflight)

Adapted from affaan-m/ECC (MIT): skill `search-first` (commit 4adeee6), shortened and
rewritten for Niko's stack (Niko, 2026-12-09, ECC C7). Default rule in [[coding-rules]]
"Before writing new code".

## When
Every sub-issue that needs a **new helper, feature, integration or dependency**.
Not for pure UI, text or docs issues.

## Search order (stop when something fits)
1. **Repo:** `rg -n "<term>" src app tests` — an existing helper, hook, service or pattern?
2. **Framework / standard library** of the installed version: bundled docs
   (`node_modules/<pkg>/dist/docs/`, `README`), Python stdlib, .NET BCL.
3. **Existing dependencies:** `npm ls --depth=0` · `pip list` (in the venv) ·
   `dotnet list package` — can one of them do it already?
4. **Registry:** npm / PyPI / NuGet, evaluated without installing
   (`npm view <pkg> time.modified license dependencies version`).
5. **GitHub / web:** maintained reference implementations, official examples.

**Name every channel you could not use** ("PyPI not checked: no network") — never report
"nothing found" for a search you didn't run.

Researcher subagent (general-purpose) only for a **new integration or library category**
(first PDF, auth, queue, payments … package): announce it in one line first; inline search
otherwise.

## Decide
| Signal | Verdict |
|---|---|
| exact match, maintained, MIT/Apache/BSD | **Adopt** |
| partial match, good base | **Extend** (thin wrapper) |
| several weak matches | **Compose** (2–3 small packages) |
| nothing suitable, or the need is ~30 lines | **Build** (informed by what you found) |

Write one line per sub-issue into the plan: `Reuse: Adopt <x> | Extend <x> | Compose <x+y> |
Build (searched: repo, docs, deps, npm)`.

## New dependency = decision for Niko
Every new package becomes a numbered decision ([decision-format.md](decision-format.md))
with this table; it goes into the issue's `## Decisions` only after Niko's OK:

| Package | Purpose | Last release | Downloads / stars | License | Size + own deps | Advisories | Alternative |
|---|---|---|---|---|---|---|---|
| `<pkg>@<exact version>` | … | date | … | MIT | … | `npm audit` / `pip-audit` / osv.dev: none | own code ~N lines / existing dep |

Red flags (say them): last release > 12 months, a single maintainer on a security-relevant
package, copyleft license in a closed project, name one typo away from a popular package
(typosquatting), huge package for one small feature, a wrapper so heavy it hides the library.

## Code Agent during the build
Needs a package that is not in the plan, or a helper > ~30 lines for a common problem →
run steps 1–4 briefly. A new package is reported as a **difference from the plan** with the
table above — never installed without Niko (L0: Niko runs `npm install`).
