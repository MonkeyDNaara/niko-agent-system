# Stack security (add-on to checklist.md)

Adapted from affaan-m/ECC (MIT): `rules/react|typescript|python|csharp/security.md`, skill
`security-review`, agent `security-reviewer`. Shortened and fitted to Niko's stacks. Use it
**after** [checklist.md](checklist.md), for the stacks the scope touches.

## Cross-stack gaps (not in checklist.md)
- **CSRF:** cookie-based auth → `SameSite=Lax/Strict` cookies, plus CSRF token or origin
  check on state-changing requests. Bearer tokens in headers are not CSRF-prone.
- **Rate limiting:** login, sign-up, password reset, expensive or AI-backed endpoints;
  per IP and per user.
- **SSRF:** server fetches a URL from user input → allowlist hosts, block private IP ranges.
- **File uploads:** size limit, type checked by content (not extension), random stored
  name, never served from an executable path.
- **Passwords:** bcrypt / argon2 / ASP.NET Identity hasher; constant-time compare; never
  plaintext or plain SHA/MD5.
- **Race conditions:** check-then-write on balances, inventory, game resources → one
  transaction with row lock (`SELECT … FOR UPDATE`) or an atomic update.
- **Logging:** no tokens, passwords, full request bodies or personal data in logs;
  security events (failed logins, permission denials) are logged.
- **Source maps** not public in production builds.

## React / Vite / Next.js
- `dangerouslySetInnerHTML`: every use is a halt. Source documented? Sanitized with
  DOMPurify **at the same call site**, allowlist config? Markdown via a sanitizing renderer.
- URLs from users in `href` / `src`: scheme allowlist (`http:`, `https:`, `mailto:`) via
  `new URL()`; React does not block `javascript:` at runtime.
- `target="_blank"` always with `rel="noopener noreferrer"`.
- Public env prefixes are public: `VITE_*`, `NEXT_PUBLIC_*`. On every PR touching env vars:
  "would this value in the public bundle be a problem?"
- Sessions in httpOnly secure cookies, never `localStorage`. UI gating (hiding a button) is
  not access control — the API must enforce it.
- Server Actions / route handlers = public endpoints: Zod-validate, authenticate and
  authorize **inside** the action (record belongs to the user), rate-limit sensitive ones.
- Untrusted JSON spread into objects (`{...state, ...body}`) → parse with a schema first
  (prototype pollution).
- CSP: no `unsafe-eval`, no `unsafe-inline` in `script-src` (nonces for Next.js inline
  scripts); `frame-ancestors 'none'`. `style-src 'unsafe-inline'` only as a documented tradeoff.
- New UI libraries: `npm audit`, check that rich-text components don't inject raw HTML.
- Tools: `npm audit --omit=dev`; `eslint-plugin-security` if present.

## Python / FastAPI (portfolio-website backend)
- Secrets via one settings object (`pydantic-settings`); missing value fails at startup.
- JWT (PyJWT): algorithm pinned (`algorithms=["HS256"]`, never `none`), `exp` checked,
  secret long and from env; refresh / logout story clear.
- Every route that needs auth has the dependency; ownership checked in the query
  (`where(Model.user_id == current_user.id)`); other users' records → 404.
- `response_model` on every route — no ORM objects with hashes or internal fields.
- CORS: explicit origins; never `["*"]` with credentials.
- Trusted proxies configured (`TRUSTED_PROXY_NETWORKS`) before trusting `X-Forwarded-For`
  for rate limits or logs.
- No `eval` / `exec` / `pickle` / `yaml.load` / `subprocess(shell=True)` on user input.
- Error handler returns generic messages; details only in server logs.
- Tools: `pip-audit` (dependencies), `bandit -r backend/` (static), `ruff` with `S` rules if
  configured. Note any tool that isn't installed instead of skipping silently.

## C# / ASP.NET Core (Keldrith backend)
- Secrets: user secrets locally, env vars / platform config in production;
  `appsettings*.json` never holds real credentials; missing config throws at startup.
- Auth: framework handlers (JWT bearer / Identity), no custom token parsing; endpoints
  `RequireAuthorization()` by default, `AllowAnonymous` explicit and justified.
- Authorization at the endpoint / handler: the player owns the character / item / fight.
  Game actions validated server-side (the client is never trusted for damage, gold, XP).
- SQL: EF Core LINQ or parameters; `FromSqlRaw` never with user input; dynamic sort fields
  from an allowlist.
- DTO validation before game logic; model state rejected early.
- Errors: `ProblemDetails` without stack traces, SQL or file paths; developer exception
  page only in Development.
- CORS policy lists the frontend origin only; HTTPS redirection + HSTS in production.
- No `BinaryFormatter`, no `TypeNameHandling.All`.
- Auth code by a teammate: findings there go to the teammate via Niko, phrased as questions.
- Tools: `dotnet list package --vulnerable --include-transitive`.

## OWASP Top 10:2025 quick map (for whole-project audits)
Source: https://top10.owasp.org/2025 (checked 2026-12-17; replaces the 2017 list). Name
each one in the report as checked / not applicable / finding.
- **A01 Broken Access Control** — user scoping, IDOR, missing server-side checks, CORS,
  SSRF (merged into A01 since 2021).
- **A02 Security Misconfiguration** — debug on, default creds, missing headers, XXE in
  XML parsers, verbose errors.
- **A03 Software Supply Chain Failures** — vulnerable/unpinned dependencies, lockfile,
  CI token scope, build pipeline, untrusted packages.
- **A04 Cryptographic Failures** — weak password hashing, plaintext secrets/data, TLS,
  weak JWT secret or algorithm.
- **A05 Injection** — SQL, command, XSS (part of injection since 2021).
- **A06 Insecure Design** — missing rate limits, business-logic flaws, race conditions.
- **A07 Authentication Failures** — session/token handling, JWT validation (`alg`,
  `exp`), brute-force protection, credential reset.
- **A08 Software or Data Integrity Failures** — insecure deserialization, unsigned
  updates, trusting client-side data.
- **A09 Security Logging and Alerting Failures** — security events logged (without
  personal data), alerts exist.
- **A10 Mishandling of Exceptional Conditions** — fail-open on errors, unhandled
  exceptions, error paths that skip checks or leak details.
Before a whole-project audit, check that this list is still the current OWASP version;
if a newer one exists, say so and propose the update.

## Common false positives (check context before flagging)
`.env.example` placeholders · clearly marked test credentials in tests · public keys meant
to be public (e.g. a publishable key) · SHA-256 / MD5 used as checksums, not for passwords.

If a real secret was ever committed: report it as CRITICAL with "rotate the secret" as the
first fix step — removing it from the code is not enough (git history).
