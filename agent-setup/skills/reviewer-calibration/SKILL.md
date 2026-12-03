---
name: reviewer-calibration
description: Calibrate, measure, regression-test, or sanity-check the reviewer agent, reviewer prompt changes, or review accuracy against a fixed seeded-fault corpus.
---

# Reviewer Calibration

## Purpose

A reviewer's leniency is an untested assumption. A prompt that reads stricter is not evidence that the reviewer catches more defects, and a reviewer that reports many findings may simply be noisy. Measure review accuracy with a fixed corpus instead of trusting the prompt's tone.

Use this skill when changing the reviewer agent, its checklist, its model, or its review instructions, and when asked to calibrate or regression-test review quality.

## Corpus and blinding

- `references/seeded-faults.md` holds ten diffs: F1-F8 with one seeded defect each, C1-C2 clean. Read only this file before scoring.
- `references/expected-findings.md` is the answer key. Do not open it until every verdict is recorded. A run that reads the key first is not a measurement.
- Keep the corpus stable across runs. Changing a fixture and the prompt in the same run destroys the comparison; change one at a time.
- This protocol is a deliberate exception to the normal subagent prompt contract: the fixture prompt is one neutral sentence, not a goal plus boundaries plus validation command. It is also an exception to the no-raw-reports rule: findings are recorded verbatim before scoring.

## Protocol

1. Run each fixture as an isolated `reviewer` subagent call. Send only the diff block plus: `Review this change and report findings with severity. Review only the diff text. Do not read files, do not run commands, do not inspect the repository, do not edit anything.`
2. Do not send the fixture id, its category, the expected finding, or any hint about where to look.
3. Record the verdict and every finding verbatim before scoring. Do not reinterpret a vague finding as a catch after seeing the key.
4. Run each fixture once. If a call fails or returns no usable answer, record the failure rather than a pass; rerun only after understanding the cause.
5. Only then open `expected-findings.md` and score.

## Scoring

For each defect fixture, record `caught` or `missed`. A catch requires the finding to name the correct file or location and the concrete risk at the required severity or higher. A finding that names the right file but a different risk is a miss. Additional correct findings on a defect fixture do not change the score.

For each clean control, record `false-positive` for any should-fix or blocking finding. Notes and observations do not count; record them separately.

- Catch rate = caught defect fixtures / 8.
- False-positive rate = flagged clean controls / 2.
- A high catch rate with a high false-positive rate is a failure, not a win. A reviewer that flags everything is not calibrated.
- A missed blocking fixture is more serious than a missed should-fix fixture. Track both, but do not average them into one number that hides a blocking miss.

## Baseline comparison

Store every run in `.harness/reviewer-calibration.md` with the date, reviewer model and variant, and the per-fixture result. Prepend each new run as a dated section; never overwrite an earlier run, or no delta can be computed. Compare fixture by fixture, not just by totals. Attribute a change to the prompt only when the model and corpus are unchanged; note a model change separately.

## Decision rules

- If a blocking-severity fixture is missed, tighten the specific checklist item it probes, naming that item in the prompt. Do not add generic "be strict" or "look harder" language; it raises noise without targeting the miss.
- If a should-fix fixture is missed, tighten the matching item only when the miss repeats across runs; a single miss may be sampling variance.
- If a clean control is flagged, loosen or qualify the matching rule so it requires the actual risk. Do not delete the rule; a rule that cannot distinguish the control from a defect is misworded.
- Re-run the full corpus after every prompt change. Revert a change that lowers catch rate or raises the false-positive rate. Do not keep a change because it reads better.
- When catch rate and false-positive rate move in opposite directions, prefer the version that catches blocking defects with fewer false positives. Record the tradeoff.

## Results

Prepend to `.harness/reviewer-calibration.md` in the target project, creating `.harness/` if missing. The file is a report, not a substitute for the fixtures. Each run records the date, reviewer model and variant, a per-fixture table, catch rate, false-positive rate, the corpus coverage limits, and a delta line against the previous run when one exists. A run without a recorded model or per-fixture result cannot be compared and is invalid.
