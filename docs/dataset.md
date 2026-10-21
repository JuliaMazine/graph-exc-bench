# Dataset preparation

The four source PDFs each have two pages, four successive exercise groups, and three numbered exercises per group. `v1`–`v4` denote groups in document order; they are local identifiers, not printed variant labels. Page 1 contains groups 1–2; page 2 contains groups 3–4. IDs such as `g2024-e1-v2-q3` encode year, exam, group, and question.

`data/raw/sources.json` stores original filenames, SHA-256 digests, page counts, and unresolved provenance. PDF bytes are preserved. `data/tasks/index.json` is the inventory; `*.json` records contain preparation state and `*.ru.md` files hold draft statements. Each full numbered exercise is one task, including its subquestions.

## Extraction

```bash
python3 scripts/extract_sources.py
```

Poppler is needed only for extraction. The script writes raw and partially repaired text under `data/extracted/`; it never overwrites manually reviewed statements. The PDFs use a font mapping that exposes Cyrillic as Latin-1 code points. The repair is heuristic, not OCR verification. Text extraction cannot recover graph edges, bold initial matchings, highlighted roots, chessboard holes, or floor-plan topology. Matrices may be reordered and hyphenation persists. Consult the PDF for every task, including apparently text-only ones.

## Review checklist for each task

1. Compare every word, number, quantifier, table row, and matrix entry to the page. Correct the statement without changing its mathematical meaning. Preserve original Russian in the primary condition.
2. Decide the representation: reviewed text only, text plus a normalized graph, or text plus cropped image(s). For the normalized condition, include the full graph in the statement in the same form for both tracks. Document labels, loops, parallel edges, orientation, weights, distinguished vertices, and initial matchings. For floor plans, include the outside region if the task requires it. Do not infer missing data from extraction.
3. Resolve ambiguities (for example whether a snow-clearing route must return to its depot) before collection. Keep decisions in `review.notes`; do not silently simplify the task. Record any algorithm/tie-breaking convention needed to make heuristic questions well-defined.
4. Fill `contract`: a concrete input JSON object, required output JSON keys and semantics, constraints, and required mathematical method. For a fixed exercise, input may be `{}` if all data are in the statement. A claim of generalization requires separate unseen instances and an explicit input domain.
5. Create and independently check a private reference with valid witnesses, optimality/infeasibility arguments, subquestion criteria, and task-specific checker plans. Set `review.reference_verified` only after doing this. The flag records review completion, not a reference path or answer.
6. Fill reviewer/date fields, confirm the same attachments will be supplied to both tracks, and set `status` to `ready` with `review.statement_verified: true`.

Draft topic tags and `requires_diagram` are a curation aid, not validated labels. All 48 tasks start as drafts and have no gold answers. Nothing extracted is automatically marked ready.

## Splits and leakage

Pilot on selected groups and keep their related tasks out of the main analysis. A split is by exercise group or shared graph/template family, not arbitrary subquestions; group near-duplicates across years where necessary. Record explicit task IDs in the frozen config. Do not adapt prompts to main-set failures. Public exam tasks may have appeared in model training; document this limitation and optionally prepare relabeled/isomorphic or new-instance robustness sets as separate conditions.

Keep gold answers under ignored `references/` or outside the checkout. Ignore rules do not prevent a coding agent from reading files: expose only allowlisted input files in an isolated workspace. Never pass this entire research checkout as an agent working directory.
