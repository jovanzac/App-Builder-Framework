# Android

Fits: native phone app.
Skeleton: Android Studio's current Compose template, Kotlin, version catalogue. Check current docs first.
Layout: `:app` wires things up; `:feature:<module>` and `:core:<name>` Gradle modules. Each feature registers its own navigation graph and strings.

Gates:
```json
{"quick": ["gradlew lintDebug testDebugUnitTest"],
 "affected": ["gradlew connectedDebugAndroidTest"],
 "full": ["gradlew lintDebug testDebugUnitTest assembleRelease", "gradlew connectedDebugAndroidTest"]}
```
(Use `./gradlew` outside Windows. `connected` gates need a device or emulator.)
Hotspots: the version catalogue is edited by one lane at a time, so list it in `touches`.
Rules to distil: state flows down, events up; no blocking on the main thread; survives rotation and process death.
