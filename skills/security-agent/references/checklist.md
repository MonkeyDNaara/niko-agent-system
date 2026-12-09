# Security checklist (web apps: Next.js / Node / Postgres)

**Secrets & config**
- No secrets in code, logs, error bodies, client bundles (`NEXT_PUBLIC_*` only for public values).
- Env validated at startup/first use; errors name the variable, never the value.
- `.env*` ignored by git; secrets only in the platform dashboard.

**Auth & user scope**
- Every protected route checks the session/API key server-side.
- Every query filters by the authenticated user; ids from the request are checked to
  belong to that user; another user's record looks like "not found".
- `userId`, roles, `source` never taken from the request body.
- API keys hashed, scoped, revocable; rate limits on sign-up/login.

**Input & injection**
- All input parsed with schemas (Zod) at the boundary; unknown fields dropped.
- SQL only through the ORM / parameterized queries; no string-built SQL.
- No `dangerouslySetInnerHTML` with user content; Markdown rendered safely.
- Redirect targets validated (no open redirects); file uploads checked.

**HTTP**
- Correct status codes; error bodies without stack traces or driver messages.
- `Cache-Control: no-store` for personal data; CORS only where needed.
- Security headers (CSP, frame-ancestors, referrer policy) considered.
- Health/monitoring endpoints expose no internals.

**Data & privacy (GDPR)**
- Data region (EU), deletion cascades, export available, logs minimal.
- Soft-deleted data eventually purged; backups don't leak across users.

**Dependencies & supply chain**
- `npm audit` results triaged; exact pins; no unused packages; lockfile committed.
- CI uses least-privilege tokens (`contents: read`).
