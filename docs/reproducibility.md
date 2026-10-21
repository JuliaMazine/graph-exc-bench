# Reproducibility and reporting

Before collection, save a frozen config, the actual task ID lists and run order, prompt version/hashes, reviewed dataset version, PDF hashes, repository commit, model snapshot/provider/settings, and software/environment versions. Config templates and proposed budgets are not a preregistration until completed and frozen.

Use one directory per scheduled unit under `results/<experiment>/<run_id>/`:

```text
metadata.json          # copy templates/run_metadata.json and fill it
request.json           # actual request, with credential fields omitted
response.json          # exact provider response, including usage/finish reason
response.txt           # unmodified visible response
attempts/              # all provider attempts, if retries occur
submitted/             # extracted source and source-extraction notes
execution/             # environment, stdin, stdout, stderr, limits and exit status
assessment.json        # graders, criteria, scores, disagreement and adjudication
```

Never edit original responses to correct errors. Store derived interpretations separately. Record requested and actual model/settings when they differ. Failed runs retain their scheduled unit ID, with all retry attempt IDs linked; do not count retries as new repetitions.

## Analysis plan

For each model and track report scheduled units, collection success, strict success rate, subquestion accuracy, explanation-score distribution, compliance rate, code failure categories, latency, token usage, and cost only when actual pricing/usage are recorded. Provide task-level results and family breakdowns with denominators; do not report unrun tasks as zero accuracy.

Pair tracks on task and repetition and report the paired success-rate difference. Average repetitions within task before aggregating across tasks. Use paired task-cluster bootstrap confidence intervals (or family/group clusters when shared structures make tasks dependent), recording implementation, seed, and resamples. With a small number of clusters, describe uncertainty cautiously. Repetitions are not independent new tasks; do not inflate sample size by treating all repeated calls as unrelated observations.

Separate pilot and main results, fixed-instance and generalization results, text/normalized and image conditions, and tool-enabled and tool-disabled conditions. Report exclusions, missingness, retries, grader agreement (before adjudication), and every protocol deviation. Any model-based grading is auxiliary and must be identified and validated against human grading.

## Limitations and release

The tasks are a small, selected exam collection rather than a representative sample of all graph theory. Reused exercise families, Russian language, diagram perception, model training contamination, algorithm-specific instructions, unequal hidden compute, and grader judgments can affect conclusions. Explanations are observable products, not direct evidence of internal causal mechanisms.

Actual results are Git-ignored by default. Review exports for credentials and provider identifiers, confirm PDF redistribution rights, choose an original-code/documentation license, and deliberately add a sanitized release subset. An ignore rule is not an access-control boundary. Use `templates/report.md` as the eventual course-report outline.
