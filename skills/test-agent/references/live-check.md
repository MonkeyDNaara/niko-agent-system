# Live check after deploy (Test Agent, step 5)

Adapted from affaan-m/ECC (MIT): skills `browser-qa` and `canary-watch`. One quick pass,
no monitoring loop.

## Safety
- **Read-only on production.** No mutating journeys (create, delete, pay, send) against a
  live URL; those only on a preview / local run, or Niko does them himself.
- No real logins by the agent: authenticated pages → Niko checks them, or a test account
  on a preview / local run. Never type or print passwords or tokens.
- Redact personal data before saving or showing screenshots.

## 0. Is the new version live?
Check the deploy status with the platform tools (Render: latest deploy = merge commit,
status `live`) before testing — a fresh merge serves the old version for a few minutes.
`/health` or `RENDER_GIT_COMMIT` (portfolio-website) shows the running commit if available.

## 1. Smoke (every deploy)
Use the built-in browser (`mcp__Claude_Browser__*`), or `curl` where a browser isn't needed:
- Pages touched by the change + the start page: HTTP 200, key elements present
  (heading, nav, the new UI part).
- Console: no new errors (ignore analytics / extension noise, name what you ignored).
- Network: no 4xx/5xx on API calls or static assets (JS, CSS, fonts, images).
- API endpoints of the change: `curl -s -w "\nHTTP %{http_code} %{time_total}s\n" …` with
  expected status and shape.
- Mobile viewport (375 px) once for UI changes: no overflow, nothing cut off.

## 2. Change-specific (from the Spec delta / `## Checks`)
Each scenario that could only be checked live → one line ✅/❌ with evidence (page text,
response body excerpt, screenshot).

## 3. Optional, for UI-heavy or pre-launch changes
- Core Web Vitals rough check: LCP < 2.5 s, CLS < 0.1, INP < 200 ms (page performance
  API in the browser, or Lighthouse run by Niko).
- Accessibility: keyboard through the new part (tab order, focus visible, Enter/Escape),
  labels present. An automated axe pass covers only ~30–40 % of WCAG — never report
  "accessible" from it alone.
- Breakpoints 375 / 768 / 1440 px screenshots when layout changed.

## Thresholds
| Level | Examples | Effect |
|---|---|---|
| critical | non-200 on a main page, 5xx on an API, asset 4xx/5xx, new console errors in the changed flow | report immediately with logs (platform logs) → `Test → Code` / Planner hotfix |
| warning | LCP clearly worse than before, CLS > 0.1, new console warnings, response time ≫ before | in the report; Niko decides |
| info | small timing variance, new third-party requests | note only |

## Output
```
Live check — <url> — <date time>
Deploy: <commit> live since <time>
Smoke: pages ✅ · console ✅ (ignored: …) · network ✅ · API ✅
Scenarios: <one line each>
Optional: CWV … · a11y … · breakpoints …
Verdict: OK | OK with notes | broken (critical: …)
Not checked: <what and why, e.g. logged-in pages → Niko>
```
