# Flutter, Dart, React Native

**Dart/Flutter do:** sound null safety; immutable models and state; sealed classes with exhaustive switch; one state approach for the app; logic out of widgets; small `const` widgets; repositories behind interfaces.

**Traps**
- `BuildContext` after `await` without `mounted`; controllers, streams, timers, focus nodes not disposed; `setState` after dispose; future created in `build`; `FutureBuilder` re-running.
- Work in `build`; rebuilding the whole tree for one value; list without builder; missing keys on moving items; `shrinkWrap` in long lists; images decoded at full size; heavy work on the UI isolate.
- Missing `const`; `dynamic`; `!` by habit; `late` never set; catching `Error`; unawaited futures; mutation inside state objects.
- Hard-coded strings, sizes, colours; text scale, screen reader semantics, right-to-left, safe area ignored; tiny targets.
- Secrets in the app; tokens in plain storage; cleartext; unvalidated deep links; logs with personal data; exported components.
**React Native:** lists by FlashList or FlatList with stable keys; animations on the UI thread; no inline objects in hot lists; secure storage; offline and permissions denied handled; version of the app older than the API; test on real low-end devices.

**Tests:** unit, widget (pump, find by semantics), golden for key screens, integration for journeys; fake clocks.
**Check:** `dart format --set-exit-if-changed`, `flutter analyze`, `flutter test`.
