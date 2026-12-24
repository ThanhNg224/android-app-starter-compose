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

## AI-assisted and automated contributions

Human, AI-assisted and bot contributions are welcome. The same quality bar applies to everyone: we review the change, its evidence and its impact, not the tool used to produce it.

- If automation materially generated the change or submitted the PR, briefly describe its role in the PR. For autonomous accounts, identify a responsible maintainer or operator who can answer feedback and confirm the right to contribute. No prompt transcripts or private information are needed.
- Verify the proposed change against the current upstream source. Be able to explain the root cause or use case, why the chosen fix is appropriate, and what was actually checked.
- Prefer one well-scoped PR per issue. Avoid bulk claims, duplicate submissions, fabricated reports, unnecessary dependencies and broad mechanical rewrites. Do not post repetitive automated replies.
- Never present generated screenshots, benchmark estimates, invented logs or unrun tests as observed results. Clearly label mocks, fixtures and limitations. Contributors are responsible for licensing, attribution and the content they submit.
- Follow the [code of conduct](CODE_OF_CONDUCT.md). Automation is not an exception to project policies or GitHub's access controls.

## How maintainers review

A green CI run is necessary where checks apply, but does not establish correctness by itself. Reviewers assess each change on the current PR revision:

1. **Purpose and scope:** the issue links to a real starter use case, acceptance criteria are testable, and changes are focused. No unrelated cleanup, competing work or speculative features.
2. **Correctness and maintainability:** inspect the diff and surrounding code, regressions, failure/recovery paths and architecture boundaries. API or dependency changes need a clear rationale, compatibility evidence and applicable gates.
3. **Evidence:** require proportionate tests and reproducible commands/results, plus concrete source references for documentation. Behavioral fixes should include targeted regression coverage where feasible. For UI, verify relevant accessibility, state, locale, font scale and layout scenarios; distinguish local/emulator checks from physical-device checks.
4. **Security and CI:** review workflow/dependency changes before approving a fork's execution; keep credentials and privileged workflows isolated from untrusted PR code. Check the latest head and applicable CI jobs, not an older green run. Never weaken checks or bypass review to admit a contribution.
5. **Decision:** approve only when the current scope and evidence meet the criteria; request specific changes when they do not. Re-review changed lines and check fresh relevant evidence after revisions. Close duplicate, out-of-scope or repeatedly unsupported PRs with a short reason.

The maintainer makes the final merge decision. Respond to feedback on the existing PR rather than opening duplicates. Contributions are submitted under the repository's [MIT License](LICENSE).
