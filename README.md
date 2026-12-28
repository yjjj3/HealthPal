**English** · [繁體中文](README.zh-TW.md)

![HealthPal for iOS. Track medication, meals and health trends, and choose what to share with family.](docs/readme/en/cover.png)

[Preview](#app-preview) · [My work](#my-contributions) · [Architecture](#system-architecture)<br>
[Engineering](#engineering-highlights) · [Research](#research-and-evaluation) · [Tests](#testing-and-validation) · [Setup](#getting-started)

# HealthPal

[![CI status on main](https://github.com/yjjj3/HealthPal/actions/workflows/validate.yml/badge.svg?branch=main&event=push)](https://github.com/yjjj3/HealthPal/actions/workflows/validate.yml?query=branch%3Amain+event%3Apush)

`iOS 16+`  `Flutter`  `Firebase`  `HealthKit`  `GPT-4o`

## Project overview

HealthPal is an **iOS app for managing chronic conditions**. A prescription label, a meal photo and a home blood pressure reading all become part of the same daily record. Users can track sleep and activity, share selected information with family and export a PDF for a clinic visit.

## Project highlights

| Validation | Result |
| --- | --- |
| [Ubuntu tests](#testing-and-validation) | **348 passed**, 1 skipped, 0 failed across four suites |
| [macOS build](#testing-and-validation) | Unsigned iOS 16+ app built with its Widget embedded |
| [iPhone checks](#manual-validation-on-iphone) | **7 workflows** completed manually, including a reading from an OMRON monitor |

CI snapshot from [GitHub Actions #27](https://github.com/yjjj3/HealthPal/actions/runs/52189828127) · `be0db18`

## App preview

![Prescription scanning, AI meal analysis and OMRON blood pressure sync](docs/readme/en/preview.png)

Full size · [Prescription](docs/readme/scan.png) · [Meal analysis](docs/readme/meal.png) · [OMRON](docs/readme/pressure.png)

*Edited iPhone screenshots with personal data masked. OMRON readings reach HealthPal through Apple Health and HealthKit. The sync icon identifies Apple Health only.*

## Key features

**01 · Import a prescription.** Upload photos of several medication labels at once. Review the extracted names, doses and frequencies against the originals, correct any errors and set reminders without typing every field.

**02 · Log a meal from a photo.** Save estimates of calories, protein, fat and carbohydrates to the food diary. Daily totals make it easier to review meals together. Portions and cooking oil can be hard to judge from a photo.

**03 · Track blood pressure over time.** Once OMRON readings reach Apple Health, HealthPal imports them through HealthKit. The log shows both pressure values and the measurement time so users can review changes before a visit.

## My contributions

**Team capstone · Team lead.** I designed the app architecture, built the Flutter dashboard and six-tab navigation, and connected the frontend to Firebase. I implemented AI meal recognition from photos, completed outstanding backend integrations across modules and worked with teammates on health analysis.

**Independent work after graduation.** I added prescription label recognition to the medication workflow and brought OMRON blood pressure readings into the iOS health log through HealthKit.

<details>
<summary>Full breakdown of my capstone contributions</summary>

| Area | My work |
| --- | --- |
| Architecture and navigation | Designed the system, implemented the Flutter entry point and six-tab navigation, and built the dashboard. |
| Firebase | Set up Firebase, Firestore, database security rules and the iOS SDK. Built a shared authentication service for registration, sign-in, sign-out and password resets. |
| Meal recognition and health analysis | Implemented food recognition and calorie estimation from photos. Collaborated on AI analysis of health records. |
| Health records and reminders | Added sleep and exercise tracking, contributed to the medication log, and implemented alerts for scheduled doses, missed doses, blood glucose and blood pressure. |
| Family sharing and reports | Implemented family relationships, health data sharing and report export. Integrated modules and fixed bugs across features. |

</details>

## System architecture

![Flutter screens and services connect Firebase, the AI gateway and iOS services](docs/readme/en/flow.svg)

[View full-size architecture diagram ↗](docs/readme/en/flow.svg)

Flutter screens display records and collect edits. Shared services handle authentication, health data imports and reminder scheduling. Some screens read Firestore directly. By default, HealthPal routes AI requests through Firebase Cloud Functions. The gateway verifies the user’s identity and checks usage quotas before forwarding each request to GPT-4o.

## Engineering highlights

### 01 · Structured AI outputs and data reliability

HealthPal uses separate **JSON Schemas** to define the fields and data types for prescription scanning and meal analysis. Dart validates the returned data.

![Image validation, GPT-4o and field checks lead to separate prescription review and meal logging workflows](docs/readme/en/pipeline.svg)

[View full-size AI workflow ↗](docs/readme/en/pipeline.svg)

A response can follow the schema and still change the meaning of a label. For example, a model might read **one tablet twice a day** as **two tablets once a day**. Both schedules add up to two tablets per day, so checking the format or the daily total alone would miss the error.

HealthPal handles the risks of each task differently.

- **Prescription scanning** includes human-in-the-loop review. Users compare the medication name, dose and frequency with the original label, correct any errors and confirm the details before importing the record.
- **Meal analysis** presents calories, protein, fat and carbohydrates as estimates because a single photo rarely reveals exact portion sizes or how much cooking oil was used.

### 02 · Managing AI context

Sending the entire history increases input size. Limiting it can hide missing records. HealthPal fetches data in parallel with `Future.wait` and sets separate limits for each source.

| Source | Time window | Maximum included |
| --- | --- | ---: |
| Health records | 30 days | 100 |
| Dose logs | 7 days | 50 |
| Meals | 7 days | 50 |
| Medication list | No date filter | 100 |

To detect truncation, the app requests one extra dose log and one extra medication. If the history is incomplete, the prompt instructs the model to omit adherence percentages.

### 03 · Consistent writes across retries and devices

A connection can drop after Firestore saves a prescription. HealthPal writes the medication list and a receipt in one transaction. A retry checks that receipt before writing again. When two devices log the same dose, a transaction rereads its status before updating the log and inventory together.

[Explore the inventory consistency test](docs/medication-inventory.md)

### 04 · Blood pressure sync on iOS

HealthKit can return the two pressure values separately. HealthPal pairs each systolic reading with the first diastolic sample less than 60 seconds away. A stable ID derived from the systolic timestamp directs repeat imports to the same record.

**Limitation.** The first match may be farther away than another candidate. Rapid measurements can also reuse a diastolic sample.

### 05 · Reproducible iOS builds

The local build passed, but CocoaPods rejected 20 Flutter plugin checksums on the macOS runner. The workflow pins Ruby 3.4.2 and JSON 2.9.1 and checks the versions loaded inside CocoaPods 1.16.2. With both pins in place, `pod install --deployment` passed and the build left `Podfile.lock` unchanged.

The two versions changed together, so this run cannot isolate the effect of either one.

[Failed install #26](https://github.com/yjjj3/HealthPal/actions/runs/52183713232) · [Fix be0db18](https://github.com/yjjj3/HealthPal/commit/be0db18fb7ce8b687d860c30cb25982f908277f7) · [Successful build #27](https://github.com/yjjj3/HealthPal/actions/runs/52189828127)

[All eleven engineering decisions and source links](docs/engineering.md)

## Research and evaluation

### Linking Chinese and English names to medication products

A label may list the same product in two languages. Similar names can also refer to different strengths or dosage forms. This creates an **entity resolution** problem. When a label is incomplete, can a medication database improve identification without increasing false matches?

### Completed offline evaluation

The test used `MockClient` to return manually prepared reference answers as simulated API responses. HealthPal processed them through its production prescription parsing and conversion code. Across **16 synthetic text cases, 18 medication entries and 350 expected fields**, the test measured how well the app preserved the reference values. It made no calls to GPT-4o.

| Metric | Input | Normalized |
| --- | ---: | ---: |
| Matching fields | 350 / 350 | 349 / 350 |
| Cases with every field matching | 16 / 16 | 15 / 16 |
| Unexpected values added | 0 | 1 |

Of the 350 fields, **169 had known values and 181 were expected to remain unknown (`null`)**. The evaluator checks whether the app preserves known values and leaves unknown fields empty.

**Case `S03` explains the one mismatch.** The fixture supplies only `englishName` (`SYNTH-03`) and expects `name` to stay `null`. The parser copies the English name into that field. The production prompt also permits this fallback, although the offline test never ran the prompt.

The product and the evaluator use different definitions of `name`. To preserve the source, the prompt, parser and reference data could agree to leave missing names empty and derive a separate `displayName` for the UI.

### Future research: Database-assisted medication identification

HealthPal uses GPT-4o to read medication labels. In a blurry photo, the model may read the name correctly but miss the strength. If a product comes in two strengths, the name alone cannot distinguish them.

To test whether a medication database can reduce these errors, I plan to build a set of label images with manually verified product IDs. Each image will be processed once so both approaches use **the same model output**.

| Approach | How it identifies a product |
| --- | --- |
| GPT-4o | Use the model’s identification directly. |
| GPT-4o with database lookup | Check Chinese and English names, strength and dosage form. Flag insufficient evidence or multiple plausible matches as unresolved for user review. |

#### Research hypotheses

- **H1** — Database matching increases correct identification compared with the original output.
- **H2** — Allowing uncertain matches to remain unresolved reduces false matches compared with always selecting the top candidate.
- **H3** — Database assistance reduces both manual intervention and total review time per label.

A more conservative rule could shift work to users. The planned study tests H2 separately by changing only the decision rule within the database group.

#### Six evaluation metrics

Can database lookup reduce false matches while saving users time? Both approaches will be scored against the same human annotations before users review the results in the same interface.

| Metric | Measurement |
| --- | --- |
| **Correct ID rate** | Share of entries uniquely matched to the right product. |
| **False match rate** | Share assigned to the wrong product. |
| **Unresolved rate** | Share missed, ambiguous or lacking evidence. |
| **Manual intervention rate** | Share requiring selection, completion or correction. Count each once. Exclude confirmation alone. |
| **Correction time** | Median seconds from first edit or selection to confirmation for corrected entries only. |
| **Total review time** | Median seconds from display to final confirmation per completed label, including reading and reviews without edits. |

All four rates use all annotated medication entries as the denominator. Score identification once per entry before review. **Correct, false and unresolved sum to 100%.** Count missed entries as unresolved and report duplicate or extra predictions separately. The remaining metrics measure user effort.

For example, choosing between two strengths after checking the label counts as one intervention. Confirming a correctly identified strength without edits does not. In both cases, users still need to verify the dose, frequency and duration against the label.

> Offline testing has covered prescription parsing and data conversion. Accuracy on real labels, the effect of database lookup and the workload for users remain unmeasured.

[View evaluation methods, case analysis and limitations →](docs/prescription-evaluation.md)

## Testing and validation

### Continuous integration on Ubuntu and macOS

**348 passed · 1 skipped · 0 failed** · [GitHub Actions run #27](https://github.com/yjjj3/HealthPal/actions/runs/52189828127) · `be0db18` · 2026-12-28

Ubuntu runs the automated tests. macOS 26 builds the iOS app with Xcode 26.6. The badge tracks the latest push to `main`, while this table records one verified run.

| Runner | Check | Result |
| :--- | :--- | :---: |
| Ubuntu | Flutter static analysis | ✅ 0 errors |
| Ubuntu | Flutter tests | ✅ 301 passed, 1 skipped |
| Ubuntu | Python offline evaluation tools | ✅ 18/18 |
| Ubuntu | Node.js AI gateway | ✅ 11/11 |
| Ubuntu | Firestore security rules | ✅ 18/18 |
| macOS | Strict CocoaPods install and lockfile check | ✅ 55 pods, lockfile unchanged |
| macOS | iOS 16 deployment targets and Widget type checks | ✅ Device and simulator SDKs passed |
| macOS | Unsigned iOS debug build for devices | ✅ Build succeeded |
| macOS | Widget executable embedded in the app | ✅ Passed |

Only the four automated test suites count toward the total. Static analysis also reported 10 warnings and 348 informational findings, which the workflow allows.

The [prescription evaluation driver](test/prescription_eval_driver_test.dart#L251) skips by design when `HEALTHPAL_EVAL_OUTPUT` is unset. The 349/350 field result comes from a [separate offline run](docs/AI_OFFLINE_EVALUATION.md).

**Scope** · CI verified compilation and packaging of the app and Widget. A separate local build covered the iOS 18.2 x86_64 simulator. Device measurements, data sync and notification delivery were checked manually on iPhone.

<details>
<summary><strong>Run Flutter, backend, rules and Python tests</strong></summary>

Install the Flutter dependencies, Node.js, npm, the Firebase CLI, Java 21 or later and a compatible Firestore Emulator. Complete [Firebase setup](#getting-started) first so that `lib/firebase_options.dart` exists for Flutter.

```sh
flutter pub get --enforce-lockfile
flutter analyze --no-pub \
  --no-fatal-infos \
  --no-fatal-warnings
flutter test --no-pub
npm ci
npm --prefix functions ci
npm --prefix functions test
npm run test:rules
python3 -B -m unittest discover \
  -s tool/ai_dry_run \
  -p 'test_*.py'
```

Rules tests use the local emulator and `demo-healthpal-priority1`.

</details>

### Manual validation on iPhone

✅ marks each manual check completed after installing and launching HealthPal on an iPhone. The OMRON check covered one end-to-end measurement and import.

| Test | Verification | Result |
| :--- | :--- | :---: |
| OMRON sync | A monitor reading synced to Apple Health through the OMRON app. After authorization, HealthPal imported and displayed it via HealthKit. | ✅ |
| Rx scan | Photographed a medication label, reviewed the extracted details and imported the medication into the list. | ✅ |
| AI meals | Photographed a meal and viewed the AI-generated nutrient estimates. | ✅ |
| Dose alerts | Scheduled a dose and received a local notification at the specified time. | ✅ |
| Locked or closed | Received a medication reminder with the app closed or the screen locked. | ✅ |
| Sharing | Verified that one account could view health records shared by a second account. | ✅ |
| PDF export | Exported a health report as a PDF from the app. | ✅ |

These checks confirm that the workflows completed under the tested conditions. Measuring recognition accuracy and nutrition estimation error requires separate evaluation.

**Further validation planned** · Long-term sync reliability, blood pressure pairing across rapid measurements and consistency after devices reconnect following offline changes.

## Technology stack

| Layer | Technologies |
| --- | --- |
| iOS app | Flutter and Dart for the interface and app logic, Swift for the iOS widget |
| Health and reminders | Apple HealthKit and local notifications |
| Backend | Firebase Cloud Functions in JavaScript on Node.js |
| Data and access | Cloud Firestore, Firebase Authentication and Firestore Security Rules |
| AI integration | OpenAI API, GPT-4o, JSON Schema and Dart field validation |
| Evaluation tools | Python scripts for offline evaluation and iOS compatibility checks |

<details>
<summary>Development environment and tooling</summary>

I used **Visual Studio Code** for Flutter and Dart development and **Xcode** to configure and build the iOS app on macOS.

| Workflow | Tools |
| --- | --- |
| Version control | Git and GitHub |
| Backend deployment | Firebase CLI |
| Automated tests | Flutter Test, Node.js test runner and Firestore Emulator |
| Continuous integration | GitHub Actions · Ubuntu · macOS 26 |

</details>

## Privacy and data handling

HealthPal sends AI requests to OpenAI through the gateway by default. Only debug builds can connect directly to OpenAI, and only when `AI_GATEWAY_URL` is explicitly set to an empty string and a development key is supplied via `OPENAI_API_KEY`. Release builds ignore the client-side key.

A medication label may contain identifiers. Depending on the task, the health analysis prompt can include a profile name, medical history, medication logs, meals and measurements.

Use synthetic data for demos and remove identifiers from images before submission. Removing the profile name from prompts and automatically masking labels remain open work. AI output requires review and is not a diagnosis.

### Privacy roadmap

- Omit profile names from health analysis requests.
- Mask identifiers on the device and let users inspect the image before sending it.
- Add regression tests with synthetic names and labels to check outgoing requests for identifiers.

## Getting started

Use macOS with Xcode and Python 3. Start with an unsigned device build. The simulator has separate architecture constraints.

<details>
<summary>Tool versions verified in run #27</summary>

| Tool | Version |
| --- | --- |
| Flutter / Xcode | 3.41.9 / 26.6 |
| Ruby / JSON gem | 3.4.2 / 2.9.1 |
| CocoaPods / Xcodeproj | 1.16.2 / 1.28.1 |
| Node.js / Java / Firebase CLI | 22 / 21 / 15.1.0 |

Check the gems loaded by the [CI launcher](.github/workflows/validate.yml). Installing a gem does not guarantee CocoaPods selects it.

</details>

### 1. Configure a development project

Use a fresh working copy and preserve existing configuration files. CI uses demo Firebase files for compilation only.

Install Flutter, Xcode, CocoaPods, the Firebase CLI and the FlutterFire CLI. Use versions compatible with `pubspec.lock` and `ios/Podfile.lock`. Enable the required services in your own Firebase project and check sign-in, HealthKit and App Groups settings.

```sh
flutterfire configure \
  --project YOUR_PROJECT_ID \
  --platforms=ios
cp .env.development.example.json \
  .env.development.json
```

Set `AI_GATEWAY_URL` in your local configuration and leave `OPENAI_API_KEY` empty. Keep secrets, signing credentials and real health data out of version control. See [gateway setup](docs/TECHNICAL_DETAILS.md#gateway-設定).

### 2. Build for the device SDK without signing

```sh
flutter pub get --enforce-lockfile
(cd ios &&
  pod install --deployment)
python3 \
  tool/check_ios_compatibility.py
flutter build ios --debug \
  --no-codesign --no-pub
git diff --exit-code -- \
  ios/Podfile.lock pubspec.lock
```

This builds `Runner.app` without installing it. If checksums differ, compare the Ruby and JSON versions before regenerating any lockfile.

### 3. Run on iPhone or check simulator support

**iPhone.** Open `ios/Runner.xcworkspace` and configure signing for Runner and the Widget, including their shared App Group. Connect a trusted device, grant the relevant permissions when prompted and use the device ID from `flutter devices`.

```sh
cfg=.env.development.json
flutter run -d YOUR_DEVICE_ID \
  --dart-define-from-file="$cfg"
```

**Simulator.** The pinned ML Kit libraries limit arm64 simulator builds. The local iOS 18.2 x86_64 build covers one configuration. CI checks Widget types against the simulator SDK. See [compatibility and destination selection](docs/TECHNICAL_DETAILS.md#ios-相容性).

## Documentation

- [Engineering notes · eleven implementation decisions](docs/engineering.md)
- [Prescription evaluation · synthetic cases and scoring](docs/prescription-evaluation.md)
- [Inventory consistency · transaction and undo](docs/medication-inventory.md)
- [Test suite](test/) · [CI workflow](.github/workflows/validate.yml)
- [Engineering case studies](docs/ENGINEERING_CASE_STUDIES.md) · [iOS build notes (Chinese)](docs/TECHNICAL_DETAILS.md#ios-build-ci)
