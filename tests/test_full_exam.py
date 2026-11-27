import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import full_exam as full
from experiment import read, codex_command


class FullExamTests(unittest.TestCase):
    def test_prepare_freezes_all_eligible_tasks_and_exact_provider_pairs_without_calls(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(full,'http',side_effect=AssertionError('No model calls during preparation')), patch.object(full,'gpu_snapshot',side_effect=AssertionError('No hardware calls')), patch.object(full,'sol_preflight',side_effect=AssertionError('No login calls')):
            directory=Path(tmp)/'full'
            state=full.prepare(directory)
            ready=state['readiness']
            self.assertEqual((ready['target_tasks'],ready['eligible_tasks']),(48,47))
            self.assertEqual((ready['target_responses'],ready['scheduled_responses'],ready['blocked_responses']),(2112,2068,44))
            self.assertEqual([x['task_id'] for x in ready['blocked_tasks']],['g2025-e1-v2-q3'])
            self.assertEqual(len(state['conditions']),11)
            self.assertTrue(all(row['pending']==188 for row in state['conditions'].values()))
            order=read(directory/'order.json')
            for i in range(0,len(order),11):
                self.assertEqual(len({(u['task_id'],u['track'],u['repetition']) for u in order[i:i+11]}),1)
                self.assertEqual(len({u['condition'] for u in order[i:i+11]}),11)
            for u in order:
                if u['resolved_settings']['provider']=='ollama':
                    self.assertEqual(u['resolved_settings']['seed'],20261124+u['repetition'])
            for task in ready['eligible_task_ids']:
                for track in ['code','no_code']:
                    for q,s in [('qwen_base','sol_base'),('qwen_check','sol_check'),('qwen_check24k','sol_check'),('qwen_base','sol_medium')]:
                        a=directory/'conditions'/q/'requests'/f'{task}.{track}.json'
                        b=directory/'conditions'/s/'requests'/f'{task}.{track}.json'
                        self.assertEqual(a.read_bytes(),b.read_bytes())
            with self.assertRaisesRegex(ValueError,'blocked'):
                full.run(directory,'all',False,1)
            # Undetected input edits would invalidate a comparison; reject them.
            p=next((directory/'conditions/qwen_base/requests').glob('*.json'))
            p.write_text('{}')
            with self.assertRaises((ValueError,AssertionError)):full.verify(directory)

    def test_design_single_factor_contrasts_and_complete_interaction(self):
        c=read(full.CONFIG);d={x['id']:x for x in c['conditions']}
        for other,key in [('qwen_direct','think'),('qwen_8k','max_output_tokens'),('qwen_24k','max_output_tokens'),('qwen_temp02','temperature'),('qwen_temp10','temperature')]:
            left={k:v for k,v in d['qwen_base']['model'].items() if k!='label'}
            right={k:v for k,v in d[other]['model'].items() if k!='label'}
            self.assertEqual({k for k in left if left[k]!=right[k]},{key})
        self.assertEqual(d['sol_medium']['model']['reasoning_setting'],'medium')
        self.assertEqual(d['sol_base']['model']['reasoning_setting'],'high')
        self.assertEqual(set(c['interaction_contrasts'][0]['weights']),{'qwen_base','qwen_check','qwen_24k','qwen_check24k'})
        self.assertEqual(sum(c['interaction_contrasts'][0]['weights'].values()),0)
        command=codex_command('/codex',d['sol_medium']['model'],Path('/tmp/system'),Path('/tmp/work'),Path('/tmp/answer'))
        self.assertIn('model_reasoning_effort="medium"',command)

    def test_existing_runs_are_preserved_and_failure_does_not_stop_next_unit(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp);(directory/'sessions').mkdir()
            model={'id':'sol','provider':'codex_cli','model_snapshot':'gpt-6.1-sol','reasoning_setting':'high'}
            base=directory/'conditions/sol_base';(base/'runs/existing').mkdir(parents=True)
            (directory/'readiness.json').write_text(json.dumps({'blocked_tasks':[]}))
            (base/'config.json').write_text(json.dumps({'models':[model],'generation_limits':{}}))
            units=[{'condition':'sol_base','run_id':rid,'resolved_settings':model,'scheduled_order':i} for i,rid in enumerate(['existing','failed','next'])]
            (directory/'order.json').write_text(json.dumps(units))
            with patch.object(full,'verify'),patch.object(full,'sol_preflight',return_value={}),patch.object(full,'status',return_value={}),patch.object(full,'collect_unit',side_effect=[RuntimeError('failure'),{'collection_status':'collected'}]) as collect:
                full.run(directory,'sol',False,None)
            self.assertEqual([x.args[2]['run_id'] for x in collect.call_args_list],['failed','next'])

    def test_infrastructure_failure_before_generation_preserves_units_and_requests_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp);(directory/'sessions').mkdir()
            model={'id':'sol','provider':'codex_cli','model_snapshot':'gpt-6.1-sol','reasoning_setting':'high'}
            base=directory/'conditions/sol_base';(base/'runs').mkdir(parents=True)
            (directory/'readiness.json').write_text(json.dumps({'blocked_tasks':[]}))
            (base/'config.json').write_text(json.dumps({'models':[model],'generation_limits':{}}))
            units=[{'condition':'sol_base','run_id':rid,'resolved_settings':model,'scheduled_order':i} for i,rid in enumerate(['first','second'])]
            (directory/'order.json').write_text(json.dumps(units))
            with patch.object(full,'verify'),patch.object(full,'sol_preflight',side_effect=ConnectionError('backend unavailable')) as check,patch.object(full,'status',return_value={}),patch.object(full,'collect_unit') as collect:
                with self.assertRaisesRegex(RuntimeError,'restart resumes'):
                    full.run(directory,'sol',False,None)
            self.assertEqual(check.call_count,1)
            collect.assert_not_called()
            self.assertEqual(list((base/'runs').iterdir()),[])


if __name__=='__main__':unittest.main()
