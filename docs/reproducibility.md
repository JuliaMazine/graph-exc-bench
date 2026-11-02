# Reproducibility and analysis

The frozen experiment records task IDs, realized run order, dataset/prompt/configuration hashes, repository revision, model snapshots and settings, and environment versions. PDF input records include the source checksum, target locator, actual uploaded file IDs, and provider document-processing details.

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

Pilot/main, fixed-instance/generalization, PDF/text, and tool-disabled/tool-enabled results are analyzed separately. Reports include exclusions, missingness, retries, pre-adjudication grader agreement where available, and protocol deviations. Model-assisted grading, if used, requires validation against human assessments.

## Limitations

The exam collection is a small selected sample. Shared task families, Russian language, diagram perception, possible training contamination, algorithm-specific instructions, hidden compute differences, and grader judgments limit interpretation. Post-hoc assessment may be affected by anchoring on agent answers. Independent checks and unresolved claims are documented. Assessment is described as manual post-hoc review; any independent or blinded review is reported separately where performed. Explanation scores do not establish causal faithfulness.

`templates/report.md` provides the course report structure. Release artifacts require resolved source attribution, redistribution permissions, and repository licensing.
