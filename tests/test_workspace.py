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
        # Safety checks use an explicit draft fixture, independent of curation progress.
        self.task['status'] = 'draft'
        self.task['review'].update(locator_verified=False, transcription_verified=False,
                                   reviewer=None, reviewed_on=None)

    def ready_task(self):
        task = copy.deepcopy(self.task)
        task['status'] = 'ready'
        task['review'].update(locator_verified=True, reference_verified=False,
                              reviewer='test fixture', reviewed_on='2026-10-21')
        return task

    def test_sources_and_inventory(self):
        validate()

    def test_draft_cannot_be_collected(self):
        for track in ('code', 'no_code'):
            with self.assertRaisesRegex(ValueError, 'not ready'):
                render(self.task, track)

    def test_review_flag_alone_does_not_enable_collection(self):
        task = copy.deepcopy(self.task)
        task['status'] = 'ready'
        with self.assertRaisesRegex(ValueError, 'locator review'):
            check_task(task)

    def test_preview_excludes_curator_metadata_and_transcription(self):
        task = copy.deepcopy(self.task)
        task['review']['notes'] = 'SECRET_EVALUATOR_NOTE'
        task['gold_answer'] = 'SECRET_REFERENCE'
        task['transcription_path'] = 'MISSING_FILE'
        payload = render(task, 'no_code', preview=True)
        serialized = json.dumps(payload)
        self.assertNotIn('SECRET_', serialized)
        self.assertNotIn('MISSING_FILE', serialized)
        self.assertIn('NOT A BENCHMARK RUN', payload['messages'][1]['content'])

    def test_tracks_receive_same_pdf_and_locator(self):
        code = render(self.task, 'code', preview=True)
        no_code = render(self.task, 'no_code', preview=True)
        self.assertEqual(code['attachments'], no_code['attachments'])
        self.assertEqual(code['target_locator'], no_code['target_locator'])
        self.assertEqual(len(code['attachments']), 1)
        self.assertTrue(code['attachments'][0]['path'].endswith('.pdf'))
        for request in (code, no_code):
            self.assertEqual(request['input_mode'], 'pdf')
            self.assertIn('PDF page 1 (1-based), exercise group 1', request['messages'][1]['content'])
            self.assertNotIn('UNREVIEWED', request['messages'][1]['content'])
        self.assertEqual(code['request_sha256'], render(self.task, 'code', preview=True)['request_sha256'])

    def test_pdf_collection_needs_no_reference_transcription_or_contract(self):
        task = self.ready_task()
        task.pop('transcription_path')
        task['review'].pop('reference_verified')
        for track in ('code', 'no_code'):
            request = render(task, track)
            self.assertFalse(request['preview'])
            self.assertEqual(request['input_mode'], 'pdf')

    def test_unreviewed_text_cannot_be_used_even_in_preview(self):
        with self.assertRaisesRegex(ValueError, 'verified complete transcription'):
            render(self.ready_task(), 'code', input_mode='text')

    def test_page_and_group_are_consistent(self):
        task = self.ready_task()
        task['page'] = 2
        with self.assertRaisesRegex(ValueError, 'Inconsistent exercise locator'):
            check_task(task)

    def test_group_position_on_second_page(self):
        task = json.loads((ROOT / 'data/tasks/g2025-e2-v4-q3.json').read_text())
        request = render(task, 'no_code', preview=True)
        self.assertIn('PDF page 2 (1-based), exercise group 2 on that page (group 4',
                      request['messages'][1]['content'])

    def test_verified_text_remains_an_optional_separate_input(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data/raw').mkdir(parents=True)
            (root / 'prompts').mkdir()
            sources = json.loads((ROOT / 'data/raw/sources.json').read_text())
            source = next(s for s in sources if s['id'] == self.task['source_id'])
            (root / source['path']).write_bytes((ROOT / source['path']).read_bytes())
            (root / 'data/raw/sources.json').write_text(json.dumps([source]))
            for name in ('system.md', 'code.md', 'no_code.md'):
                (root / 'prompts' / name).write_text((ROOT / 'prompts' / name).read_text())
            (root / 'statement.md').write_text('Verified synthetic fixture statement.')
            task = self.ready_task()
            task['transcription_path'] = 'statement.md'
            task['review']['transcription_verified'] = True
            request = render(task, 'no_code', root=root, input_mode='text')
            self.assertEqual(request['attachments'], [])
            self.assertEqual(request['input_mode'], 'text')
            self.assertIn('Verified synthetic fixture statement.', request['messages'][1]['content'])


if __name__ == '__main__':
    unittest.main()
