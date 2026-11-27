# Structured Sol follow-up

Run `sol-structured-pilot-v1` collects 24 responses: the six development tasks from Qwen structured calibration, both code/no_code tracks, and two repetitions. It requests `gpt-6.1-sol` with high reasoning through the existing ChatGPT CLI login. No local GPU or Ollama request is needed.

The preparation command verifies Qwen frozen sources and compares all 12 complete rendered request records byte-equivalently as parsed JSON. It freezes the new source hashes, matched-input evidence, and schedule. Order follows the first occurrence of each task/track/repetition in Qwen's realized order, collapsing the two Qwen settings. Every response uses a fresh session, without previous answers or correctness feedback. The generation process has requested tool features disabled; observed tool activity fails collection.

There is one attempt per unit, a 30-minute response timeout, and a 12-hour session limit. Failures remain in the denominator; collection continues to subsequent units. Existing run directories are never overwritten or resampled. A process lock prevents concurrent collectors. Raw events, stderr, response, metadata, and pending assessments are retained. No fallback, solution repair, or answer selection occurs.

Compare Sol against both Qwen settings. This is a development pilot, with non-interleaved collection dates and no equal-compute claim. Sol has no controlled seed or enforced output-token cap here; CLI runtime wrappers differ from Ollama and do not attest the actual model snapshot. The six tasks mostly use prose-defined objects, so this pilot cannot establish benefits on diagram-heavy exercises. Structured source review is AI review; independent human validation remains pending. Correctness assessment follows collection and must identify its actual reviewer.

The supported route is documented in [Codex noninteractive mode](https://learn.chatgpt.com/docs/non-interactive-mode) and [authentication](https://learn.chatgpt.com/docs/auth).

```bash
python3 scripts/collect_sol.py prepare results/sol-structured-pilot-v1
python3 scripts/collect_sol.py launch results/sol-structured-pilot-v1
python3 scripts/collect_sol.py status results/sol-structured-pilot-v1
```

The launcher prints the exact log path; use `tail -f` on that path. Results remain private under ignored `results/` until explicitly curated for publication.
