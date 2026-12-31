# Testing (Code Agent, step 2 "Build")

Adapted from affaan-m/ECC (MIT): skills `tdd-workflow`, `react-testing`, `python-testing`,
`csharp-testing`. Shortened and fitted to Niko's stacks. The Test Agent reviews the tests
against the same rules ([code-review.md](../../test-agent/references/code-review.md) → "Test quality").

## Test-first where the behaviour is clear (default since 2026-12-09)
For pure logic, services and endpoints:
1. **Red:** turn each Spec-delta scenario (WHEN → THEN) / acceptance criterion into a test;
   run it and see it fail for the right reason.
2. **Green:** the smallest change that makes it pass.
3. **Refactor:** clean up with the tests green.
UI glue, Phaser rendering and config may be tested after the code. In `build + explain`
mode (Keldrith) show the red test first and explain what it proves before writing the code.
In `tutor` mode describe which test to write, don't write it.

**Evidence for the report:** a table `scenario → test (file:name) → red seen? → green`.
Scenarios that can only be checked in a real run are named as such.

## Rules for every stack
- Test behaviour and visible results, not internals (no private state, no call counts of
  internal functions, no render counts).
- One behaviour per test; the name says scenario and expected result.
- Happy path **and** error / edge cases (empty, invalid, not found, not allowed, boundary).
- Deterministic: fixed clock and time zone, seeded randomness, no real network, no order
  dependence, no shared mutable state.
- Mock at the boundary (HTTP, DB, external API), never the code under test or the framework.
- Never weaken or skip a test to get green; a test that still passes with the code removed
  proves nothing.
- The expected value comes from an independent source (spec, worked example, known literal),
  never computed the way the code computes it — such a test can't disagree with the code
  (2026-12-27, adapted from mattpocock/skills `tdd`, MIT).
- A mock only returns, throws or accepts what the real dependency does: take it from a recorded
  response, the docs or the types (2026-12-27, same source).
- Snapshots only for stable serialized data, never for component markup.

## React + TS (Vitest + React Testing Library)
- Render with the same providers as in production (router, query client, context) via a
  small `renderWithProviders` helper.
- Queries in this order: `getByRole` (with `name`) → `getByLabelText` → `getByText` →
  `getByTestId` only as a last resort. `queryBy*` to assert absence, `findBy*` for async.
- `userEvent` (`const user = userEvent.setup()`) over `fireEvent`; `await` every interaction.
- Async UI: `findBy…` / `waitFor`, never fixed timeouts. Don't ignore `act()` warnings —
  they point to real bugs (update after unmount).
- Network: MSW handlers (or a mocked `fetch` at the API module), per-test overrides for
  error cases. Never mock React or child components by default.
- Custom hooks: `renderHook` + `act`; create a `QueryClient` once per test, `retry: false`.
- Accessibility: role / label queries already fail when a control has no role or label —
  don't fall back to `getByTestId` to "fix" such a test, fix the markup. `vitest-axe` on
  interactive components if the project has it. Rules: `wiki/concepts/web-accessibility.md`.
- Forms: test that an invalid submit shows the error and the field is `aria-invalid`
  (`toHaveAccessibleDescription` / `toBeInvalid` from jest-dom).
- Pure logic (e.g. Keldrith `src/game/world/`, `game/fight/`) as plain functions without
  React or Phaser — the fastest and most valuable tests.
- JSDOM can't do layout, real canvas / WebGL, drag-and-drop or scrolling → that part is a
  real-run check (browser) for the Test Agent.

## Python + FastAPI (pytest)
- Fixtures in `conftest.py`: app, client, DB session; DB isolated per test (SQLite or a
  transaction rolled back). Never the Neon production DB — set `DATABASE_URL` explicitly.
- `app.dependency_overrides` for auth / DB, cleared after each test.
- Async app with lifespan: `httpx.AsyncClient(transport=ASGITransport(app=…))` inside
  `asgi_lifespan.LifespanManager`; plain sync routes → `TestClient`.
- `@pytest.mark.parametrize` (with `ids=`) for input variants; `pytest.raises(…, match=…)`
  for exceptions; `tmp_path` for files.
- `unittest.mock.patch(…, autospec=True)` so mocks keep the real signature; `AsyncMock` for
  async functions.
- Per endpoint at least: success, 422 validation, 401 without auth, 403/404 for another
  user's record, 404 not found.

## C# / ASP.NET Core (xUnit)
- Arrange-Act-Assert; names `Method_ExpectedResult_WhenCondition`.
- `[Theory]` + `[InlineData]` / `[MemberData]` for variants.
- Integration tests with `WebApplicationFactory<Program>`; replace the DB with **SQLite
  in-memory** (keeps relational constraints, unlike the EF in-memory provider) and a
  fresh DB per test class.
- Game logic (damage, loot, XP) in plain classes with injected `Random`/seed and clock
  (`TimeProvider`) so tests are deterministic.
- Mocks (NSubstitute / Moq) only if the project already uses one — propose a new package
  with exact version, Niko installs it (L0).
- No `Thread.Sleep`; pass `CancellationToken`s; assert typed properties, not `ToString()`.

## Coverage
Use coverage to find untested paths, not as a goal. Rough targets: pure logic ≥ 90 %,
hooks / services ≥ 85 %, components ≥ 80 % (behaviour), pages via real run / E2E. Report the
number only if the project has a coverage script.
