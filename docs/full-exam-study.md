# Full exam settings study

This study uses the entire supplied benchmark: 48 exercises from four exam documents.
The six pilot tasks remain part of the benchmark and receive fresh prospective responses.
Pilot responses are retained separately, never pooled into the new main results. No new
or held-out task collection is required for this study.

## Matrix

Each condition receives every eligible task, code/no-code tracks, and two repetitions.

| Condition | Prompt | Thinking / reasoning | Output limit | Temperature |
| --- | --- | --- | --- | --- |
| qwen_base | English | on | 16,384 | 0.6 |
| qwen_check | English + checklist | on | 16,384 | 0.6 |
| qwen_direct | English | off | 16,384 | 0.6 |
| qwen_8k | English | on | 8,192 | 0.6 |
| qwen_24k | English | on | 24,576 | 0.6 |
| qwen_temp02 | English | on | 16,384 | 0.2 |
| qwen_temp10 | English | on | 16,384 | 1.0 |
| sol_base | English | high | CLI cap not enforced | provider controlled |
| sol_check | English + checklist | high | CLI cap not enforced | provider controlled |
| sol_medium | English | medium | CLI cap not enforced | provider controlled |
| qwen_check24k | English + checklist | on | 24,576 | 0.6 |

All Qwen conditions use qwen3:14b Q4_K_M, the pilot's full pinned digest,
32,768 context, top_p 0.95, top_k 20, and installed repeat_penalty 1.
Generation budgets include thinking and final output together. Seeds 20261125 and
20261126 are paired across Qwen conditions. SOL requests gpt-6.1-sol; the CLI records
the requested model without attesting its actual snapshot. No cross-model seed or
equal-compute equivalence is claimed. Code/no-code tracks use the same instances.

The baseline is shared across contrasts, avoiding duplicate control generations.
Each nonbaseline Qwen arm changes exactly one declared factor. The checklist is tested
at 16k prospectively; the pilot's best checklist result was at 24k. These are distinct
settings, and the pilot result is not assumed to transfer.

Eleven conditions mean 2,112 scheduled responses for 48 tasks. The current 47 eligible
tasks provide 2,068 prepared responses (1,504 Qwen, 564 SOL). The remaining 44 responses
are blocked, not silently excluded from the benchmark. The unresolved task is
g2025-e1-v2-q3: tiny door gaps and repeated doors in the building plan need source
verification. English translation of its statement does not resolve its visual data.
Full collection refuses to start while this is blocked unless --allow-partial is explicit.
After resolving it, prepare a newly versioned bundle rather than modifying frozen data.

## Additional settings selected by the user

SOL medium versus high uses the identical plain English prompt. Qwen checklist at
24k completes the 2 by 2 plain/checklist and 16k/24k design. Estimate the interaction
as (check24 - plain24) - (check16 - plain16); a positive value means the checklist
benefits more from the longer budget. These two additions contribute 384 responses
for the full 48-task target and are included in the frozen matrix.

## Inputs, collection and recovery

Only task statement, instance objects, common legend, source locator and track rules
are delivered. English replaces the Russian statement and legend while retaining all
object labels, numerical data, graphs, tables, marked vertices and initial matchings.
Translations are attributed to AI checking; prior expert grading acceptance does not
validate new translations, source transcriptions or future grades. Provider pairs share
identical rendered requests, including the actual system instruction file used by SOL.

Order is randomized in task/repetition blocks, tracks within blocks, then conditions.
Every generation uses a fresh session. No tools, feedback, correction, best-answer
selection or retries of started submissions. One attempt per response, 30-minute
timeout, no 24-hour stopping limit. Failures do not stop later responses. Existing
run directories, including interrupted ones, are never resampled. Infrastructure
errors before generation are logged and deferred for a later invocation. The affected
backend is skipped for the rest of that invocation and the worker exits unsuccessfully
so a Restart=on-failure service can retry it without replaying started submissions. Integrity
changes stop collection. A root lock prevents duplicate workers; STOP stops between
responses. Collection never executes submitted programs.

The Qwen collector verifies the pinned model, context, full GPU placement and compute
ownership before generation. It waits for foreign jobs and never kills them. GPU and
token telemetry are retained. SOL preflight checks the CLI and existing login.
Preparation performs no model, GPU, login or network calls.

Rough planning allowance: around 45–70 hours serially based on the small pilot;
diagram-heavy tasks may take longer. This is an estimate, not a wall-time limit or
provider quota guarantee. Record actual durations; equal token counts are not equal compute.

## Assessment and analysis

Use docs/evaluation.md. Grade final answers, all subquestions, proofs, explicit
constructions, completeness/optimality and prescribed algorithms or traces. Code
must compute rather than print canned answers. Extract exactly one Python block and
execute unchanged in the existing sandbox: standard library, no network, unprivileged
UID, read-only root/source, 512 MiB, one CPU, 10 CPU seconds, 15-second wall limit,
32 processes and 1 MiB output. Recheck isolation probes before executing new programs.
Keep claimed answers, actual stdout, mathematical correctness and strict success separate.
Resource/runtime failures do not automatically establish mathematical incorrectness.

Strict success is primary. Also report partial credit, explanation quality, collection
failures, truncation, execution outcomes, latency and token usage. Pending/unresolved
grading is unknown; completed but missing or truncated required answers fail scheduled
success. Report task coverage explicitly, including the blocked 48th task.

The 11 primary simple contrasts and the checklist-by-budget interaction are listed in config. Compare paired task/track/repetition outcomes;
average within task before benchmark aggregation. Show task-level uncertainty and
document/family sensitivity; four source documents are too few for strong document-level
inference. Shared baselines and repetitions are correlated. If significance tests are
used, apply the declared multiplicity correction. Code/no-code comparisons also change
the response requirement and evaluation, so interpret them as track effects.

Additional analyses require no new calls: repetition agreement, partial-credit patterns,
task-family/algorithm failures, answer-output disagreements, math-to-strict gaps, and
descriptive correctness versus latency/token plots. These plots are not equal-compute
or causal claims. Classify tasks using existing metadata and disclose prior pilot exposure.

Full-exam references and grades are not yet complete. Code generation and mathematical
review remain separate stages. Prior pilot expert verification does not apply to them.

## Commands

```bash
python3 scripts/full_exam.py prepare
python3 scripts/full_exam.py verify
python3 scripts/full_exam.py status
```

The following collects responses and is intentionally not run during preparation:

```bash
python3 scripts/full_exam.py run
# Explicit eligible-only collection if the floor plan remains unresolved:
python3 scripts/full_exam.py run --allow-partial
```

Use --provider qwen or --provider sol to collect one backend, and --limit N to bound
new attempts. Use systemd with Restart=on-failure for unattended recovery; deferred
infrastructure errors return a failure status for automatic service restart or manual
resumption using the same command. A live
backend preflight and service launch belong to the subsequent collection step.

Reasoning-effort parameter reference: https://developers.openai.com/api/docs/guides/reasoning
