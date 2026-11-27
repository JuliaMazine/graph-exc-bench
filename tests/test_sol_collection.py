import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from subprocess import CompletedProcess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import collect_sol as sol


class SolTests(unittest.TestCase):
    def test_schedule_collapses_settings_and_preserves_pairing(self):
        units = [dict(task_id=t, track=k, repetition=r, run_id=f'{t}.{k}.{r}')
                 for t in ['a', 'b'] for k in ['code', 'no_code'] for r in [1, 2]]
        reference = [dict(u, model_id=m) for u in reversed(units) for m in ['direct', 'thinking']]
        result = sol.matched_order(reference, units)
        self.assertEqual([u['run_id'] for u in result], [u['run_id'] for u in reversed(units)])
        self.assertEqual([u['scheduled_order'] for u in result], list(range(1, 9)))
        with self.assertRaises(ValueError):
            sol.matched_order(reference[:-2], units)

    def test_preflight_only_calls_codex(self):
        with tempfile.NamedTemporaryFile() as binary:
            with patch.object(sol, 'resolve_codex', return_value=binary.name), patch.object(sol.subprocess, 'run') as call:
                call.side_effect = [CompletedProcess([], 0, 'codex test', ''), CompletedProcess([], 0, '', 'Logged in using ChatGPT')]
                result = sol.preflight({})
                self.assertEqual(len(call.call_args_list), 2)
                self.assertIn('ChatGPT', result['login_status'])

    def test_worker_skips_existing_and_continues_after_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / 'runs' / 'existing').mkdir(parents=True)
            session = directory / 'session'
            session.mkdir()
            units = [dict(run_id=x) for x in ['existing', 'failed', 'next']]
            with patch.object(sol, 'verify_frozen', return_value={'collection': {'max_session_hours': 12}}), patch.object(sol, 'preflight', return_value={}), patch.object(sol, 'read', return_value=units), patch.object(sol, 'collect_unit') as collect, patch.object(sol, 'status', return_value={'failed': 1, 'collected': 2}):
                collect.side_effect = [{'collection_status': 'failed'}, {'collection_status': 'collected'}]
                sol.run(directory, session)
                self.assertEqual([c.args[2]['run_id'] for c in collect.call_args_list], ['failed', 'next'])


if __name__ == '__main__':
    unittest.main()
