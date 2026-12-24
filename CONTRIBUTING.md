# Contributing

Thanks for helping improve the Android Compose starter. The project aims to stay small enough to understand and reliable enough to build on. Useful bug reports, focused fixes, examples, tests and docs are all welcome.

## Find something to work on

- Browse [upstream open issues](https://github.com/ThanhNg224/android-app-starter-compose/issues) and [good first issues](https://github.com/ThanhNg224/android-app-starter-compose/contribute).
- Check for related issues and PRs first. If someone is already working on a task, coordinate with them instead of duplicating their work.
- If you want to tackle an open task, leave a brief note describing your approach. For a new feature, dependency, API change or broad refactor, open an issue first and discuss its value to starter users.
- Reproduce suspected bugs on an unmodified checkout when possible. Include the affected version or commit, Android/API version if relevant, steps, expected and observed behavior, and sanitized logs.

You don't need to claim an issue to report a bug or suggest an improvement. Avoid empty claim comments or multiple competing PRs for the same change.

## Set up your fork

1. Fork the upstream repository and clone your fork locally.
2. Use Android Studio, JDK 21, Android SDK Platform 37, and Python 3.12+ for the tooling scripts (see [README](README.md)).
3. Create a topic branch from an up-to-date `main` (for example, `fix/weather-retry`). Do not run the project initializer on the checkout you intend to contribute back to the starter.
4. Confirm the unmodified sample builds with `./gradlew :app:assembleDebug` and familiarize yourself with the area you plan to change.

On Windows, use `gradlew.bat` instead of `./gradlew`. Keep your PR targeted to upstream `main`.

## Keep the starter consistent

- Read the relevant [architecture](docs/ARCHITECTURE.md), [standards](docs/STANDARD.md), [feature guide](docs/FEATURE_TEMPLATE.md) and [design system](docs/DESIGN_SYSTEM.md) sections. Keep app features and Hilt bindings in `:app`; reusable modules must not depend on them.
- Reuse existing components and contracts. Prefer small, focused fixes over new abstractions or unrelated formatting. Preserve existing public API behavior unless a deliberate change has been discussed.
- Include the behavior tests that matter for your change. UI changes should account for large font sizes, compact/expanded windows, light/dark themes, insets and English/Vietnamese strings. Don't claim device or TalkBack coverage unless you actually ran it.
- Never commit credentials, private user/device data, local config, generated build output or unrelated changes.

## Verify your changes

Choose the appropriate checks from [Verification](docs/VERIFICATION.md). For reference:

| Change | Check |
| --- | --- |
| Docs only | `git diff --check` and verify links/claims |
| Kotlin or Android behavior | Affected module checks and `./gradlew check` for project-wide changes |
| Public library API | `./gradlew :core:apiCheck :core:ui:apiCheck` and inspect API dump changes |
| Initializer or tooling | `python3 -B -m unittest discover -s scripts -p 'test_*.py' --verbose` and relevant [archive smoke checks](docs/VERIFICATION.md#archive-initializer-smoke) |
| UI behavior (with running emulator) | `./gradlew :app:connectedDebugAndroidTest :core:ui:connectedDebugAndroidTest` |

Before requesting review, run the appropriate checks and state the exact results and anything you could not run. A passing local test is not evidence of remote CI, physical-device validation or release readiness. Do not skip or weaken an existing check just to make CI pass.

## Open a pull request

Keep the changes reviewable and use a concise title. In the description, link the issue, explain what changed and why, note any API or compatibility impact, and list your checks. Include screenshots or video for visual changes when available (without personal data). See the [Git workflow](docs/GIT_FLOW.md) for existing commit conventions.

AI-assisted contributions are welcome under the same standards as other contributions. Understand, review and test the code you submit, and be prepared to explain it. Repeated low-value PRs, mass claim comments and unverified test claims are not useful to the project. Follow the [code of conduct](CODE_OF_CONDUCT.md) and treat other contributors respectfully.

Maintainers review scope, correctness and checks before merging. A passing check alone does not guarantee acceptance. Respond to feedback on the existing PR rather than opening duplicates. Contributions are submitted under the repository's [MIT License](LICENSE).
