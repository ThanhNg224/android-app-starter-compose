package com.thanhng224.androidcomposebase.sample.demo.domain.usecase

import javax.inject.Inject

internal const val DEMO_COUNTER_MAX = 10

class IncrementCounterUseCase
    @Inject
    constructor() {
        operator fun invoke(currentCount: Int): IncrementResult {
            if (currentCount >= DEMO_COUNTER_MAX) {
                return IncrementResult(count = currentCount, capped = true)
            }
            val nextCount = currentCount + 1
            return IncrementResult(count = nextCount, capped = nextCount == DEMO_COUNTER_MAX)
        }

        data class IncrementResult(
            val count: Int,
            val capped: Boolean,
        )
    }
