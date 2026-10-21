# Graph Exercise Benchmark

A research workspace for an explainable AI (XAI) course comparing agents on two tracks:

1. **Code:** write an executable Python solution to a graph theory exercise.
2. **No code:** solve the same exercise using mathematical arguments and explicit witnesses.

The source collection contains **48 exercises** from four Russian exam PDFs (2024–2025, two exams per year). No experiments have been run and no reference answers are claimed. Extracted statements are **unreviewed drafts**, particularly tables, matrices, symbols, and diagrams.

## Repository map

| Path | Purpose |
| --- | --- |
| `data/raw/` | Original PDFs, unchanged; checksums in `sources.json` |
| `data/extracted/` | Reproducible text extraction; diagrams are absent |
| `data/tasks/` | Task records and draft Russian statements with stable IDs |
| `prompts/` | Shared system instruction and track-specific prompts |
| `configs/experiment.example.json` | Experiment design to freeze before collection |
| `docs/` | Protocol, dataset preparation, evaluation, and reporting guide |
| `templates/` | Run metadata, score sheet, reference and report templates |
| `scripts/` | Dataset checks, PDF extraction, and prompt preparation |
| `results/` | Documentation only; actual runs are ignored by Git |
| `tests/` | Checks for prompt isolation, readiness gates, and source integrity |

## Start here

Python 3.10+ is sufficient for repository tooling; extraction additionally requires Poppler's `pdftotext`.

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

Read [dataset preparation](docs/dataset.md), then [the protocol](docs/protocol.md) and [the rubric](docs/evaluation.md). Review a task against its PDF, prepare an independent reference outside agent-visible files, and fill its contract before changing its status to `ready`. A ready task needs a verified statement, representation, and evaluation contract.

```bash
# Inspect a draft prompt; preview mode is deliberately marked and cannot be used for collection.
python3 scripts/render_prompt.py g2024-e1-v1-q1 --track no_code --preview --output /tmp/graph-prompt.json

# After review, generate a collectable request (fails for draft tasks).
python3 scripts/render_prompt.py g2024-e1-v1-q1 --track code --output /tmp/graph-request.json
```

The output is a provider-neutral JSON object with `messages`, task/track IDs, and attachment paths. It does not call a model or execute submitted code. Providers do not automatically attach paths: supply the listed files using the provider's image/file interface and retain the actual request. Both tracks must receive the same reviewed input.

## Before collecting results

- Finalize graph diagrams/edge lists, task-specific input/output contracts, references, and checkers.
- Freeze model versions, language, budget, tools, repeats, task split, and prompt revision in a copy of the example config.
- Keep references and evaluation infrastructure outside the agent's workspace. Give each agent only its rendered request and approved attachments.
- Run a separate pilot and freeze the main protocol before collecting benchmark data.

See [reproducibility and reporting](docs/reproducibility.md) for run records and analysis. This repository prepares experiments; it does not contain a model runner, an automatic mathematical grader, or a secure code sandbox.

## Git connection

The local branch is `main`, with `origin` set to `https://github.com/JuliaMazine/graph-exc-bench.git`. Authentication is needed to inspect or push the hosted repository. See [terminal instructions](docs/git-setup.md), including how to preserve an existing hosted README/history.

## Attribution and rights

Source authorship and redistribution permission have not yet been established; record them in `data/raw/sources.json` before public release. No license is asserted over the supplied PDFs. Choose a license for original repository code and documentation before publishing; none is implied here.
