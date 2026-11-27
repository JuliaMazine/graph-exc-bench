# Qwen improvement exploration

Branch `experiment/qwen14b-improvements` starts from the completed structured-input comparison. The initial AI review gave Qwen thinking 2/24 and direct 1/24 strict successes, versus Sol high 24/24. This new run explores prompting on the same six development tasks; it does not provide held-out evidence or modify prior results.

## First experiment: language and verification reminder

`qwen14b-prompt-ablation-v1` schedules 72 units: six development tasks × two tracks × two repetitions × three prompt conditions.

| Condition ID | Delivery | Answer language | Additional instruction |
| --- | --- | --- | --- |
| `thinking` | Exact original Russian request | Russian | None; contemporaneous control |
| `english` | English statement and shared interpretation legend | English | None |
| `english_check` | Same English input | English | Fixed generic constraint/construction/completeness/answer-consistency reminder |

The primary comparisons are English versus the Russian control, then English-check versus English. Translation changes both task and response language, so this is a language-delivery comparison, not an isolated test of input language. Structured objects, source locators and track instructions are preserved. The English translations were checked by Codex (AI); independent validation is pending. No task-specific methods, answers, correctness feedback, or solutions are supplied. The generic reminder does not request private chain-of-thought.

All three conditions use the same digest-pinned `qwen3:14b` Q4_K_M checkpoint, thinking enabled, 32,768 context, 24,576 generated-token limit, temperature 0.6, top-p 0.95 and top-k 20. No inference setting is tuned between conditions. The installed model audit showed repeat_penalty 1 and an Ollama template that maps explicit thinking controls to /think or /no_think; the worker retains the full local model audit. The checkpoint digest and actual GPU placement are recorded. Existing Ollama 0.13.0 is recorded rather than upgraded during the experiment.

Each condition receives both repetition seeds, 20261121 and 20261122. These new seeds are paired across the new conditions; they are not the historical run's seeds. Task/repetition blocks and condition/track order are randomized with order seed 20261121. Each response is a fresh request. There is one attempt per unit, no automatic retry, no fallback, no regeneration, no selection of best answers and no tool execution. Unit failures remain failures and collection continues. Existing run directories are never overwritten. The session has a twelve-hour limit and reserves a thirty-minute unit timeout before starting each new response.

The runner first waits for GPU availability: at least 15,000 MiB free VRAM, no foreign compute jobs, and aggregate utilization at most 50% for thirty seconds. The utilization allowance accommodates measured desktop graphics activity. A load-only preflight confirms the full requested context is entirely on GPU before generating answers. Subsequent checks allow only workers descended from the identified Ollama server, with PID start-time identity guarding against reuse; cached model VRAM is credited only for that owned run. Foreign compute blocks subsequent requests. GPU placement telemetry and readiness logs are retained. No foreign process is stopped.

## Assessment and follow-up

After collection, assess every scheduled unit using the existing mathematical and explanation rubric. Accept English in the two English conditions and Russian in the control. Code must compute results using only the standard library; execute unchanged submissions in the verified CPU sandbox. Grade the claimed answer, proof and actual output separately. Translation defects require task-wide quarantine across affected conditions, not a model-failure label. Report review coverage, missing finals, strict success, mathematical correctness, latency and generated tokens for all three arms. The reviewer must be accurately identified; AI review is not independent human validation.

Compare outcomes paired by task/track/repetition, averaging repeated measurements within each of six tasks. Report historical scores as context, not a causal baseline. An improvement on these development instances is exploratory and must be tested later on independently reviewed, family-separated tasks. The unresolved floor plan remains excluded.

Python execution plus one correction opportunity is a later, separate agent condition: it changes the available tools and requires fixed feedback/budget rules and the same opportunity for Sol in a model comparison. It is not silently mixed into this prompt-only run. No new Sol generation is scheduled here.

```bash
python3 scripts/improve_qwen.py prepare
python3 scripts/improve_qwen.py launch
python3 scripts/improve_qwen.py status
```

The launcher prints the log path and saves it in `results/qwen14b-prompt-ablation-v1/latest-session.json`. Requests, configuration, order, translations, collector sources and protocol are hash-frozen. Progress summaries are local to this run. Results remain private under ignored `results/`.
