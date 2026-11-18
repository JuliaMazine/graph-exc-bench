# Dataset

The collection contains four two-page Russian exam papers, each with four exercise groups and three questions per group. Each numbered question, including its subquestions, is one task.

IDs follow `g<year>-e<exam>-v<group>-q<question>`. Groups are counted in document order: groups 1–2 occur on page 1 and groups 3–4 on page 2. On each page, question numbering restarts at 1 in the second group.

## PDF input (primary condition)

Each request includes the complete source PDF and identifies one target by page, group position, and question number. Both tracks receive identical PDF bytes and the same locator. Statements and graph diagrams are read directly by the agent.

`data/raw/sources.json` records source paths, SHA-256 digests, page counts, and provenance. `data/tasks/*.json` records source IDs, locators, and review status; `index.json` lists task IDs.

Collection readiness is based on verification that the task locator identifies the intended exercise. The task record includes `locator_verified`, reviewer, and date, with `status: ready` indicating completion of this check. The optional `reference_verified` field records reference validation separately and does not affect collection readiness. Transcription is optional in PDF mode. Mathematical assessment follows retention of the agent responses. Draft requests can be rendered with `--preview` for preparation and pilot setup.

The complete PDF exposes neighboring exercises as context. Delivery scope is held constant across tracks and models. Pilot/main splits, when used, are grouped by source document for full-PDF input. Additional shared graph/template families across documents should be grouped where necessary. Cropped-page or individual-exercise delivery would be a separate input condition.

## Optional transcription condition

Existing `*.ru.md` files and `data/extracted/` are unreviewed preparation artifacts. They are not read or attached in PDF mode. They may be retained as curator notes or used to develop a separate verified-text condition.

```bash
python3 scripts/extract_sources.py
```

Extraction requires Poppler. Encoding repair is heuristic; diagrams and visual annotations are absent and matrices may be reordered. Text-mode collection requires a complete source-checked transcription, including all graph data, with `transcription_verified: true` and the draft marker removed. Text input is selected with `--input-mode text`, and both tracks receive the same transcription. No task-specific JSON I/O contract is required in either mode.

Topic and diagram labels are provisional curation metadata. References remain separate from agent inputs.

## Structured input condition

[`data/structured/`](../data/structured/README.md) contains 48 self-contained task
records with explicit diagram and table data, JSONL batches, and readable text
exports. Forty-seven records have a first AI source review; the building door plan
`g2025-e1-v2-q3` remains an unresolved candidate and is blocked from collection.
Independent review is pending for all records. The old task records and extraction
files retain their original readiness status.

Select `--input-mode structured` when rendering requests. Both tracks receive the
same instance representation and no attachments. The structured record supplies
its own readiness check, source checksum, and locator. Review metadata is excluded
from model inputs. Room graphs and explicit edge lists can remove modeling work
required by the original visual exercise; report this as a separate input condition
and use it consistently across models.
