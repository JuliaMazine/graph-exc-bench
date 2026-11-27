# Compact study on the full exam benchmark

This is the active plan for the next collection. It replaces the planned eleven-condition,
two-repetition sweep with six conditions and one repetition. The larger configuration,
runner, protocol, commit 7392a3d and frozen preparation bundle remain unchanged.
No generation is started by this adjustment.

## Design

All 48 supplied exam tasks remain the target. Every condition uses both code and
no-code tracks. All tasks, including the six pilot tasks, receive fresh responses;
pilot answers are not reused or pooled. English statement translations and structured
objects are the same as in the larger prepared study.

| Condition | Prompt | Thinking / reasoning | Output limit | Temperature |
| --- | --- | --- | --- | --- |
| qwen_base | Plain English | thinking on | 16,384 | 0.6 |
| qwen_check | English + checklist | thinking on | 16,384 | 0.6 |
| qwen_direct | Plain English | thinking off | 16,384 | 0.6 |
| sol_base | Plain English | high | CLI cap not enforced | provider controlled |
| sol_medium | Plain English | medium | CLI cap not enforced | provider controlled |
| sol_check | English + checklist | high | CLI cap not enforced | provider controlled |

Qwen uses the pinned qwen3:14b Q4_K_M model, 32,768 context, top_p 0.95, top_k 20,
and installed repeat_penalty 1. Its single prospective seed is 20261127, shared across
conditions. The output cap counts thinking plus final output together. SOL requests
gpt-6.1-sol with the declared reasoning effort. Its actual snapshot is not attested
by the CLI, and its generation seed and output cap are not controlled.

Six conditions × 48 tasks × two tracks × one repetition = **576 target responses**.
With 47 currently eligible tasks, **564 responses are prepared**, 94 per condition.
The remaining **12 responses** concern g2025-e1-v2-q3, whose building-plan door data
remain unresolved. They stay visibly blocked. Resolving the transcription requires a
new versioned preparation; no frozen graph is silently edited. Launch requires all
tasks ready by default, or an explicit --allow-partial for the eligible-only subset.

## What remains measurable

The six primary paired contrasts are:

1. Qwen checklist versus plain prompt, with thinking and budget fixed.
2. SOL checklist versus plain prompt, with high reasoning fixed.
3. Qwen thinking on versus off, with plain prompt and budget fixed.
4. SOL high versus medium reasoning, with plain prompt fixed.
5. SOL versus Qwen with plain prompts.
6. SOL versus Qwen with checklist prompts.

Code/no-code differences are also reported for every condition. This changes both
the requested solution form and its assessment requirements, so it is a track effect.
No temperature sweep, output-budget sweep or checklist-by-budget interaction is
collected. With one repetition, there is no estimate of within-setting generation
variability or repetition agreement. Do not import the larger study's planned analyses
or repeated observations into the compact results.

Strict success is primary: all requested answers, valid proof/construction, track and
language compliance, and correct observed output for code. Also report mathematical
correctness, correct subquestions, explanation scores, failures, truncation, runtime,
tokens, task-family errors and answer/output disagreements. Apply docs/evaluation.md
uniformly. Record required algorithms, initial states, traces and completeness evidence.
Pending or unresolved judgments remain unknown; scheduled missing required answers fail.

Pair by task and track, average the two tracks within task for primary benchmark
aggregation, and report coverage explicitly. Use task-level paired uncertainty and
show source-document/family sensitivity. Shared controls and two tracks are correlated.
If significance tests are used, Holm-adjust across the six named primary contrasts.
Cross-model compute is unequal; the comparisons concern these tested systems and settings.

## Time and unattended collection

Pilot-median extrapolation is about **9.8 hours for generation** on all 48 tasks.
Budget **10–16 hours**, potentially longer for harder tasks, backend limits or GPU
contention. Grading and analysis are additional. The 47-task subset saves only about
2% of generation time. The substantial reduction comes from fewer conditions and
one repetition, not from dropping exam tasks.

The compact runner retains the larger runner's collection safeguards: fresh sessions,
tools and feedback disabled, one generation attempt per unit, 30-minute response timeout,
no global 24-hour limit, exact frozen prompts/settings, a process lock, and preservation
of every started run on restart. Ordinary response failures do not stop later units.
Pre-generation infrastructure failures defer the affected backend and return a failure
status so a restartable service can resume untouched units. STOP stops between responses.
No collection process executes submitted code. Subsequent code assessment uses the same
verified isolated CPU sandbox and resource limits as the pilot.

Qwen preflight checks the pinned model, requested context, full GPU placement and server
ownership. SOL preflight checks the CLI and login. Those live checks and the restartable
service setup still belong to the launch step; neither is performed by preparation.
The machine must stay awake. A successful preparation test is not a live backend test.

## Review provenance

The statement translations are AI checked and attributed accordingly. Existing expert
verification covers the previous pilot judgments, not the new translations or future
compact-run judgments. Source and translation issues remain explicit. Full-exam
task-specific reference checks and final grading are still to be completed after collection.

## Preparation and launch commands

```bash
python3 scripts/compact_exam.py prepare
python3 scripts/compact_exam.py verify
python3 scripts/compact_exam.py status
```

The new bundle is results/full-exam-compact-v1. The following commands generate
responses and are not executed during preparation:

```bash
python3 scripts/compact_exam.py run
# Explicit collection of the 47 eligible tasks if the floor plan remains blocked:
python3 scripts/compact_exam.py run --allow-partial
```

Use --provider qwen or --provider sol to select a backend and --limit N to limit new
attempts. Use the compact runner and compact bundle together; the larger v1 remains
available unchanged if a later study needs the full sweep.
