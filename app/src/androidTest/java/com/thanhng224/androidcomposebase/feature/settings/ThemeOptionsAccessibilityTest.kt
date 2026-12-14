package com.thanhng224.androidcomposebase.feature.settings

import android.content.Context
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.width
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.test.assertHasClickAction
import androidx.compose.ui.test.assertIsNotSelected
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.thanhng224.androidcomposebase.R
import com.thanhng224.androidcomposebase.core.theme.AppTheme
import com.thanhng224.androidcomposebase.feature.settings.presentation.ui.ThemeOptions
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ThemeOptionsAccessibilityTest {
    @get:Rule
    val composeRule = createComposeRule()

    @Test
    fun narrowLargeTextCanSelectDarkTheme() {
        val theme = mutableStateOf(AppTheme.SYSTEM)
        val context = ApplicationProvider.getApplicationContext<Context>()
        composeRule.setContent {
            val density = LocalDensity.current.density
            CompositionLocalProvider(LocalDensity provides Density(density, fontScale = 2f)) {
                MaterialTheme {
                    Box(modifier = Modifier.width(320.dp)) {
                        ThemeOptions(selectedTheme = theme.value, onThemeSelected = { theme.value = it })
                    }
                }
            }
        }

        val system = composeRule.onNodeWithText(context.getString(R.string.settings_theme_system))
        val dark = composeRule.onNodeWithText(context.getString(R.string.settings_theme_dark))
        system.assertIsSelected()
        dark.assertHasClickAction().performClick().assertIsSelected()
        system.assertIsNotSelected()
    }
}
