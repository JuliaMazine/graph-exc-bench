# Compact exam study: human review record

## Completed independent human review

A subsequent independent human review of **all collected answers and all grading
decisions** was carried out. The reviewer found everything acceptable. This covers the release's
563 collected answers and 564 scheduled grading decisions. No changes were requested.
The review scope is recorded in the
[review attestation](results/compact-exam-v1/human-review-attestation.json).

The initial unblinded AI judgments and statistics remain unchanged as the original
analysis snapshot. No inter-rater agreement is inferred. The review supplies no
specific resolution of the two coloring-task interpretation questions; their conditional
flags and sensitivity analysis remain. Source/translation verification is not separately
asserted by this answer-and-grading review.

## Original handoff and initial review status

Independent human review was pending when the initial AI analysis snapshot was created.
That snapshot is retained as historical provenance; the subsequent independent human
review of all answers and grading is complete. The [paper](compact-exam-paper.md)
and [results package](results/compact-exam-v1/README.md) describe the current findings.

## Material available

The Git-visible package contains 564 response-level score/metadata rows, 47 task-level
summaries, condition and paired-comparison tables, full derived statistics, collection
hashes and the double-check scope. It does not contain complete model answers.

For adjudication, obtain the retained local bundle `results/full-exam-compact-v1/`.
Within `review-20261126/`, `human-review/` contains 47 task packets; `index.json` maps
units to original runs; `decisions/` contains 564 judgments; `references/` holds task
checks; `double-check/` holds second-pass evidence and preserved prior decisions.
Original run directories retain responses, request/settings metadata, submitted source,
execution records and original assessments. The `analysis-20261127/` directory contains
the original analysis and export script. Its local script uses the collection checkout;
the portable verifier described below has no dependency on that checkout.

The review folder date identifies the start of review. A retained date correction
records that the last 96 judgments were completed on November 27. Review and
mathematical double-checks were complete on 2026-11-27; original evidence was preserved.

## Original handoff priorities

| Issue | Affected material | What the human reviewer should determine |
| --- | --- | --- |
| Greedy coloring interpretation | `g2024-e2-v3-q1`, `g2025-e2-v3-q2`: 24 units | Does the course require exactly five nonempty color classes or at most five? What independent-set selection convention is required? Current conditional grades assume exactly five and permit arbitrary maximal choices where no stricter rule is specified. |
| Strict proof requirement | SOL medium no-code and SOL checklist code on `g2025-e2-v1-q1` | Verify the matching value 8 and the false written residual-component certificates; adjudicate their impact under the all-required-claims rubric. |
| Written/program contradiction | SOL medium code on `g2024-e2-v4-q2` | Verify the program's matching size 10 against the written maximum 8 and false certificate. |
| Missing final answer | SOL medium no-code on `g2025-e1-v1-q3` | Confirm the final response lacks the requested conclusions. |
| Source and translation fidelity | All 47 eligible inputs; floor-plan exclusion `g2025-e1-v2-q3` | Check representations against source exercises, English wording and required algorithms. Do not silently add the excluded task to this frozen run. |
| Collection failure | Qwen base no-code on `g2025-e2-v2-q3` | Confirm missing final response, length termination and retained metadata error; preserve the scheduled denominator. |
| Compliance versus mathematics | Four math-correct Qwen strict failures; code responses not run | Confirm fixed submission rules were applied uniformly and independently of model identity. |

This table preserves the original handoff priorities. The completed answer-and-grading
review covers all collected answers and grading decisions, as described above.
Course-specific coloring conventions and source/translation verification retain their
separate status.
The paper's 45-task sensitivity results already show the effect of omitting both
coloring tasks without changing the original benchmark evidence.

## Recording and publishing adjudication

1. Retain initial AI judgments and original requests, responses, code and output.
2. Record actual reviewer identity/type, date, tasks/units checked, evidence consulted,
   confirmed outcomes, amendments and unresolved issues. Keep AI and human decisions
   distinguishable. Prior pilot acceptance does not count as review of this run.
3. For each changed grade, preserve the previous record/hash and explain the mathematical
   or rubric reason. Apply interpretation changes to every affected condition and track.
4. If an input is defective, quarantine affected comparisons and version any corrected
   input or rerun separately. Do not recast a data defect as a model failure.
5. Recompute all tables and paired intervals from the adjudicated version. Publish a
   dated amendment identifying changed counts and conclusions; update provenance and
   hashes. The current verification script intentionally expects this AI-reviewed
   version and must be versioned with any human-reviewed replacement.

No reviewer name, credentials, sign-off or agreement statistic should be filled in
before the corresponding review is actually performed. Agreement should be computed
from independent pre-adjudication ratings if such ratings are collected.

## Verification available now

```bash
python3 scripts/verify_compact_results.py
```

This reads the portable derived scores, verifies package hashes, checks coverage and
aggregates, and reproduces the six task-cluster bootstrap intervals. It neither runs
model code nor establishes that the mathematical judgments are correct.
