package com.thanhng224.androidcomposebase.core.ui.components

import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.thanhng224.androidcomposebase.core.ui.theme.AndroidComposeBaseTheme
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import kotlin.math.max
import kotlin.math.min

@RunWith(AndroidJUnit4::class)
class StaticErrorContrastTest {
    @get:Rule
    val composeRule = createComposeRule()

    @Test
    fun normalErrorTextOnDarkCardMeetsFourPointFiveContrast() {
        var ratio = 0f
        composeRule.setContent {
            AndroidComposeBaseTheme(darkTheme = true, dynamicColor = false) {
                val colors = MaterialTheme.colorScheme
                val text = colors.error.luminance()
                val container = colors.surfaceContainer.luminance()
                ratio = (max(text, container) + 0.05f) / (min(text, container) + 0.05f)
            }
        }
        composeRule.runOnIdle { assertTrue("Actual contrast: $ratio", ratio >= 4.5f) }
    }
}
