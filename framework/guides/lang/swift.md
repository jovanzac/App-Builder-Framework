# Swift and SwiftUI

**Do:** value types; protocols at seams, passed in; `throws` with typed, meaningful errors; `async`/`await` with structured tasks; actors for shared state; `@MainActor` for UI; `@Observable` models; small views; Keychain for secrets.

**Traps**
- `!`, `try!`, `as!` on anything from outside; `try?` hiding an error; `fatalError` for expected cases; `assert` for needed checks.
- Strong `self` in escaping closures and long-lived tasks; strong delegates; timers and observers not ended; `Task {}` without cancellation; ignoring `Task.isCancelled`.
- Actor reentrancy: state changed across `await`; non-`Sendable` crossing; blocking the main actor; `DispatchQueue.main.sync`; mixing locks with async.
- SwiftUI: `@State` for data owned elsewhere; object created in `body`; `id` by index; heavy work in `body`; `onAppear` firing again; missing `task(id:)`; navigation state not restorable; ignoring Dynamic Type, VoiceOver labels, dark mode, safe areas.
- UserDefaults for secrets or large data; ATS exceptions; unvalidated URLs and universal links; date formatters without locale; money as Double; decoding that trusts the server.

**Tests:** Swift Testing or XCTest; protocols with fakes; clock injected; UI tests by accessibility id; snapshot with care.
**Check:** `swift build` with strict concurrency, `swiftlint`, `swift test`.
