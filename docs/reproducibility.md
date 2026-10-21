# Reproducibility and analysis

The frozen experiment records task IDs, realized run order, dataset/prompt/configuration hashes, repository revision, model snapshots and settings, and environment versions. For PDF input, retain the source checksum, target locator, actual uploaded file IDs, and provider document-processing details.

## Run artifacts

Store each scheduled unit under `results/<experiment>/<run_id>/`:

```text
metadata.json       # identifiers, settings, timing, usage, and deviations
request.json        # actual provider request, excluding credentials
response.json       # original provider response
response.txt        # original visible response
attempts/           # linked provider retries
submitted/          # extracted source and extraction notes
execution/          # environment, inputs, outputs, limits, and exit status
assessment.json     # rubric decisions, graders, and adjudication
```

Derived artifacts remain separate from original responses. Requested and observed model settings are recorded where available. Retries retain the scheduled unit ID and do not count as additional repetitions. Run directories are Git-ignored; release subsets are added explicitly.

## Analysis plan

Report scheduled counts, collection success, strict success, subquestion accuracy, explanation distributions, compliance, execution failures, latency, token usage, and measured cost by model and condition. Include task-level results and family-level denominators.

Pair conditions by model, task, and repetition. Average repetitions within task before aggregation. Estimate paired success-rate differences with cluster bootstrap intervals, clustering by task or shared graph/template family as appropriate. Record the bootstrap seed and resampling procedure; limited cluster counts constrain uncertainty estimates.

Pilot/main, fixed-instance/generalization, PDF/text, and tool-disabled/tool-enabled results are separate analyses. Report exclusions, missingness, retries, pre-adjudication grader agreement, and protocol deviations. Model-assisted grading, if used, requires validation against human assessments.

## Limitations

The exam collection is a small selected sample. Shared task families, Russian language, diagram perception, possible training contamination, algorithm-specific instructions, hidden compute differences, and grader judgments limit interpretation. Explanation scores do not establish causal faithfulness.

Use `templates/report.md` for the course report. Release artifacts require resolved source attribution, redistribution permissions, and repository licensing.
