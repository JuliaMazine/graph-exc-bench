# Compact exam study: frozen results, 2026-11-27

**Collection, initial AI analysis and subsequent independent human review complete.**
An independent human review of all answers and grading was carried out; no changes were requested.
See the [review attestation](human-review-attestation.json). The original exports below retain
their initial AI-review provenance and pending status at the time of analysis.
The judgments are unblinded AI judgments. Twenty-four units on two coloring tasks
remain conditional on the documented interpretation; the 45-task sensitivity is
reported alongside the 47-task result. Read the [paper](../../compact-exam-paper.md)
and [review record](../../compact-exam-human-review.md) before using the numbers.

The package contains derived results for all 564 scheduled units of
`full-exam-compact-v1`. The one collection failure remains in the denominator.
All six conditions have 94 units (47 tasks × two tracks × one repetition).

| Artifact | Purpose |
| --- | --- |
| [condition-summary.csv](condition-summary.csv) | Six settings, strict/math success, track counts, partial credit, explanation, medians and interpretation sensitivity |
| [paired-contrasts.csv](paired-contrasts.csv) | Six prespecified paired contrasts, gains/losses and task bootstrap intervals |
| [response-metrics.csv](response-metrics.csv) | All 564 derived score/metadata rows; no response text |
| [per-task.csv](per-task.csv) | 47 task-level results with family, development exposure and interpretation flags |
| [by-family.csv](by-family.csv) | Exploratory family counts and denominators |
| [by-source.csv](by-source.csv) | Source-paper counts and denominators |
| [analysis.json](analysis.json) | Definitions, full aggregates, sensitivity analyses and SHA-256 fingerprints for the underlying review inputs |
| [review-audit.json](review-audit.json) | Mathematical double-check scope, one label amendment and remaining flags |
| [collection-manifest.json](collection-manifest.json) | Original collection revision and frozen source/preparation hashes |
| [environment.json](environment.json) | Retained serving evidence, GPU and context; unavailable fields explicit |
| [human-review-attestation.json](human-review-attestation.json) | Completed subsequent independent human review: scope and provenance |
| [artifact-sha256.json](artifact-sha256.json) | SHA-256 checksums of the JSON/CSV exports in this package, excluding this checksum file |

The exports are copied from the completed local review's `analysis-20261127/`, plus
its double-check report and retained collection evidence. The original collection
revision is `9233d737c7c0b7075518f47fbf979c0632695373`.
The current analysis snapshot includes the second-pass verdict-label correction;
it changed neither mathematical correctness nor strict success.

Run the standard-library verifier from the repository root:

```bash
python3 scripts/verify_compact_results.py
```

It verifies hashes and reproduces primary statistics from the exported response-level
scores, including 20,000 paired task-cluster bootstrap draws with seed 20261127.
It also checks condition/track/family/source and sensitivity aggregates. It does not
validate the AI mathematics, independently review raw answers, or regenerate responses.

The complete raw bundle remains local and Git-ignored at
`results/full-exam-compact-v1/`, with references, decisions, human-review packets and
revision evidence under `review-20261126/`. A clone can reproduce aggregate statistics
from this package but requires that raw bundle for response-level adjudication.
The collection manifest describes the collection-time files; later documentation
edits do not rewrite the recorded preparation hashes. Original project results tables and research contributions are licensed under
[CC BY 4.0](../../../LICENSE-CC-BY-4.0); see [licensing scope](../../../LICENSING.md).
Neither this package nor the completed answer-and-grading review resolves third-party
source redistribution rights.
