package com.thanhng224.androidcomposebase.presentation

import androidx.activity.ComponentActivity
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.requiredSize
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.ScaffoldDefaults
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performScrollToIndex
import androidx.compose.ui.unit.dp
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import kotlin.math.roundToInt

@RunWith(AndroidJUnit4::class)
class FloatingNavigationLayoutTest {
    @get:Rule
    val rule = createAndroidComposeRule<ComponentActivity>()

    @Test
    fun overlaysFullViewportButKeepsLastItemReachableWithChangingNavigationInsets() {
        val visible = mutableStateOf(true)
        val height = mutableStateOf(48.dp)
        val insetHeight = mutableStateOf(24)
        val pads = mutableListOf<Pair<Int, Int>>()
        val density = rule.activity.resources.displayMetrics.density
        rule.setContent {
            val insets = WindowInsets(bottom = insetHeight.value)
            FloatingNavigationLayout(
                modifier = Modifier.requiredSize(320.dp, 320.dp).testTag("shell"),
                navigation = {
                    if (visible.value) {
                        Box(
                            Modifier
                                .fillMaxWidth()
                                .windowInsetsPadding(insets)
                                .height(height.value)
                                .background(MaterialTheme.colorScheme.surface)
                                .testTag("bar"),
                        )
                    }
                },
                content = {
                    val localDensity = LocalDensity.current
                    val safeBottom = ScaffoldDefaults.contentWindowInsets.getBottom(localDensity)
                    val contentInsets = appContentWindowInsets()
                    val measuredBottom = contentInsets.getBottom(localDensity)
                    SideEffect { pads += safeBottom to measuredBottom }
                    Scaffold(contentWindowInsets = contentInsets) { innerPadding ->
                        LazyColumn(
                            modifier = Modifier.fillMaxSize().padding(innerPadding.withoutBottom()).testTag("list"),
                            contentPadding = PaddingValues(bottom = innerPadding.calculateBottomPadding()),
                        ) {
                            items(20) { index ->
                                Box(Modifier.fillMaxWidth().height(48.dp).testTag("row-$index"))
                            }
                        }
                    }
                },
            )
        }

        fun assertPadding(
            barDp: Int,
            insetPx: Int,
        ) {
            rule.runOnIdle {
                assertTrue(pads.isNotEmpty())
                val (safe, measured) = pads.last()
                assertEquals(maxOf(safe, (barDp * density).roundToInt() + insetPx), measured)
            }
        }

        fun assertOverlayAndClearLastItem() {
            val bar = rule.onNodeWithTag("bar").fetchSemanticsNode().boundsInRoot
            val list = rule.onNodeWithTag("list").fetchSemanticsNode().boundsInRoot
            assertTrue("The scroll viewport must extend behind the bar", list.bottom > bar.top)
            rule.onNodeWithTag("list").performScrollToIndex(19)
            val last = rule.onNodeWithTag("row-19").fetchSemanticsNode().boundsInRoot
            assertTrue("The last row must clear the floating bar", last.bottom <= bar.top + 1f)
        }

        assertPadding(48, 24)
        assertOverlayAndClearLastItem()
        rule.runOnIdle {
            height.value = 80.dp
            insetHeight.value = 40
        }
        assertPadding(80, 40)
        assertOverlayAndClearLastItem()
        rule.runOnIdle { visible.value = false }
        assertPadding(0, 0)
        rule.onNodeWithTag("bar").assertDoesNotExist()
    }
}
