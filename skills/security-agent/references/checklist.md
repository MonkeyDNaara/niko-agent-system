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
- **New table with user data** (2026-12-28, MorgenMachIch #576): "delete all data", account deletion and export cover it,
  or the UI and privacy page say clearly that they don't. Fixed table lists miss it silently.
- Soft-deleted data eventually purged; backups don't leak across users.
- **Leak paths for personal data** (2026-12-09, adapted from affaan-m/ECC (MIT)
  `healthcare-phi-compliance`): no personal data in error responses (generic message to
  the client, details server-side), in `console.log` of whole objects, in URLs/query
  strings, in `localStorage`/`sessionStorage`, in stack traces sent to monitoring; logs use
  opaque IDs (UUIDs), never names or e-mails; no service-role / admin key in client code.
- Special categories (GDPR Art. 9: health, also finance as high-risk) get the strictest
  handling: minimal fields, access only by the owner, audit trail for changes where
  feasible (insert-only table).

**Dependencies & supply chain**
- `npm audit` results triaged; exact pins; no unused packages; lockfile committed.
- CI uses least-privilege tokens (`contents: read`).
