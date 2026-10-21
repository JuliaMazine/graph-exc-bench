# Experiment protocol (proposal to freeze before use)

## Questions and experimental unit

Compare how reliably each agent solves the same graph exercises by writing code versus giving a mathematical solution. The experimental unit is a task × model/version × track × repetition. All subquestions remain inside that task. Report mathematical correctness and explanation quality separately, plus track compliance and operational failures.

The principal comparison changes both the output method and its instructions. It is a comparison of two task-solving conditions; do not attribute any difference solely to internal reasoning ability.

## Primary conditions

| Property | Code | No code |
| --- | --- | --- |
| Input | Same verified Russian statement and attachments | Same verified Russian statement and attachments |
| Output | Runnable Python program, its answer, and brief justification | Answer, explicit witnesses, and mathematical justification |
| Agent tools | Disabled in the proposed baseline | Disabled |
| Evaluator tools | Execute submitted program after response, in isolation | Check certificates/calculations independently |
| Feedback | None during the measured run | None during the measured run |

The baseline measures code generation without interactive execution. The agent's claimed answer and the evaluator's actual program output are recorded separately. A code program must accept one JSON object on stdin and emit one JSON object on stdout under the task-specific contract. Any source algorithm requirement still applies. Hard-coding the answer alone does not fulfill the algorithm requirement; explain this in scoring.

If you want interactive coding agents, add a separately named `code_tools` condition with explicit shell/Python access, step budget, and repair policy. Do not pool it with the primary baseline. Use an environment that actually disables tools for the no-code track; prompts alone do not enforce this. Browsing, external retrieval, reference solutions, and cross-run memory are disabled in the baseline.

## Freeze and run sequence

1. Prepare and independently verify tasks/references using `dataset.md`. Select a pilot set disjoint by group/family from the main set.
2. Copy `configs/experiment.example.json`; resolve every placeholder. Specify exact model IDs/snapshots, provider, decoding and reasoning settings, input modality, language, output and wall-clock budgets, code runtime, packages, and planned repeats. Record unsupported settings explicitly rather than inventing them.
3. Pilot to debug representations, contracts, and checkers. Pilot outcomes are not main outcomes. Freeze the final task IDs, prompt/config hashes, repository commit, and scoring rules before main collection.
4. Run a fresh session per task/track/repetition. Randomize order with a recorded seed, interleave tracks, and record the realized order. Do not supply previous answers, feedback, gold answers, task topic tags, or other tasks.
5. Preserve exact requests, responses, permitted tool calls, timing, usage, errors, and finish reason. Retain malformed, truncated, refused, timed-out, or incorrect runs; do not silently resample. Retry transient provider failures under the fixed rule and retain every attempt under the same scheduled unit.
6. Evaluate submitted code in a separate sandbox and grade both tracks with the same mathematical criteria. Keep model identity hidden from graders when feasible. Two independent graders should resolve disagreements with a recorded adjudication.

Default proposal: five scheduled repetitions per unit, 8,192 output tokens and 180 seconds for response generation, no repairs or answer-selection, and at most two retries for transport/provider failures only. These are starting design choices, not measured properties or guaranteed provider capabilities. Record reasoning-token accounting and truncation behavior; equal output limits need not imply equal compute. Seeded API calls need not be deterministic.

Do not run experiments until the config is frozen and every selected task is ready. Prompt previews are preparation artifacts and never benchmark runs.

## XAI scope

Evaluate the observable explanation: graph modeling, sound argument, checkable witness, and explicit optimality/completeness certificate. Ask for concise mathematical justification rather than private chain-of-thought. Fluent explanations are not evidence that they caused the model's answer. Claims of faithfulness require a separate controlled study (e.g. predefined graph perturbations and predicted certificate changes), reported separately from the primary benchmark.
