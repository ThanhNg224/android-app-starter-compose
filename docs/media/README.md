# Upstream visual review captures

The visuals in the [project README](../../README.md) show existing Compose UI fixtures rendered by the real debug application on a Pixel 6-profile Android emulator. They are illustrative review artifacts, not golden snapshots, accessibility certification, a benchmark, or a recording of an interaction.

- Source commit: [`b0b480c`](https://github.com/ThanhNg224/android-app-starter-compose/commit/b0b480ccf0937a492945312eac9eb99a6ce3c090)
- Capture run: [GitHub Actions 52473123222](https://github.com/ThanhNg224/android-app-starter-compose/actions/runs/52473123222), head `8f25231e78cec04b4788a4d2963223dfaa24829a` (temporary screenshot export only; UI sources unchanged), checked-out PR merge revision `2d1f1cdd1bf509ed7def7be47186f46b990defa9`; both existing CI jobs and capture succeeded.
- Source artifact: `compose-launch-captures`, SHA-256 `f4dcfc9b3ea2031276fabcb34e6532ec5d0743b597905f16338350b98fa56739` (Actions retention limits apply).
- APK source version 0.1.0, Android API 34, x86_64 emulator, density 420 dpi, font scale 1.0, static light/dark theme with dynamic color disabled. Captured root PNGs are 1080 × 2400 pixels (display-metrics viewport recorded as 1080 × 2209).

## Included images

| File | Original fixture output |
| --- | --- |
| [ui-kit-light.png](ui-kit-light.png) | `foundation-light-overview.png` |
| [ui-kit-dark.png](ui-kit-dark.png) | `foundation-dark-overview.png` |
| [navigation-rail-simulated.png](navigation-rail-simulated.png) | `rail-simulated-light.png` |
| [social-preview.png](social-preview.png) | 1280 × 640 sharing graphic composed from the actual light/dark captures, with project title and feature labels. |
| [ui-tour.gif](ui-tour.gif) | Six distinct static captures: light/dark overview, light inputs, dark states, light/dark simulated rail. Three seconds per frame, 18 seconds per loop. It is a slideshow, not a screen recording. |

The three PNGs are proportionally resized to 540 × 1200. The GIF is proportionally resized to 360 × 800 and palette-optimized. No UI content is added or retouched in the screenshot PNGs or GIF. The social sharing graphic is a composition, not a raw screenshot. The rail fixture injects a 600 × 800 dp window configuration to demonstrate the alternate navigation layout on the emulator; it does not establish tablet/device compatibility. Sample labels and empty/error examples are synthetic.

## Reproduce (upstream source with samples retained)

Use Java 21, the checked-in wrapper and a running API 34 emulator. This runs only the existing [FoundationScreenshotCaptureTest](../../app/src/androidTest/java/com/thanhng224/androidcomposebase/sample/designsystem/FoundationScreenshotCaptureTest.kt), which renders actual Compose UI and exports PNGs.

```sh
./gradlew :app:assembleDebug :app:assembleDebugAndroidTest
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb install -r -t app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb shell am instrument -w -e revision "$(git rev-parse HEAD)" \
  -e class com.thanhng224.androidcomposebase.sample.designsystem.FoundationScreenshotCaptureTest \
  com.thanhng224.androidcomposebase.test/androidx.test.runner.AndroidJUnitRunner
adb pull /sdcard/Android/data/com.thanhng224.androidcomposebase/files/foundation-captures ./foundation-captures
```

In CI the fixture returned `OK (2 tests)` and the output directory contained both static themes, additional state captures and two rail captures. Use only captured synthetic fixture data for public screenshots. If the starter has been initialized with `--clean-samples`, these upstream screenshots and instructions are historical; the gallery and capture fixtures are intentionally not part of the generated application.
