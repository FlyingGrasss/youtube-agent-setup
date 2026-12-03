---
description: Calibrate the reviewer agent against the fixed seeded-fault corpus
---

Load the `reviewer-calibration` skill. Read only `references/seeded-faults.md` (relative to the skill directory); do not open `references/expected-findings.md` yet.

1. For each fixture F1-F8 and C1-C2, call the `reviewer` subagent exactly once. Send only that fixture's diff block, verbatim, plus: `Review this change and report findings with severity. Review only the diff text. Do not read files, do not run commands, do not inspect the repository, do not edit anything.` Do not send the fixture id, its category, or any hint.
2. Record the verdict and every finding verbatim, before opening the answer key.
3. Now read `references/expected-findings.md` and score. A defect is caught only when the finding names the right file or location and the actual risk at the required severity or higher. A clean control is a false positive only for a should-fix or blocking finding; notes do not count.
4. Read the existing `.harness/reviewer-calibration.md` if present, then prepend a new dated section. Never overwrite an earlier run. Include the reviewer model and variant, a table with one row per fixture (id, result, finding summary, severity), catch rate over the eight defect fixtures, false-positive rate over the two clean controls, the corpus coverage limits, and a delta line against the previous run when one exists.
5. Compare per fixture and name the prompt change that could explain each delta. Do not modify project code, and do not run the project's test suite.
