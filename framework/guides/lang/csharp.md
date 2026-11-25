# C# and .NET

**Do:** nullable reference types as errors; records; pattern matching; dependency injection with right lifetimes; options validated at start; `CancellationToken` all the way; `IAsyncEnumerable` for streams; minimal APIs or thin controllers with DTOs; `TimeProvider`.

**Traps**
- `.Result`, `.Wait()`, `async void`; fire-and-forget; token not passed; `ConfigureAwait` missing in libraries; `ValueTask` awaited twice; parallel use of one `DbContext`.
- Empty catch, `throw ex`, catching everything and returning null; `IDisposable` not in `using`; `HttpClient` per request (use the factory); no time-out or retry policy.
- Scoped service captured by a singleton; state in static; events not unsubscribed; lock on `this` or across await (`SemaphoreSlim`).
- EF Core: N+1, client evaluation, tracking for reads, unbounded queries, `FromSqlRaw` with interpolation, concurrency token missing, migrations applied by many instances.
- `!` to silence; `double` for money; `DateTime` kind (use `DateTimeOffset`); culture in parse and compare; LINQ run twice.
- `BinaryFormatter`, `TypeNameHandling`; path without full-path check; antiforgery off; `[AllowAnonymous]` too wide; mass assignment; secrets in appsettings; detailed errors outside development.

**Tests:** xUnit; `WebApplicationFactory`; Testcontainers; fake time; FsCheck for rules; no shared static.
**Check:** `dotnet format --verify-no-changes`, build with warnings as errors and analyzers, `dotnet test`, `dotnet list package --vulnerable`.
