# Baseline profile collection and device benchmarks

Use the repository's JDK 21 and Android SDK 37 build setup. Run the Gradle
commands from the checkout root.

## Collect a profile

```sh
./gradlew :app:generateBaselineProfile
```

Use a connected device or emulator supported by the baseline profile
generator. The [scheduled and manual CI job](../../.github/workflows/check.yml)
uses an emulator to run `BaselineProfileGenerator` through the critical
journey. Review the generated profile changes in `app/src/release`.

## Measure on a physical device

Connect one physical Android device (API 28 or higher) with USB debugging
authorized. Confirm it shows as `device` in `adb devices` and disconnect
other targets. Start from an unlocked device with stable power and thermal
conditions. Close unrelated apps and use the same conditions for repeat runs.

```sh
./gradlew :baselineprofile:connectedCheck
```

- **StartupBenchmark** measures 10 cold starts each with
  `CompilationMode.None()` and `CompilationMode.Partial` with
  `BaselineProfileMode.Require`. Use time to initial display to compare
  the two startup modes. Keep the committed profile packaged for the partial run.
- **NavigationBenchmark** measures 10 warm iterations each for the
  Home–Settings and Home–Design round trips. It records frame timing with
  `CompilationMode.Ignore()`, so it uses the compilation state already
  present on the device. Record the compilation setup when comparing runs.

Keep the benchmark JSON and trace files identified in the Gradle output.
Record the checkout commit, Android version or API level, compilation mode,
iteration count, and the metric names, units and summaries from the JSON.
Omit device serials and other identifying details when sharing results.
Keep emulator collection logs as profile-generation evidence.

The [archived startup measurements](../archive/performance/BASELINE_PROFILE_RESULTS_ANDROID_CORE_BASE.md)
describe an earlier checkout. Include the commit from any new run alongside
its measurements.
