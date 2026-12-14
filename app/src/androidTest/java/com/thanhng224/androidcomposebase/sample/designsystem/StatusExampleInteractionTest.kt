package com.thanhng224.androidcomposebase.sample.designsystem

import android.content.Context
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.thanhng224.androidcomposebase.R
import com.thanhng224.androidcomposebase.sample.designsystem.presentation.ui.StatusExampleCard
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import com.thanhng224.androidcomposebase.core.ui.R as UiR

@RunWith(AndroidJUnit4::class)
class StatusExampleInteractionTest {
    @get:Rule
    val composeRule = createComposeRule()

    @Test
    fun emptyActionAddsSampleItemAndCanReset() {
        setContent(initialError = false)
        clickText(R.string.design_system_states_empty_action)
        assertText(R.string.design_system_item_added)
        clickText(R.string.design_system_reset_example)
        assertText(R.string.design_system_states_empty_title)
    }

    @Test
    fun retryRecoversAndCanReplayError() {
        setContent(initialError = true)
        clickText(UiR.string.core_ui_retry)
        assertText(R.string.design_system_retry_recovered)
        clickText(R.string.design_system_reset_example)
        assertText(R.string.design_system_states_error_title)
    }

    private fun setContent(initialError: Boolean) {
        composeRule.setContent {
            MaterialTheme {
                StatusExampleCard(initialError = initialError)
            }
        }
    }

    private fun clickText(id: Int) {
        composeRule.onNodeWithText(string(id)).performClick()
    }

    private fun assertText(id: Int) {
        composeRule.onNodeWithText(string(id)).assertIsDisplayed()
    }

    private fun string(id: Int): String =
        ApplicationProvider.getApplicationContext<Context>().getString(id)
}
