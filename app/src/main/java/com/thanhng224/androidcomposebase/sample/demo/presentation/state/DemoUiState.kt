package com.thanhng224.androidcomposebase.sample.demo.presentation.state

import com.thanhng224.androidcomposebase.sample.demo.domain.usecase.DEMO_COUNTER_MAX

data class DemoUiState(
    val count: Int = 0,
    val weather: DemoWeatherState = DemoWeatherState.Loading,
    val pendingMessages: List<PendingDemoMessage> = emptyList(),
) {
    val canIncrement: Boolean get() = count < DEMO_COUNTER_MAX
}
