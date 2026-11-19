# Machine-readable task condition

All 48 exercises have a UTF-8 JSON record and a text export. There are **47 AI-source-checked inputs and one unresolved candidate** (`g2025-e1-v2-q3`, the building door plan). Independent review is pending for every record. No model generation or GPU is needed to use these files.

| File | Purpose |
| --- | --- |
| `tasks/<task_id>.json` | Canonical statement, typed diagram/table data, source checksum and locator, review status |
| `tasks.jsonl` | All 48 records, one JSON object per line; includes the unresolved candidate and curation metadata |
| `model-inputs.jsonl` | 47 checked task inputs, with curation metadata removed; use this for batch input |
| `text/<task_id>.ru.md` | Readable statements with the same structured data; the candidate has a warning banner |
| `manifest.json` | SHA-256 of each canonical JSON file and review counts |
| `task.schema.json` | JSON Schema describing the interchange format |
| `diagram-checks.json` | Source-pixel fixtures for eight dense graph diagrams |

The statement remains Russian. Each record is self-contained; no image attachment is necessary. Empty `objects` means the full instance is specified by the statement itself, as in graph-enumeration and degree-constraint questions. Tasks contain no reference answers or proposed solutions.

## Representation

- **Graph:** explicit string vertex labels; edges with unique `id`, `u`, `v`, and optional numeric `weight`. Undirected edges appear once. No unlisted edges are implied. `multigraph` allows physically distinct parallel doors. Marked source vertices use `start_vertex`; the supplied matching uses `initial_matching`. `bipartition` is present for the drawn bipartite matching instance.
- **Layout:** optional `[x, y]` coordinates preserve the correspondence to a drawing; y increases downward. These are curator coordinates, not edge lengths. A crossing without a marked vertex does not connect edges. Grid labels `r0c0` count rows and columns from zero.
- **Matrix:** nested `rows`, in printed row/column order; `semantics_ru` distinguishes a bipartite incidence table from a CTP demand matrix. Entries above one are preserved.
- **Relation:** `rows` of `entity` and `related` labels; the description says whether this is friendship, similarity, existing acquaintances, preferences, subject attendance, or a cross-group relation. Do not automatically treat every relation as a conflict graph. Numeric labels in two different populations denote different people.
- **Table:** explicit ordered `columns` and row arrays, used for daily prices.
- **Board:** rectangular dimensions and 1-based `missing_cells`, with row/column directions stated. The knight board has four missing cells in a 4×5 rectangle.
- **Domino set:** complete value range, doubles, unordered tile pairs, and a clearly marked illustrative chain.

Room plans use room vertices plus an `outside` vertex and explicit door/wall-cost edges. Park plans preserve **physical fence junctions and segments**, with layout; the agent must still construct its own model of movement between regions. Polygon bends are retained. Curator room labels and graph transcription can make some modeling steps easier than reading the original diagram; this is the revised primary input condition and is reported separately from visual-input experiments.

## Commands

Run from the repository checkout containing this branch:

```bash
python3 scripts/structured_tasks.py validate
python3 scripts/validate.py
python3 -m unittest discover -s tests -v

# Produce a provider-neutral request containing graph data and zero attachments.
python3 scripts/render_prompt.py g2024-e1-v3-q2 \
  --track no_code --input-mode structured --output /tmp/prim-request.json

# Same instance in the Python/code track.
python3 scripts/render_prompt.py g2024-e1-v3-q2 \
  --track code --input-mode structured --output /tmp/prim-code-request.json
```

Request files are created exclusively: choose a new path if one already exists. Both tracks receive identical instance data. The old task metadata and `.ru.md` extractions remain unchanged; structured readiness is checked from the new record, independently of the original PDF/text readiness flags. The unresolved candidate is rejected even with `--preview` and excluded from `model-inputs.jsonl`.

After editing a canonical JSON record, regenerate derived files:

```bash
python3 scripts/structured_tasks.py build
python3 scripts/structured_tasks.py validate
```

The standard-library validator checks source bytes/locators, inventory, edge endpoints, duplicate edges/IDs, initial matching validity, bipartition, matrix shapes, tables, board coordinates, and consistency of the exported files. These checks do not prove that a transcription matches the source.

An additional source-pixel check covers all 247 edges in eight dense drawings. It needs Poppler (`pdftoppm`) and Pillow in the selected Python environment:

```bash
python3 scripts/check_diagram_transcription.py
```

It enumerates candidate straight segments between curated vertex locations, rejects segments passing through a third marked vertex, and checks dark-pixel coverage against source PDF renders. This helps catch missing or invented edges; it is not independent mathematical or human review and does not validate all labels, weights, floor plans, or statements.

## Review boundary

`review.reviewer_type: AI` records the actual reviewer. `ai_source_checked` means a first AI transcription pass against the source, not human validation. The building door plan has `needs_review`, with specific unresolved gaps listed in `review.issues`. Its edge list is only a candidate and must not be used for collection until those gaps are resolved and the record is reviewed.

The revised [experimental protocol](../../docs/protocol.md) uses this as the primary input condition for Sol and Qwen. Keep results separate from full-PDF experiments and older verified-text pilot runs; do not treat a change in representation as a model-only change. This branch starts from `main` and now includes the [structured-input calibration runner](../../docs/calibration.md). Earlier pilot bundles remain in the separate pilot checkout.
