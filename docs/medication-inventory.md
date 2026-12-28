[Back to HealthPal](../README.md) · **English** · [繁體中文](medication-inventory.zh-TW.md)

# Medication inventory consistency

## What should undo restore after a dose change?

Start with 10 tablets. A user accidentally logs 2 tablets in the morning. That afternoon they change the dose setting to 1 tablet, notice the earlier mistake and undo it. Restoring inventory requires the amount actually deducted that morning.

| Action | Restore current dose | Restore original deduction |
| --- | ---: | ---: |
| Log 2 tablets in the morning | 8 | 8 |
| Change the dose setting to 1 | 8 | 8 |
| Undo the morning entry | 9 | **10** |

## Preserving the original deduction

A single Firestore transaction updates intake status, the log, stock and a receipt. For each time slot, `intake_receipts` stores the date, original dose and amount deducted. On undo, the app checks the date and time slot, restores the quantity in `deducted` and removes the receipt.

If another screen has updated the state or the date changes during the operation, the app asks the user to reload. This example covers a same-day correction.

## Verification

The table is illustrative. A separate automated test starts with 0.25 tablets in stock and a configured dose of 0.5. After a dose edit, undo must restore only the 0.25 actually deducted. The test uses a simulated database. Cross-device sync still requires separate device testing.

[Transaction implementation](../lib/services/firestore_service.dart) · [Consistency tests](../test/medication_consistency_test.dart)

## Scope of verification

The example describes a single undo operation. To test offline convergence, edit and undo on separate devices, reconnect in both orders and compare the ledger and final stock. This scenario still needs device validation. [Verification scope](../README.md#testing-and-validation)
