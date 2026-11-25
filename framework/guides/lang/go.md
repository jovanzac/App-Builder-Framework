# Go

**Do:** accept interfaces, return structs; interfaces small and where used; `context` first and honoured; errors wrapped with `%w`, checked with `errors.Is/As`; zero value useful; early return; table tests; `slog`.

**Traps**
- Ignored error, including `Close`, `Rows.Err`, `json.Encode`; returning a typed nil as an error; panic for expected failures.
- Goroutine with no end or owner; channel never closed or closed twice; send with no receiver; `WaitGroup.Add` inside the goroutine; loop variable capture in old versions; `select` without `ctx.Done`; unbounded goroutines (use `errgroup` with a limit).
- Map written concurrently; copying a mutex; lock without `defer`; check-then-act; atomic mixed with plain access.
- Slice aliasing after `append`; `nil` map write; range copy edited; string iteration by byte.
- HTTP: default client has no time-out; body not closed or drained; server without read, write, header time-outs; handler continues after writing an error; unlimited body (`MaxBytesReader`).
- SQL by `Sprintf`; transaction without rollback on error; `rows` not closed; pool limits unset; `time.Time` with a monotonic part compared by `==`.
- `exec.Command("sh","-c",…)`; path joined without a check (`filepath.IsLocal`, `os.Root`); `InsecureSkipVerify`; `math/rand` for secrets.

**Tests:** table driven with subtests, `t.Parallel`, `t.TempDir`, `httptest`, fuzz parsers, golden files with care.
**Check:** `gofmt -l`, `go vet`, `staticcheck` or `golangci-lint`, `go test -race ./...`, `govulncheck`.
