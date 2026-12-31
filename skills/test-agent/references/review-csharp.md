# Review checklist: C# / ASP.NET Core (Keldrith backend)

Adapted from affaan-m/ECC (MIT): agent `csharp-reviewer`.
Use together with [code-review.md](code-review.md). Checks first: `dotnet build`,
`dotnet format --verify-no-changes`, `dotnet test`. In Keldrith the auth part belongs to
a teammate — review it only if the diff touches it, and phrase findings there as questions.
New or changed endpoint → also check the endpoint checklist in
`wiki/concepts/rest-api-design.md` (status codes, ProblemDetails, pagination,
foreign resource = 404).

## CRITICAL
- SQL built by string concatenation / interpolation → EF Core LINQ or parameters
  (`FromSqlInterpolated`, never `FromSqlRaw` with user input).
- Hardcoded secrets or connection strings → configuration / user secrets.
- Endpoint without `[Authorize]` / `RequireAuthorization()` that should have it; missing
  check that the player owns the resource (character, item, fight).
- Insecure deserialization (`BinaryFormatter`, `TypeNameHandling.All`).
- Empty `catch { }` or `catch { return null; }`.
- Blocking async: `.Result`, `.Wait()`, `.GetAwaiter().GetResult()` (deadlocks,
  thread-pool starvation).
- `IDisposable` / `IAsyncDisposable` without `using` / `await using`.

## HIGH
- `async void` outside event handlers (exceptions get lost) → return `Task`.
- Public async API without `CancellationToken`; token not passed to EF / HTTP calls.
- Nullable warnings suppressed with `!` or `#nullable disable` without a reason.
- Unsafe casts `(T)obj` → `obj is T t`; `dynamic` in application code.
- Request DTO without validation (data annotations / FluentValidation / manual checks) on
  write endpoints.
- Services created with `new` instead of constructor injection; wrong lifetime (scoped
  `DbContext` captured in a singleton).
- Static mutable state shared between requests.
- Method > ~50 lines, nesting > 4, god class / controller doing service work.
- Game rules in controllers instead of a testable service / domain class.

## MEDIUM
- N+1 with lazy loading in loops → `Include` / `ThenInclude` or projection.
- Read-only queries without `AsNoTracking`.
- `IEnumerable` enumerated twice → `.ToList()` once.
- String concatenation in loops → `StringBuilder` / `string.Join`.
- Magic strings for routes / config keys → constants, `nameof`, `IOptions<T>`.
- Value-like DTOs as `class` where a `record` fits; non-inherited classes not `sealed`.
- Middleware order (auth before endpoints, exception handler first).
- Errors not via ProblemDetails (`AddProblemDetails`, `IExceptionHandler`); list endpoints
  without paging; create without `CreatedAtAction` / `Location`.
- EF migration that drops / renames data without a plan; SQLite limitations ignored;
  rename generated as drop + add; `EnsureCreated()` mixed with migrations. Rules:
  `wiki/concepts/database-migrations.md`.
- Naming: PascalCase public members, `_camelCase` private fields.

## Tests (xUnit)
- Test names say scenario and expected result (`Attack_WhenTargetDead_ReturnsError`).
- Arrange-Act-Assert; one behaviour per test; `[Theory]` + `[InlineData]` for variants.
- Integration tests with `WebApplicationFactory` and a fresh SQLite in-memory DB per test.
- Random / time-based game logic gets an injected seed or clock so tests are deterministic.
