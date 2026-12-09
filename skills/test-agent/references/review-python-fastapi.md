# Review checklist: Python + FastAPI (portfolio-website backend, Keldrith generation)

Adapted from affaan-m/ECC (MIT): agents `fastapi-reviewer` and `python-reviewer`.
Use together with [code-review.md](code-review.md). Run the project's checks first
(`ruff check .`, `pytest`); with portfolio-website set `DATABASE_URL` explicitly so the
tests never hit the Neon production DB.

## CRITICAL
- Hardcoded secrets, tokens, connection strings.
- SQL built with f-strings / `%` / `+` → SQLAlchemy expressions or bound parameters.
- Response model exposes password hashes, token hashes or internal auth fields
  (always set `response_model`; never return ORM objects raw).
- Auth dependency that can be bypassed or doesn't check JWT signature / expiry / audience.
- Endpoint that reads or changes another user's data without an ownership check.
- `eval`, `exec`, `pickle.loads` / `yaml.load` on untrusted input, `subprocess` with
  `shell=True` and user input.

## HIGH
- Blocking calls (sync DB driver, `requests`, `time.sleep`) inside `async def` routes →
  use a sync `def` route or an async client.
- DB session created inline in a handler instead of a dependency; session not closed /
  transaction not rolled back on error.
- Write endpoint without a Pydantic request model (validation, length limits, enums).
- `allow_origins=["*"]` together with `allow_credentials=True`.
- `except Exception:` that swallows or returns a default (see silent failures).
- Test dependency override targeting the wrong dependency (test passes, prod differs).
- Alembic migration that isn't reversible or drops / renames a column in one step
  (use expand → migrate → contract).
- Mutable default arguments (`def f(x=[])`).

## MEDIUM
- List endpoint without pagination / limit.
- Missing response models or error responses in OpenAPI.
- Route logic duplicated instead of moved into a service or dependency.
- External HTTP client without timeout.
- N+1 queries (lazy loading in a loop) → `selectinload` / `joinedload`.
- Missing type hints on public functions; `# type: ignore` without a reason.
- Settings read from `os.environ` in many places instead of one settings object.
- Bare `print` instead of logging; broad `except` where a specific exception is known.

## Tests (pytest)
- Fixtures for app, client and DB; DB reset per test (transaction rollback or fresh SQLite).
- `app.dependency_overrides` cleaned up after each test.
- Each new endpoint: happy path, validation error (422), auth missing (401), wrong user
  (403/404), not found.
- `@pytest.mark.parametrize` for input variants instead of copy-paste tests.
- No real network calls; time frozen where dates matter.

## Output additions
End with `Tests checked:` (commands run or why skipped) and `Residual risk:` (what could not
be verified, e.g. behaviour against the real Neon DB).
