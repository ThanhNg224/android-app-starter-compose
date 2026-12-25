# WorkManager recipe

The starter configures WorkManager with Hilt and includes `HeartbeatWorker` as a reference worker. The worker is intentionally not scheduled by the sample application. Add scheduling from the feature or user action that owns the work so background activity stays opt-in.

## Enqueue unique one-time work

Use a stable name for work that represents one logical operation. `REPLACE` keeps a newer request from waiting behind an obsolete request.

```kotlin
import android.content.Context
import androidx.work.Constraints
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import com.thanhng224.androidcomposebase.work.HeartbeatWorker
import java.util.UUID

fun enqueueHeartbeat(context: Context): UUID {
    val constraints = Constraints.Builder()
        .setRequiredNetworkType(NetworkType.CONNECTED)
        .build()
    val request = OneTimeWorkRequestBuilder<HeartbeatWorker>()
        .setConstraints(constraints)
        .build()

    WorkManager.getInstance(context).enqueueUniqueWork(
        "heartbeat",
        ExistingWorkPolicy.REPLACE,
        request,
    )
    return request.id
}
```

Choose `ExistingWorkPolicy.KEEP` when an existing request should win and a new request should be ignored. Use `APPEND` or `APPEND_OR_REPLACE` only when the operations form an intentional chain.

The worker can also use input data when the operation needs a small serializable value. Keep credentials, large payloads and application state in the owning data layer instead of placing them in a work request.

## Observe status and cancel work

Keep the ID returned by the user action that enqueues the work (`val id = enqueueHeartbeat(context)`). Collect status for that ID from a lifecycle-aware coroutine so restarting collection does not enqueue another request.

```kotlin
val workManager = WorkManager.getInstance(context)

workManager.getWorkInfoByIdFlow(id).collect { workInfo ->
    val state = workInfo?.state
    // Render ENQUEUED, RUNNING, SUCCEEDED, FAILED or CANCELLED as appropriate.
}
```

Cancel the same logical operation by its unique name.

```kotlin
WorkManager.getInstance(context).cancelUniqueWork("heartbeat")
```

Cancellation is cooperative. A worker should return promptly when its coroutine is cancelled and should not start an unrelated replacement request from inside `doWork`.

## The included reference worker

`HeartbeatWorker` demonstrates the Hilt worker pattern already wired into the application. It logs once and returns `Result.success()`. Replace the body with application work and inject the smallest repository or use case needed by that operation.

The app supplies a `Configuration.Provider` through `AndroidComposeBaseApplication` and keeps Hilt's `HiltWorkerFactory` in that configuration. Do not add a second WorkManager initializer to the manifest. The sample manifest removes the default initializer because the application supplies its own configuration.

## Testing

The app already includes the `work-testing` dependency and an instrumentation test for `HeartbeatWorker`. For a scheduled operation, use WorkManager's test APIs to enqueue the request, advance or run it with the test driver when needed, and assert the resulting `WorkInfo` state. Keep such tests focused on scheduling, constraints and observable results.

This recipe does not schedule work by default. Add an explicit user action or feature-owned trigger before calling `enqueueHeartbeat`.