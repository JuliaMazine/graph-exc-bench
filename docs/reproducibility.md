# Reproducibility and analysis

A subsequent independent human review of all compact-study answers and grading was
carried out; no changes were requested. The [review record](compact-exam-human-review.md)
distinguishes this review from the initial AI analysis snapshot.


The frozen experiment records task IDs, realized run order, dataset/prompt/configuration hashes, repository revision, model snapshots and settings, and environment versions. For the primary structured-text condition, freeze the exact selected canonical task records, their hashes, `data/structured/manifest.json`, renderer, interpretation legend, and prompts. Record `input_mode: structured`, the source PDF checksum/locator as provenance, and an empty attachment list. Retain the exact JSON/text delivered to the provider; a source path in the locator is not a file upload. Record both requested and actually delivered content when provider wrappers differ.

## Completed compact study release

The [compact exam paper](compact-exam-paper.md) reports completed collection, initial
AI review and analysis for 47 eligible tasks, six conditions and both tracks. The
[portable results package](results/compact-exam-v1/README.md) contains all 564 derived
score rows and the aggregate tables; it is intended to be versioned in Git. Complete
requests, responses, execution and review evidence remain in the local ignored bundle
`results/full-exam-compact-v1/`. A clone includes aggregate reproduction material,
not the complete evidence required for mathematical adjudication.

```bash
python3 scripts/verify_compact_results.py
```

The standard-library verifier checks package hashes, denominators and score aggregates,
and reproduces the six paired task-cluster bootstrap intervals from the exported
response scores (20,000 draws, seed 20261127). It never executes submitted code or
claims to verify the underlying mathematical judgments. Those judgments remain
the original unblinded AI assessments, subsequently reviewed by an independent human. Two coloring tasks
have conditional grades; the package also reports a 45-task sensitivity analysis.
See the [human review record](compact-exam-human-review.md) for outstanding decisions
and the versioned amendment procedure.

The collection manifest records revision `9233d737c7c0b7075518f47fbf979c0632695373`
and the original frozen file hashes. In particular, the compact protocol and evaluation
document are preserved unchanged, including their historical preparation-time wording.
Current implementation and results are described in the paper. Do not reinterpret
historical source hashes as hashes of later documentation. The configuration's planned
subquestion outcome is reported as mean task-normalized rubric credit; criteria are
not standardized subquestions. No monetary cost estimate or human agreement statistic
was established.

## Run artifacts

Artifacts for each scheduled unit are stored under `results/<experiment>/<run_id>/`:

```text
metadata.json       # identifiers, settings, timing, usage, and deviations
request.json        # actual provider request, excluding credentials
response.json       # original provider response
response.txt        # original visible response
attempts/           # linked provider retries
submitted/          # extracted source and extraction notes
execution/          # environment, inputs, outputs, limits, and exit status
assessment.json     # post-hoc review status, verdict, evidence, reviewer, and uncertainty
review_notes/       # dated task checks, optional references, and revisions
```

Derived artifacts remain separate from original responses. Requested and observed model settings are recorded where available. Retries retain the scheduled unit ID and do not count as additional repetitions. Run directories are Git-ignored; release subsets are added explicitly.

## Analysis plan

Analysis includes scheduled counts, collection success, strict success, subquestion accuracy, explanation distributions, compliance, execution failures, latency, token usage, and measured cost by model and condition. Task-level results and family-level denominators accompany aggregate results. Review coverage (pending, reviewed, unresolved) and units with determined success are reported by condition. During incomplete review, verified successes / scheduled units is labeled as a lower bound, with success among units with determined outcomes reported separately. Unknown outcomes are excluded from success-rate estimation rather than coded as failures.

Conditions are paired by model, task, and repetition. Repetitions are averaged within task before aggregation. Paired success-rate differences are estimated with cluster bootstrap intervals, clustering by task or shared graph/template family as appropriate. The bootstrap seed and resampling procedure are recorded; limited cluster counts constrain uncertainty estimates.

Pilot/calibration/main, fixed-instance/generalization, structured-text/prose-text/PDF/image, and tool-disabled/tool-enabled results are analyzed separately. The eligible structured pool currently contains 47 tasks; exclude `g2025-e1-v2-q3` before scheduling. Freeze chosen subsets rather than assuming that all eligible tasks are main-test tasks. Source-document and graph/template-family overlap is audited and disclosed. Reports include exclusions, missingness, retries, pre-adjudication grader agreement where available, and protocol deviations. Model-assisted grading, if used, requires validation against human assessments.

## Limitations

The exam collection is a small selected sample. Shared task families, Russian language, transcription errors, curator-supplied graph representations, possible training contamination, algorithm-specific instructions, hidden compute differences, and grader judgments limit interpretation. Post-hoc assessment may be affected by anchoring on agent answers. Independent checks and unresolved claims are documented. Assessment is described as manual post-hoc review; any independent or blinded review is reported separately where performed. All current transcription checks are AI-source checks with independent review pending. The primary condition does not measure diagram perception, and explicit edge lists or room graphs can simplify modeling. Its results cannot establish equivalence on the original visual exercises. Confirmed transcription defects are reported as dataset defects, with original runs retained and any corrected reruns separately versioned. Explanation scores do not establish causal faithfulness.

`templates/report.md` provides the course report structure. Project software is licensed under [MIT](../LICENSE), and original research materials under [CC BY 4.0](../LICENSE-CC-BY-4.0). [LICENSING.md](../LICENSING.md) defines their scope and exclusions. Redistribution of source exercises and other third-party materials still requires an applicable permission or legal basis.
