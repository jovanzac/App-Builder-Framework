# Kotlin and Android

**Do:** null safety without `!!`; data and sealed classes, exhaustive `when`; `val`; scope functions sparingly; structured concurrency; unidirectional state (one immutable UI state, events up); domain module free of Android; repository maps DTO and entity to domain.

**Traps**
- `GlobalScope`, unowned `launch`; catching `CancellationException` (or `runCatching` around suspend); blocking on Main; hard-coded dispatchers; `runBlocking` in production; `async` whose failure is lost.
- Flow: collecting without lifecycle (`repeatOnLifecycle`, `collectAsStateWithLifecycle`); `stateIn` eagerly without need; mutable collection inside `StateFlow`; events as state replayed on rotation; `shareIn` without a policy.
- Compose: side effects in composition (use `LaunchedEffect`, `DisposableEffect`) with right keys; unstable parameters recomposing; state read too high; no `key` in lazy lists; `remember` without keys; business logic in composables; hoisting missed.
- Android: Activity or Context leak; work that must survive in a view model (use WorkManager); process death (saved state); permissions asked early; exported components, deep links, WebView JavaScript, cleartext; secrets in code; sensitive data in plain preferences; main-thread database.
- `lateinit` races; platform types from Java; `==` on floats; default `equals` on arrays.
- Ktor server: authenticate blocks on every route, content limits, status pages.

**Tests:** `runTest` with injected dispatchers, Turbine for flows, fakes over mocks, Compose semantics tests, screenshot tests, instrumented for storage.
**Check:** `ktlint`/`spotless`, `detekt`, `lintDebug`, `testDebugUnitTest`.
