#!/usr/bin/env bash
set -euo pipefail

# The upstream sample is the only source of publication screenshots; generated
# projects (including clean-sample projects) do not need this CI export.
fixture=app/src/androidTest/java/com/thanhng224/androidcomposebase/sample/designsystem/FoundationScreenshotCaptureTest.kt
if [[ ! -f "$fixture" ]]; then
  exit 0
fi

# connectedDebugAndroidTest uninstalls the tested APKs after running. Reinstall
# its exact APKs to export the fixture output before the emulator stops.
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb install -r -t app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb shell am instrument -w -e revision "${GITHUB_SHA:-$(git rev-parse HEAD)}" \
  -e class com.thanhng224.androidcomposebase.sample.designsystem.FoundationScreenshotCaptureTest \
  com.thanhng224.androidcomposebase.test/androidx.test.runner.AndroidJUnitRunner | tee /tmp/foundation-capture.log
grep -Fq "OK (2 tests)" /tmp/foundation-capture.log
adb pull /sdcard/Android/data/com.thanhng224.androidcomposebase/files/foundation-captures ./foundation-captures
test -s foundation-captures/foundation-dark-overview.png
test -s foundation-captures/foundation-light-overview.png
test -s foundation-captures/metadata.txt
