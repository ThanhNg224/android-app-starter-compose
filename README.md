# Android App Starter (Compose)

[![Upstream CI](https://github.com/ThanhNg224/android-app-starter-compose/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/ThanhNg224/android-app-starter-compose/actions/workflows/check.yml) [MIT License](LICENSE)

**Start with a working Android app, not an empty activity.** Navigation 3, Hilt, offline data, reusable Material 3 components and tested build conventions are ready to explore. Keep the sample features to learn from them or initialize a clean project with your own package and app name.

[Quick Start](#quick-start) · [Architecture](docs/ARCHITECTURE.md) · [WorkManager recipe](docs/WORK_MANAGER.md) · [Contribute](CONTRIBUTING.md) · [Upstream issues](https://github.com/ThanhNg224/android-app-starter-compose/issues)

<p align="center">
  <img src="docs/media/ui-kit-light.png" alt="Light UI Kit with Material 3 color roles, buttons and selection rows" width="220">
  <img src="docs/media/ui-kit-dark.png" alt="Dark UI Kit with the same controls and selected design tab" width="220">
  <img src="docs/media/navigation-rail-simulated.png" alt="Home screen with a vertical navigation rail in a simulated expanded window" width="220">
</p>

Captured from the Android 14 emulator using existing debug UI fixtures. The rail screenshot uses a simulated expanded window; it is not a physical tablet capture. [18-second visual tour (still-image GIF)](docs/media/ui-tour.gif) · [Capture details](docs/media/README.md)

## What's included

- Feature-oriented architecture with Navigation 3, Hilt, coroutine/Flow-based screen state and feature-owned data contracts.
- App onboarding, settings, persistent theme and English/Vietnamese language selection; adaptive navigation and reusable loading, empty and error states.
- Room-backed weather caching, a DataStore-backed persistent counter, Retrofit/OkHttp networking and Android Keystore-backed storage.
- Reusable, DI-agnostic `:core` and `:core:ui` libraries; public API snapshots and isolated consumer verification.
- A project initializer that can rename the app and libraries and remove sample features; unit tests, Android UI instrumentation and Baseline Profile collection.

This is source-first. The current source version is `0.1.0`; it is not a published release or artifact. See the [changelog](CHANGELOG.md).

If this starter saves you time, consider giving it a star to help others discover it.

## Prerequisites

- Android Studio and JDK 21
- Android SDK Platform 37; minimum SDK is 24
- Python 3.12+ for initialization and tooling checks

Use the checked-in Gradle wrapper; it owns the Gradle version. The Android configuration is defined in [build-logic](build-logic/) (`AndroidConfig.kt`).

## Quick Start

Try the upstream sample before rebranding:

```bash
git clone --depth 1 https://github.com/ThanhNg224/android-app-starter-compose.git
cd android-app-starter-compose
./gradlew :app:assembleDebug
```

Open the project in Android Studio, select `:app`, and run it on an emulator or device. On Windows, use `gradlew.bat` instead of `./gradlew`.

Explore onboarding, settings, the weather/counter demo, and the UI Kit. No Firebase account is required for the sample. A live weather refresh needs network access; previously cached weather stays available offline. Run `./gradlew check` for the local verification gate.

## Initialize

To start a separate project, choose GitHub's **Use this template** button when available and clone the new repository. Alternatively, clone the source into a new directory and point `origin` at your own new repository before pushing. Use a clean checkout, then run:

```bash
python3 scripts/init_project.py --project-name AcmeShop --app-name "Acme Shop" --package com.acme.shop --scope full --clean-samples
```

Add `--dry-run` to preview first. Omit `--clean-samples` to retain demos, or use `--scope app-only` to preserve the library namespace. The initializer checks the recognized source layout and runs its build gate unless `--skip-build-check` is explicit. See `--help` for options. In a Git checkout the initializer switches to a local `develop` branch and points Dependabot at it; review `git status` and `git diff`, commit the initialized files, and confirm `origin` is your own new repository before pushing. Review [Git workflow](docs/GIT_FLOW.md) and adapt CI branch triggers to your chosen branch model.

Open the initialized directory in Android Studio with JDK 21 and sync Gradle. Add features using [the feature guide](docs/FEATURE_TEMPLATE.md); generate a fresh Baseline Profile after defining your application's journeys.

## Project structure

| Module | Responsibility |
| --- | --- |
| `:app` | App shell, navigation, Hilt bindings and product features |
| `:core` | Storage, networking, locale, theme and reusable platform contracts |
| `:core:ui` | Compose theme and shared UI components |
| `:baselineprofile` | Startup and navigation benchmark/profile journeys |

## Verification

[GitHub Actions](.github/workflows/check.yml) runs Python tooling tests, archive initializer smoke checks, Gradle verification, core release assembly and isolated publication checks. Its Android API 34 emulator job runs app and core UI instrumentation on PRs, pushes to main and manual runs. Baseline Profile collection runs weekly or on manual dispatch, not on normal PRs. These checks do not establish physical-device or accessibility certification.

For the exact local checks and proof boundaries, see [Verification](docs/VERIFICATION.md).

## Contributing

Want to make the upstream starter better? Check the [open issues](https://github.com/ThanhNg224/android-app-starter-compose/issues), or start with a [good first issue](https://github.com/ThanhNg224/android-app-starter-compose/contribute). Bug reports, focused code changes, reproducible tests and documentation improvements are welcome. Before starting a new capability or a large refactor, describe the use case on an issue so we can agree on the scope.

Read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a PR. Human, AI-assisted and automated contributions are welcome under the same [review standards](CONTRIBUTING.md#how-maintainers-review). Bring a focused change, reproducible evidence and honest test results. The goal is a starter people can actually build and extend, not a collection of unrelated features.

## Further reading

- [Architecture](docs/ARCHITECTURE.md) and [Kotlin/Android standards](docs/STANDARD.md)
- [Core modules, API and publication](docs/CORE_MODULES.md)
- [Design system](docs/DESIGN_SYSTEM.md)
- [Verification](docs/VERIFICATION.md) and [Git workflow](docs/GIT_FLOW.md)

Licensed under the [MIT License](LICENSE).
