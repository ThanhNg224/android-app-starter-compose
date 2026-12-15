package com.thanhng224.androidcomposebase.localization

import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.app.AppCompatDelegate
import androidx.core.os.LocaleListCompat
import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.runner.lifecycle.ActivityLifecycleCallback
import androidx.test.runner.lifecycle.ActivityLifecycleMonitorRegistry
import androidx.test.runner.lifecycle.Stage
import com.thanhng224.androidcomposebase.MainActivity
import com.thanhng224.androidcomposebase.R
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.util.Locale
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

@RunWith(AndroidJUnit4::class)
class AppLocaleActivityTest {
    @After
    fun resetAppLocale() {
        AppCompatDelegate.setApplicationLocales(LocaleListCompat.getEmptyLocaleList())
        InstrumentationRegistry.getInstrumentation().waitForIdleSync()
    }

    @Test
    fun changingAppLocaleRecreatesComposeHostAndResolvesLocalizedResources() {
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            scenario.onActivity { activity ->
                assertTrue(activity is AppCompatActivity)
            }
            scenario.applyLocaleAndAwaitResume("en", requireRecreation = false)
            scenario.applyLocaleAndAwaitResume("vi-VN", requireRecreation = true)

            scenario.onActivity { activity ->
                val currentLocale = activity.resources.configuration.locales[0]
                assertEquals("vi", currentLocale.language)
                assertEquals(
                    "Cài đặt",
                    activity.getString(R.string.navigation_settings),
                )
            }
        }
    }

    private fun ActivityScenario<MainActivity>.applyLocaleAndAwaitResume(
        languageTag: String,
        requireRecreation: Boolean,
    ) {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val monitor = ActivityLifecycleMonitorRegistry.getInstance()
        val targetLanguage = Locale.forLanguageTag(languageTag).language
        val resumed = CountDownLatch(1)
        var original: MainActivity? = null
        val callback =
            ActivityLifecycleCallback { activity, stage ->
                if (stage == Stage.RESUMED &&
                    activity is MainActivity &&
                    (!requireRecreation || activity !== original) &&
                    activity.resolvedLanguage() == targetLanguage
                ) {
                    resumed.countDown()
                }
            }

        try {
            onActivity { activity ->
                original = activity
                monitor.addLifecycleCallback(callback)
                AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags(languageTag))
                if (!requireRecreation && activity.resolvedLanguage() == targetLanguage) {
                    resumed.countDown()
                }
            }

            // The platform posts the updated configuration asynchronously. A single idle check can
            // return before that message is queued; wait on the resumed activity instead.
            assertTrue("Timed out waiting for a resumed MainActivity with locale $languageTag", resumed.await(15, TimeUnit.SECONDS))
        } finally {
            instrumentation.runOnMainSync { monitor.removeLifecycleCallback(callback) }
        }
    }

    private fun MainActivity.resolvedLanguage(): String {
        val locales = resources.configuration.locales
        return locales[0].language
    }
}
