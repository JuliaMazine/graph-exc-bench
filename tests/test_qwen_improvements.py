import contextlib
import json
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import improve_qwen as improve
from experiment import prepare, read, verify_frozen


class ImprovementTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.reference=Path(self.temp.name)/'reference'
        self.base=Path(self.temp.name)/'new'
        prepare(improve.CONFIG,self.reference)
        self.units=improve.prepare_improvement(improve.CONFIG,self.base,self.reference)

    def test_balanced_schedule_and_isolated_settings(self):
        self.assertEqual(len(self.units),72)
        counts=Counter(u['model_id'] for u in self.units)
        self.assertEqual(dict(counts),dict.fromkeys(improve.CONDITIONS,24))
        for task in read(improve.CONFIG)['pilot_task_ids']:
            selected=[u for u in self.units if u['task_id']==task]
            self.assertEqual(len(selected),12)
            for rep in (1,2):
                settings=[u['resolved_settings'] for u in selected if u['repetition']==rep]
                self.assertTrue(all(s==settings[0] for s in settings))
                self.assertEqual(settings[0]['seed'],[20261121,20261122][rep-1])

    def test_russian_control_exact_english_objects_unchanged(self):
        for task in read(improve.CONFIG)['pilot_task_ids']:
            for track in ('code','no_code'):
                original=read(self.reference/'requests'/f'{task}.{track}.json')
                russian=read(self.base/'requests'/f'{task}.thinking.{track}.json')
                english=read(self.base/'requests'/f'{task}.english.{track}.json')
                checked=read(self.base/'requests'/f'{task}.english_check.{track}.json')
                self.assertEqual(original,russian)
                self.assertIn('Answer in English.',english['messages'][0]['content'])
                self.assertNotIn('Answer in Russian.',english['messages'][0]['content'])
                objects=lambda r:json.loads(r['messages'][1]['content'].split('```json\n')[1].split('\n```')[0])
                self.assertEqual(objects(original),objects(english))
                self.assertEqual(english['messages'][1],checked['messages'][1])
                self.assertEqual(checked['messages'][0]['content'],english['messages'][0]['content']+'\n'+improve.CHECKLIST+'\n')
                self.assertEqual(english['attachments'],[])

    def test_tampered_translation_or_request_rejected(self):
        verify_frozen(self.base)
        path=self.base/'requests'/self.units[0]['request_file']
        path.write_text('{}')
        with self.assertRaisesRegex(ValueError,'Frozen input changed'):verify_frozen(self.base)
        unit=self.units[0];record=read(improve.ROOT/f"data/structured/tasks/{unit['task_id']}.json")
        original=read(self.reference/'requests'/f"{unit['task_id']}.{unit['track']}.json")
        with self.assertRaises(AssertionError):
            improve.condition_request(original,record,{'original_statement_sha256':'wrong','statement_en':'x'},'english')

    def test_worker_keeps_all_conditions_after_unit_failure(self):
        session=self.base/'session';session.mkdir()
        existing=self.base/'runs'/self.units[0]['run_id'];existing.mkdir()
        calls=[]
        def fake(directory,config,unit):
            calls.append(unit['run_id']);(directory/'runs'/unit['run_id']).mkdir()
            return {'collection_status':'failed' if len(calls)==1 else 'collected','latency_seconds':0.01}
        with patch.object(improve,'wait_for_gpu',return_value=True),patch.object(improve,'preflight',return_value={'gpu_after_load':{'compute_apps':[{'server_identity':{'pid':1,'start_ticks':2}}]}}),patch.object(improve,'http',return_value=b'{}'),patch.object(improve,'telemetry',side_effect=lambda *args:contextlib.nullcontext()),patch.object(improve,'collect_unit',side_effect=fake),patch.object(improve,'report',return_value={}),patch('builtins.print'):
            improve.run(self.base,session)
        self.assertEqual(len(calls),71)
        self.assertEqual(len(set(calls)),71)
        self.assertNotIn(self.units[0]['run_id'],calls)

    def test_foreign_compute_blocks_initial_gpu_readiness(self):
        config=read(improve.CONFIG)
        snapshot={'compute_apps':[{'pid':999,'server_identity':None}],'free_mib':16000,'utilization_percent':0}
        with patch.object(improve,'gpu_snapshot',return_value=snapshot),patch.object(improve.time,'monotonic',side_effect=[0,2]),patch.object(improve.time,'sleep'),patch.object(improve,'report'),patch('builtins.print'):
            self.assertFalse(improve.wait_for_gpu(config,self.base,1))


if __name__=='__main__':unittest.main()
