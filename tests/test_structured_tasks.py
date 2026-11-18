import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from render_prompt import render
from structured_tasks import ROOT, check_exports, check_record, load_task, model_input


class StructuredTaskTests(unittest.TestCase):
    def test_complete_inventory_exports_and_source_checksums(self):
        data = check_exports()
        self.assertEqual(len(data), 48)
        self.assertEqual(sum(r['review']['status'] == 'ai_source_checked' for r in data), 47)
        self.assertEqual([r['id'] for r in data if r['review']['status'] == 'needs_review'],
                         ['g2025-e1-v2-q3'])

    def test_all_checked_tasks_render_in_both_tracks_without_attachments(self):
        for task_id in json.loads((ROOT / 'data/tasks/index.json').read_text()):
            record = load_task(task_id)
            if record['review']['status'] != 'ai_source_checked':
                continue
            task = json.loads((ROOT / f'data/tasks/{task_id}.json').read_text())
            requests = [render(task, track, input_mode='structured') for track in ('code', 'no_code')]
            for request in requests:
                self.assertEqual(request['attachments'], [])
                self.assertEqual(request['input_mode'], 'structured')
                self.assertFalse(request['preview'])
                self.assertIn(record['statement_ru'], request['messages'][1]['content'])
            # Both tracks see byte-identical task data, including all graph weights and labels.
            self.assertEqual(requests[0]['messages'][1]['content'].split(record['statement_ru'], 1)[1],
                             requests[1]['messages'][1]['content'].split(record['statement_ru'], 1)[1])

    def test_unresolved_floorplan_is_blocked_even_in_preview(self):
        task = json.loads((ROOT / 'data/tasks/g2025-e1-v2-q3.json').read_text())
        for preview in (True, False):
            with self.assertRaisesRegex(ValueError, 'needs review'):
                render(task, 'code', preview=preview, input_mode='structured')

    def test_provenance_and_curator_notes_are_not_model_input(self):
        record = load_task('g2024-e1-v1-q3')
        record['review']['notes'] = 'SECRET_REVIEW'
        record['gold_answer'] = 'SECRET_REFERENCE'
        self.assertNotIn('SECRET_', json.dumps(model_input(record)))
        self.assertNotIn('review', model_input(record))
        self.assertNotIn('source', model_input(record))

    def test_bad_source_endpoint_and_matching_are_rejected(self):
        record = load_task('g2024-e2-v4-q2')
        bad = copy.deepcopy(record)
        bad['source']['page'] = 1
        with self.assertRaisesRegex(ValueError, 'source/locator mismatch'):
            check_record(bad)
        bad = copy.deepcopy(record)
        bad['objects'][0]['edges'][0]['u'] = 'missing'
        with self.assertRaisesRegex(ValueError, 'edge endpoint'):
            check_record(bad)
        bad = copy.deepcopy(record)
        bad['objects'][0]['initial_matching'].append(bad['objects'][0]['initial_matching'][0])
        with self.assertRaisesRegex(ValueError, 'initial matching'):
            check_record(bad)

    def test_simple_graph_duplicates_are_rejected(self):
        record = load_task('g2024-e1-v1-q3')
        edge = copy.deepcopy(record['objects'][0]['edges'][0])
        edge['id'] = 'duplicate'
        record['objects'][0]['edges'].append(edge)
        with self.assertRaisesRegex(ValueError, 'Parallel edges'):
            check_record(record)

    def test_friendship_and_similarity_tables_are_symmetric(self):
        for task_id in ['g2024-e2-v2-q3', 'g2024-e2-v4-q3', 'g2025-e1-v3-q3',
                        'g2025-e2-v1-q3', 'g2025-e2-v2-q3']:
            rows = {r['entity']: r['related'] for r in load_task(task_id)['objects'][0]['rows']}
            for u, neighbors in rows.items():
                self.assertNotIn(u, neighbors)
                for v in neighbors:
                    self.assertIn(u, rows[v], f'{task_id}: asymmetric {u}–{v}')

    def test_special_data_preserved(self):
        prim = load_task('g2024-e1-v3-q2')['objects'][0]
        self.assertEqual(prim['start_vertex'], 'S')
        self.assertNotIn(1, [e['weight'] for e in prim['edges']])
        self.assertEqual(len(prim['edges']), 26)
        board = load_task('g2025-e1-v1-q3')['objects'][0]
        self.assertEqual(board['missing_cells'], [[1, 1], [2, 5], [3, 1], [4, 5]])
        for tid, shape in [('g2024-e2-v3-q3', (4, 5)), ('g2025-e2-v3-q3', (5, 5))]:
            matrix = load_task(tid)['objects'][0]['rows']
            self.assertEqual((len(matrix), len(matrix[0])), shape)


if __name__ == '__main__':
    unittest.main()
