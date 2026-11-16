# Sol and local Qwen 14B pilot

This preparation pilot uses `gpt-6.1-sol` through Codex with your existing ChatGPT login,
and local Ollama `qwen3:14b` (14.8B, Q4_K_M). It requires Python 3.10+, Codex CLI with
`--ignore-user-config` support, an active ChatGPT login, and a running Ollama service.
No Python packages or API key are required.

The collector finds Codex on `PATH`, or in a local/remote VS Code ChatGPT extension.
Preflight records the resolved executable path. For a different installation, set
`CODEX_BIN=/absolute/path/to/codex` before running the commands.

Six exercises from `g2024-e1` have source-checked locators and complete text, including
the illustrative domino sequence. The reviewer is recorded as Codex (AI), not a human.
The pilot excludes graph diagrams and does not measure PDF perception. Other source
documents remain available for main-set selection; check shared families before freezing
that split. References and correctness assessment are still post-hoc.

The [configuration](../configs/pilot.sol-qwen14b.json) schedules six tasks × two models ×
two tracks × one repetition = **24 units**, in seeded shuffled order. Both models and
tracks receive identical verified exercise text. Generation timeout is 30 minutes per attempt;
Qwen's 8,192-token budget includes thinking. Qwen thinking is enabled; Sol reasoning is high.
These settings do not imply equal compute. If the pilot exposes unsuitable limits, adjust
the configuration and prepare a new experiment directory.

## Prepare and check

From the repository root:

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
python3 scripts/experiment.py preflight
python3 scripts/experiment.py prepare
python3 scripts/experiment.py status results/sol-qwen14b-text-pilot-v1
```

Preflight checks Ollama, the installed model digest, server/client versions, and Codex login
without generating responses. It does not verify Sol entitlement or inference speed. The
setup machine's NVIDIA driver check failed; GPU acceleration is unverified.

Prepare makes **no model calls**. It creates a bundle under
`results/sol-qwen14b-text-pilot-v1/` with the configuration, exact rendered requests,
instructions, realized order, repository revision, and working-tree file hashes.
Uncommitted preparation changes are covered by those hashes. Changed frozen inputs are
rejected at collection time. Use `--output results/<new-name>` for a new bundle;
existing bundles are never overwritten. This is a pilot, not a preregistered main experiment.

## Collect when ready

```bash
# Collect the next single scheduled unit.
python3 scripts/experiment.py collect results/sol-qwen14b-text-pilot-v1

# Continue the schedule, up to 24 new units.
python3 scripts/experiment.py collect results/sol-qwen14b-text-pilot-v1 --limit 24

python3 scripts/experiment.py status results/sol-qwen14b-text-pilot-v1
```

Collection uses your ChatGPT allowance for Sol and local compute for Qwen. It starts fresh
sessions and retains requests, raw responses, Codex JSONL events/stderr, timing, usage where
available, model digest, and pending assessment templates in `runs/<run_id>/`. Ollama's raw
response may contain its separate thinking field; `response.txt` contains only the final
answer. Preserve originals and assess the final answer and justification against the source.

Transport errors and HTTP 429/5xx responses receive at most two immediate retries, with
every attempt retained. Empty answers are not repaired or resampled; partial answers are
retained with their finish reason. Codex failures are retained without automatic retry
because CLI errors do not reliably identify eligible provider failures. Collection stops on
failure. Existing failed/interrupted directories are skipped on continuation; inspect them
and report failures explicitly. Never delete a failure to obtain another answer.

## Codex delivery limitations

Codex runs in a new empty temporary directory with user config ignored, ephemeral sessions,
replacement benchmark instructions, read-only sandboxing, browsing disabled, and tool-related
features disabled per invocation. Your personal configuration is not changed. The collector
retains the command and events and flags unexpected activity. This does not prove the model
saw an empty tool catalog. Codex can inject runtime context and use different instruction
roles from Ollama; these are recorded as protocol deviations. Strict API message parity
would require an API collector for the main study.

Codex CLI does not expose an enforceable output-token cap here, attest to a resolved model
snapshot in these retained events, or provide a raw underlying HTTP request. The requested
model is recorded; unavailable observed settings remain null. This pilot compares the two
specified delivery setups, with these limitations reported explicitly.

Official references: [Codex configuration](https://learn.chatgpt.com/docs/config-file/config-reference),
[Sol model selection](https://learn.chatgpt.com/docs/models?surface=cli),
[Ollama chat API](https://docs.ollama.com/api/chat), and
[Ollama thinking](https://docs.ollama.com/capabilities/thinking).

Generated Python is never executed during collection. Isolated execution and mathematical
assessment remain separate work before reporting benchmark success rates. Results are
Git-ignored; commit preparation code/configuration separately from private experiment artifacts.
