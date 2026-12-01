package com.thanhng224.androidcomposebase.baselineprofile

import androidx.test.uiautomator.By
import androidx.test.uiautomator.UiDevice
import androidx.test.uiautomator.Until
import java.util.regex.Pattern

// Resource names exposed by Compose semantics in the target app, not localized labels.
private const val ONBOARDING_CONTINUE_TAG = "onboarding_continue"
internal const val HOME_WELCOME_TAG = "home_welcome_title"
private const val STARTUP_TIMEOUT_MS = 15_000L

internal fun UiDevice.awaitHomeAfterLaunch() {
    val startup =
        checkNotNull(
            wait(
                Until.findObject(By.res(Pattern.compile("$ONBOARDING_CONTINUE_TAG|$HOME_WELCOME_TAG"))),
                STARTUP_TIMEOUT_MS,
            ),
        ) { "Neither onboarding nor Home appeared after launch" }

    if (startup.resourceName == ONBOARDING_CONTINUE_TAG) {
        val continueButton =
            checkNotNull(
                wait(
                    Until.findObject(By.res(ONBOARDING_CONTINUE_TAG).clickable(true).enabled(true)),
                    STARTUP_TIMEOUT_MS,
                ),
            ) { "Onboarding button was not clickable" }
        continueButton.click()
        check(wait(Until.hasObject(By.res(HOME_WELCOME_TAG)), STARTUP_TIMEOUT_MS)) {
            "Home did not appear after tapping the onboarding button"
        }
    }
}
