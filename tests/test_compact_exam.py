import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import compact_exam as full
from experiment import read, codex_command


class CompactExamTests(unittest.TestCase):
    def test_prepare_freezes_all_eligible_tasks_and_exact_provider_pairs_without_calls(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(full,'http',side_effect=AssertionError('No model calls during preparation')), patch.object(full,'gpu_snapshot',side_effect=AssertionError('No hardware calls')), patch.object(full,'sol_preflight',side_effect=AssertionError('No login calls')):
            directory=Path(tmp)/'full'
            state=full.prepare(directory)
            ready=state['readiness']
            self.assertEqual((ready['target_tasks'],ready['eligible_tasks']),(48,47))
            self.assertEqual((ready['target_responses'],ready['scheduled_responses'],ready['blocked_responses']),(576,564,12))
            self.assertEqual([x['task_id'] for x in ready['blocked_tasks']],['g2025-e1-v2-q3'])
            self.assertEqual(len(state['conditions']),6)
            self.assertTrue(all(row['pending']==94 for row in state['conditions'].values()))
            order=read(directory/'order.json')
            for i in range(0,len(order),6):
                self.assertEqual(len({(u['task_id'],u['track'],u['repetition']) for u in order[i:i+6]}),1)
                self.assertEqual(len({u['condition'] for u in order[i:i+6]}),6)
            for u in order:
                if u['resolved_settings']['provider']=='ollama':
                    self.assertEqual(u['resolved_settings']['seed'],20261127)
            for task in ready['eligible_task_ids']:
                for track in ['code','no_code']:
                    for q,s in [('qwen_base','sol_base'),('qwen_check','sol_check'),('qwen_base','sol_medium')]:
                        a=directory/'conditions'/q/'requests'/f'{task}.{track}.json'
                        b=directory/'conditions'/s/'requests'/f'{task}.{track}.json'
                        self.assertEqual(a.read_bytes(),b.read_bytes())
            with self.assertRaisesRegex(ValueError,'blocked'):
                full.run(directory,'all',False,1)
            # Undetected input edits would invalidate a comparison; reject them.
            p=next((directory/'conditions/qwen_base/requests').glob('*.json'))
            p.write_text('{}')
            with self.assertRaises((ValueError,AssertionError)):full.verify(directory)

    def test_compact_design_has_one_repetition_and_only_selected_factors(self):
        c=read(full.CONFIG);d={x['id']:x for x in c['conditions']}
        self.assertEqual(set(d),{'qwen_base','qwen_check','qwen_direct','sol_base','sol_medium','sol_check'})
        self.assertEqual(c['repetitions'],1)
        self.assertEqual(c['repetition_seeds'],[20261127])
        self.assertEqual(len(c['contrasts']),6)
        self.assertEqual(c['interaction_contrasts'],[])
        for cid,key in [('qwen_direct','think'),('qwen_check',None)]:
            left={k:v for k,v in d['qwen_base']['model'].items() if k!='label'}
            right={k:v for k,v in d[cid]['model'].items() if k!='label'}
            self.assertEqual({k for k in left if left[k]!=right[k]},{key} if key else set())
        self.assertEqual(d['sol_medium']['model']['reasoning_setting'],'medium')
        self.assertEqual(d['sol_base']['model']['reasoning_setting'],'high')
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
