[Back to HealthPal](../README.md) · **English** · [繁體中文](engineering.zh-TW.md)

# Engineering notes for iOS


| Core technology | Engineering challenge and implementation |
| :--- | :--- |
| **Prescription and meal recognition**<br>GPT-4o · JSON Schema | **“Two tablets” and “twice a day” put the same number in different fields.** Separate schemas define the fields for prescription details and meal nutrient estimates. Dart checks the structure, then the user verifies the prescription against the label before saving. |
| **AI request quotas**<br>Cloud Functions | **Two simultaneous requests could both see one remaining AI call.** After verifying the caller’s identity, the backend checks and updates both user and service quotas in a single Firestore transaction. Only one request can claim the last available call. |
| **AI context management**<br>Context Engineering · `Future.wait` | **Limiting the model’s input can leave gaps in medication history.** HealthPal runs queries in parallel with separate time and record limits. It fetches one extra entry for both the medication list and the intake log to detect truncation. When data is incomplete, the prompt tells the model to omit adherence percentages. |
| **Safe prescription retries**<br>Firestore · Idempotency | **A phone can lose its connection after the server saves a prescription.** HealthPal assigns stable IDs to the medications and saves them together with a batch receipt. If a retry finds that receipt, it skips the write, preventing duplicates and preserving later deletions. |
| **Medication and inventory consistency**<br>Firestore Transactions | **Two devices can mark the same dose as taken at once.** A transaction rereads the dose status to determine whether to deduct stock, then updates the status, inventory and log together. Undo restores the quantity actually deducted. |
| **Dose logging rate**<br>Event Reconstruction | **Logging, undoing and logging again creates three events for one dose.** HealthPal uses the last valid action for each scheduled slot, then calculates the share of due slots marked as taken. It withholds the percentage when the history is incomplete. |
| **Medication reminders**<br>Local Notifications | **Long courses across several medications can exceed the app’s budget of 60 notifications.** Each reschedule subtracts pending non-medication notifications, fills the available slots with the earliest reminders in a rolling 30-day window and tracks coverage for each medication. |
| **Blood pressure pairing and deduplication**<br>HealthKit · SHA-256 | **A single blood pressure reading can arrive in two parts and appear in multiple syncs.** HealthPal pairs each systolic sample with the first diastolic sample less than 60 seconds away. A hashed source ID directs repeat imports to the same record. Closely spaced readings can still be mispaired. |
| **Family access control**<br>Firestore Security Rules | **A relative’s old sharing settings can remain in the database after they leave and rejoin.** On each read, Firestore rules check both sides of the relationship, the current invitation ID and the permitted data categories. Settings tied to the previous invitation no longer grant access. |
| **Ubuntu tests and macOS builds**<br>GitHub Actions · Ubuntu · macOS | Flutter tests can pass while native dependencies fail to build. Ubuntu runs the suites. macOS checks the Widget against device and simulator SDKs, builds the unsigned device app and verifies both executables inside the app bundle. |
| **Build reproducibility**<br>Ruby · JSON · CocoaPods | Run #26 found 20 plugin checksum differences. Changing only empty-array whitespace in the local specifications reproduced all 20. Run #27 pinned Ruby 3.4.2 and JSON 2.9.1, checked versions inside CocoaPods, retained `pod install --deployment` and verified the lockfile after building. Changing both versions together prevents isolating either one as the sole cause. |

## View AI quotas, sync rules and implementation links

| Implementation | Design details |
| --- | --- |
| [Cloud Functions](../functions/index.js) · [AI client](../lib/services/ai/ai_client.dart) | The backend holds the key, verifies Firebase ID tokens and updates quotas transactionally. Limits are 10 requests per minute and 50 per day per user, with 1,000 per day across the service. The client retries explicit rate limits, never timeouts. Request limits cannot guarantee a spending cap. |
| [Health context queries](../lib/repositories/health_context_repository.dart) | Up to 100 health records over 30 days, 50 medication logs and 50 meals over seven days, plus 100 medication entries. Separate flags track whether the medication list or log was truncated. |
| [Reminder planner](../lib/services/medication_reminder_planner.dart) · [Recording rate](../lib/services/medication_adherence.dart) | The planner subtracts other pending notifications from a budget of 60. The rate counts only scheduled doses already due and excludes deleted and as-needed medications. |
| [Blood pressure pairing](../lib/services/health_platform_service.dart) | The search stops at the first eligible diastolic sample. It can skip a closer match or reuse the same sample for multiple systolic readings. |
| [Sync writes](../lib/services/health_record_sync_store.dart) | New records use the SHA-256 digest of the source ID as a stable document ID. Older records keep their IDs. Each batch contains at most 400 writes. |
| [Sharing rules](../firestore.rules) · [Session state](../lib/services/logout_coordinator.dart) | Fields require explicit consent. Checking both user ID and session generation lets the app detect stale responses even after the same user signs back in. |

[Prescription evaluation](prescription-evaluation.md) · [Medication inventory](medication-inventory.md)

## Build evidence

[Failed install #26](https://github.com/yjjj3/HealthPal/actions/runs/52183713232) · [Fix be0db18](https://github.com/yjjj3/HealthPal/commit/be0db18fb7ce8b687d860c30cb25982f908277f7) · [Successful build #27](https://github.com/yjjj3/HealthPal/actions/runs/52189828127)

The simulator SDK check covers Swift types in the Widget. The unsigned device build also checks that the packaged app contains the Widget executable. Neither step exercises HealthKit permissions or notification delivery.

[Build instructions](../README.md#getting-started) · [iPhone checks](../README.md#manual-validation-on-iphone)
