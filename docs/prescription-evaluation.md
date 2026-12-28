[Back to HealthPal](../README.md) · **English** · [繁體中文](prescription-evaluation.zh-TW.md)

# Offline evaluation of prescription label processing

This experiment checks whether the app preserves field values during conversion. Both sets of responses were prepared manually. The run used neither a vision model nor a medication database.

**Reading the table.** A case counts as an exact match only if every field matches the reference. A single difference disqualifies the entire case. The 350 fields comprise 15 fields for each of 18 medication entries and 5 facility fields for each of 16 prescriptions.

## Why did one correct response stop matching after processing?

A vision model can misread a label, and the app can change the meaning of a field during normalization. To isolate these sources of error, the offline evaluator scores the raw response and the normalized data separately.

**16 synthetic cases · 18 medication entries · 350 expected fields**

| Offline input | Exact matches before normalization | Exact matches after normalization |
| --- | ---: | ---: |
| Manually prepared reference responses | 16 / 16 | **15 / 16** |
| Responses with deliberate errors | 1 / 16 | 1 / 16 |

**One label had only an English medication name.** The reference supplied `englishName` and left `name` unknown. The parser copied the English value into `name`, filling a field that should have remained unknown. Comparing both stages traced the discrepancy to the app.

> Both sets of responses were prepared by hand. This offline run tested the evaluator and data conversion without calling a model. It cannot establish recognition accuracy on real prescription images.

## Field trace for case `S03`

| Field | Reference | After normalization |
| --- | --- | --- |
| `name` | `null` | `SYNTH-03` |
| `englishName` | `SYNTH-03` | `SYNTH-03` |

The reference contained 169 known and 181 unknown values. Preserving an unknown counts as a match. The 349 matches therefore include 169 known values and 180 fields that stayed unknown.

[Reference data](../test/fixtures/prescription_eval/golden.json) · [Scoring output](../test/fixtures/prescription_eval/results/oracle.json) · [Parser](../lib/models/ai/prescription_recognition.dart#L35)

**Case `S03` explains the one mismatch.** The fixture supplies only `englishName` (`SYNTH-03`) and expects `name` to stay `null`. The parser copies the English name into that field. The production prompt also permits this fallback, although the offline test never ran the prompt.

The product and the evaluator use different definitions of `name`. To preserve the source, the prompt, parser and reference data could agree to leave missing names empty and derive a separate `displayName` for the UI.

[Prompt specification](../lib/services/prescription_scan_service.dart#L82) · [Offline driver](../test/prescription_eval_driver_test.dart#L251)

## Planned comparison protocol

#### Research hypotheses

- **H1** — Database matching increases correct identification compared with the original output.
- **H2** — Allowing uncertain matches to remain unresolved reduces false matches compared with always selecting the top candidate.
- **H3** — Database assistance reduces both manual intervention and total review time per label.

A more conservative rule could shift work to users. The planned study tests H2 separately by changing only the decision rule within the database group.

1. **Freeze the inputs.** Use new, de-identified images with human-verified product IDs. Keep test labels out of prompt development. Cache one response per image and record model, prompt and database versions.
2. **Score before review.** Use the same annotation rules for text and IDs. Match predictions to labeled entries one-to-one by source position, with blinded adjudication for ambiguous alignment. A unique correct product counts as correct, a different product as false, and missing or ambiguous output as unresolved. Never use the target identity to break a tie.
3. **Count extras.** For a label with three medications, two correct predictions and a duplicate of the first, score two correct, one unresolved and one extra. Report extras per 100 reference entries separately.
4. **Measure workload.** Counterbalance condition order and avoid giving one reviewer the same label twice. Record uncompleted reviews separately. Report median correction time among edited entries and median total time across all completed labels. Count a confirmation without edits only toward total review time.
5. **Compare paired outcomes.** Report counts and percentage-point changes for the same labels. Stratify by similar names and differing strengths. Keep dose, frequency and duration under manual review.

[Six metrics](../README.md#six-evaluation-metrics)

## Separate experiment on output format

Compare free-form and structured outputs using the same model version, images and prompt content. Measure JSON parsing success, omission of known values and incorrect completion of unknown fields separately. Reserve a test set that is never used for prompt tuning, including Chinese medication names and schedules with multiple doses per day.

[Scoring and reproduction steps](AI_OFFLINE_EVALUATION.md) · [Synthetic images and limitations](AI_DRY_RUN_PREPARATION.md) · [Evaluation tests](../test/prescription_eval_test.dart)
