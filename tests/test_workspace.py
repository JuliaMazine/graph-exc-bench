import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from render_prompt import render
from validate import ROOT, check_task, validate


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.task = json.loads((ROOT / 'data/tasks/g2024-e1-v1-q1.json').read_text())

    def test_sources_and_inventory(self):
        validate()

    def test_draft_cannot_be_collected(self):
        for track in ('code', 'no_code'):
            with self.assertRaisesRegex(ValueError, 'not ready'):
                render(self.task, track)

    def test_review_flag_alone_does_not_enable_collection(self):
        task = copy.deepcopy(self.task)
        task['status'] = 'ready'
        with self.assertRaises(ValueError):
            check_task(task)

    def test_preview_excludes_curator_metadata(self):
        task = copy.deepcopy(self.task)
        task['review']['notes'] = 'SECRET_EVALUATOR_NOTE'
        task['gold_answer'] = 'SECRET_REFERENCE'
        payload = render(task, 'no_code', preview=True)
        serialized = json.dumps(payload)
        self.assertNotIn('SECRET_', serialized)
        self.assertTrue(payload['preview'])
        self.assertIn('NOT A BENCHMARK RUN', payload['messages'][1]['content'])

    def test_tracks_receive_same_statement_and_contract(self):
        statement = (ROOT / self.task['statement_path']).read_text()
        for track in ('code', 'no_code'):
            request = render(self.task, track, preview=True)
            self.assertIn(statement, request['messages'][1]['content'])
            self.assertIn(json.dumps(self.task['contract'], ensure_ascii=False, indent=2),
                          request['messages'][1]['content'])
            self.assertEqual(request['request_sha256'],
                             render(self.task, track, preview=True)['request_sha256'])

    def test_ready_task_requires_full_contract_and_renders(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'prompts').mkdir()
            for name in ('system.md', 'code.md', 'no_code.md'):
                (root / 'prompts' / name).write_text((ROOT / 'prompts' / name).read_text())
            (root / 'statement.md').write_text('Reviewed synthetic fixture statement.')
            task = copy.deepcopy(self.task)
            task.update(status='ready', representation='text', statement_path='statement.md')
            task['review'].update(statement_verified=True, reference_verified=True,
                                  reviewer='test fixture', reviewed_on='2026-10-21')
            task['contract'] = {'input': {}, 'output': {'answer': 'boolean'},
                                'constraints': 'Synthetic test only', 'method': 'Proof'}
            self.assertFalse(render(task, 'code', root=root)['preview'])
            task['contract']['output'] = None
            with self.assertRaisesRegex(ValueError, 'output keys'):
                render(task, 'code', root=root)


if __name__ == '__main__':
    unittest.main()
