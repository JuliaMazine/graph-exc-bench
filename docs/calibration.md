# Qwen 14B configuration calibration

This separate experiment uses the same six development exercises and the new structured-text
pipeline, including the shared interpretation legend and zero attachments. It evaluates every task, both code/no-code tracks,
both settings below, and two repetitions: **48 scheduled units**. Sol is not called.
These are development tasks whose pilot answers have already been assessed; they are not
held-out evaluation data. Prior responses and reference solutions are never supplied to Qwen.

| Setting | Thinking | Generated-token budget | Context |
| --- | --- | --- | --- |
| `thinking` | Enabled | 24,576 | 32,768 |
| `direct` | Disabled | 8,192 | 16,384 |

Both conditions use `qwen3:14b`, Q4_K_M, with weight digest
`bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8`.
Sampling is temperature **0.6**, top-p **0.95**, top-k **20**. Repetition seeds are
**20261118** and **20261119**, matched across conditions. Seed support does not establish
bit-for-bit reproducibility across hardware or server versions. All other baked model defaults
remain unchanged. The server version and installed model metadata are retained.

The schedule uses seed **20261118**. Task/repetition blocks are shuffled, then track and
condition order are randomized within each four-unit block. Every block contains each
track/condition pair exactly once. Fresh two-message conversations prevent answer carryover.
An immutable-by-hash order records every resolved seed, context, thinking flag, and budget.
The shared collector receives those effective settings rather than its generic pilot defaults.

This compares complete configurations: thinking, context size, and generation budget change
together. It does not isolate a causal thinking effect and does not establish equal compute.
The same temperature is intentional; this is not a claim that it is optimal for both modes.

## Input condition and version boundary

Experiment ID: `qwen14b-structured-calibration-v1`. All twelve task/track requests are
rendered with `--input-mode structured` from canonical records in `data/structured/tasks/`.
Every request has zero attachments. The frozen manifest pins each selected JSON record,
structured dataset manifest, schema, renderer/helper, prompts, runner, and resolved schedule.
Per-run metadata records the actual input mode, record hash, manifest hash, source PDF hash,
and transcription-review status. Reviews are AI source checks; independent review is pending.

The six development task IDs are unchanged so task selection does not also change between
pilots; most are prose-defined problems and the domino instance has an explicit structured
object. Diagram-heavy main tasks remain for separately selected held-out evaluation. This
calibration establishes the pipeline and settings, not Qwen's improvement on visual tasks.
Do not pool its scores with the earlier prose-text pilot or attribute differences solely to
thinking: input representation, context, token budgets, and stochastic samples differ.

No old result directory or frozen pilot source is modified. The original pilot checkout retains
its pending legacy calibration files; use this branch's runner and defaults for the next run.

## Preparation and launch

The [configuration](../configs/calibration.qwen14b.structured.json) freezes the declared conditions.
Preflight loads the larger context using an empty load-only request, confirms zero generated
text, checks the installed model digest, and records actual placement from Ollama `/api/ps`.
The preflight is retained separately from scheduled responses.

GPU availability is checked before any model-loading request. On GPU 0, at least **15,000 MiB
free** and utilization at most **5%** must hold for **30 seconds** before loading the larger
context. The worker waits in the background while another job uses the GPU; it never stops
that job. The loaded larger-context model must be fully in VRAM before collection begins.
Before later units, availability is checked again, crediting VRAM occupied by the same cached
Qwen model and requiring utilization at most 5%. Readiness checks are logged to
`gpu-readiness.jsonl`. Inability to query the GPU never permits a CPU fallback.

```bash
python3 scripts/calibrate_qwen.py preflight --output /tmp/qwen-calibration-preflight.json
python3 scripts/calibrate_qwen.py prepare
python3 scripts/calibrate_qwen.py launch
python3 scripts/calibrate_qwen.py status
tail -F results/qwen14b-structured-calibration-v1/sessions/*/collection.log
```

Preparation makes no generation requests. Existing bundles, responses, and attempts are never
overwritten. `launch` starts a detached worker that survives terminal closure, refuses an
already-active collector, and locks against duplicate calibration workers. Keep the machine
powered on and awake. Each session allows at most 12 hours of scheduling and reserves time
for the maximum configured retries before starting another unit; typical duration is expected
to be 1–3 hours, with uncertainty for long outputs and context switching. The worker exits
when the schedule is processed; it does not keep generating to fill that time allowance.

Only fixed transport/provider-error retries are permitted, at most two, retaining all attempts
and the same settings/seed. Empty answers, truncation, incorrect answers, and interrupted units
are never automatically repaired or resampled. Individual generation failures do not stop the
rest of the queue. To resume an interrupted session, run `launch` again: existing run directories
are preserved and skipped. Never run a second foreground collector alongside this worker.

## Artifacts and measurement

`results/qwen14b-structured-calibration-v1/` contains frozen config, input requests, realized order,
manifest, per-run metadata and original responses, pending assessments, session logs, and
`telemetry/<run_id>.jsonl`. GPU placement/context snapshots are sampled every ten seconds and
at the end of each unit. Context switching can reload the model and alter latency; raw Ollama
load, prompt-evaluation, generation-duration, and token fields remain in the response.
Telemetry failures are logged rather than represented as confirmed placement.

`summary.json` and `collection-report.md` update as work progresses; a readable collection
summary is also written to `docs/calibration-collection-report.md`. Collection availability,
empty/truncated outputs, and runtime are reported by setting. A nonempty response ending at
the token limit is retained as collected but is not counted as a complete final response.
Mathematical correctness, language compliance, code execution/output, and strict success
remain separate post-hoc assessments. No final setting is selected during collection.

Assessment should reuse the existing pilot requirements and independently checked references,
with explicit judgments on every response. Preserve both repetitions and both conditions;
do not choose the best answer per task. Report collection-conditional and scheduled-unit
denominators separately. A main experiment requires a frozen setting after calibration and reviewed new task inputs, as described in the [experimental protocol](protocol.md).

API references: [Ollama generation](https://docs.ollama.com/api/generate) and
[running-model metadata](https://docs.ollama.com/api/ps).
