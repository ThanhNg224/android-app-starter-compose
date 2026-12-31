package com.thanhng224.androidcomposebase.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.union
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ScaffoldDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.SubcomposeLayout
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.dp

private val LocalFloatingNavigationBottom = compositionLocalOf { 0.dp }

/** Include the measured navigation slot (already including system insets) once in Scaffold padding. */
@Composable
internal fun appContentWindowInsets(): WindowInsets =
    ScaffoldDefaults.contentWindowInsets.union(WindowInsets(bottom = LocalFloatingNavigationBottom.current))

/** Keep the viewport open behind the floating bar; apply the bottom padding to scroll content instead. */
@Composable
internal fun PaddingValues.withoutBottom(): PaddingValues {
    val direction = LocalLayoutDirection.current
    return PaddingValues.Absolute(
        left = calculateLeftPadding(direction),
        top = calculateTopPadding(),
        right = calculateRightPadding(direction),
    )
}

/** Measures the complete navigation slot before composing full-viewport content in the same layout pass. */
@Composable
internal fun FloatingNavigationLayout(
    modifier: Modifier = Modifier,
    navigation: @Composable () -> Unit,
    content: @Composable () -> Unit,
) {
    SubcomposeLayout(modifier.background(MaterialTheme.colorScheme.background)) { constraints ->
        val loose = constraints.copy(minWidth = 0, minHeight = 0)
        val bars = subcompose(FloatingSlot.Navigation, navigation).map { it.measure(loose) }
        val bottom = (bars.maxOfOrNull { it.height } ?: 0).toDp()
        val screens =
            subcompose(FloatingSlot.Content) {
                CompositionLocalProvider(LocalFloatingNavigationBottom provides bottom, content = content)
            }.map { it.measure(constraints) }
        layout(constraints.maxWidth, constraints.maxHeight) {
            screens.forEach { it.placeRelative(0, 0) }
            bars.forEach { it.placeRelative((constraints.maxWidth - it.width) / 2, constraints.maxHeight - it.height) }
        }
    }
}

private enum class FloatingSlot { Navigation, Content }
