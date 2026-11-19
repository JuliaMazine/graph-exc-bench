import contextlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from experiment import ROOT, collect_unit, read, save, verify_frozen
from calibrate_qwen import prepare_calibration, preflight, resolved_config, run, wait_for_gpu


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name) / 'calibration'
        with patch('builtins.print'):
            self.units = prepare_calibration(ROOT / 'configs/calibration.qwen14b.structured.json', self.directory)
        self.config = read(self.directory / 'config.json')

    def test_complete_balanced_reproducible_schedule_without_network(self):
        self.assertEqual(len(self.units), 48)
        self.assertEqual(sum(u['model_id'] == 'thinking' for u in self.units), 24)
        with patch('experiment.http', side_effect=AssertionError('Unexpected network')), patch('builtins.print'):
            again = prepare_calibration(ROOT / 'configs/calibration.qwen14b.structured.json', Path(self.temp.name) / 'other')
        self.assertEqual(self.units, again)
        for index in range(0, 48, 4):
            block = self.units[index:index + 4]
            self.assertEqual(len({(u['task_id'], u['repetition']) for u in block}), 1)
            self.assertEqual({(u['model_id'], u['track']) for u in block}, {
                ('thinking', 'code'), ('thinking', 'no_code'), ('direct', 'code'), ('direct', 'no_code')})
            self.assertEqual(len({u['resolved_settings']['seed'] for u in block}), 1)
        self.assertEqual({u['resolved_settings']['seed'] for u in self.units}, {20261118, 20261119})

    def test_actual_collector_request_uses_direct_budget_and_second_seed(self):
        unit = next(u for u in self.units if u['model_id'] == 'direct' and u['repetition'] == 2)
        before = json.dumps(self.config, sort_keys=True)
        effective, model = resolved_config(self.config, unit)
        raw = json.dumps({'model': 'qwen3:14b', 'done': True, 'done_reason': 'stop',
                          'message': {'content': 'Ответ'}, 'eval_count': 12}).encode()
        info = {'models': {'direct': {'digest': 'test'}}}
        with patch('experiment.model_info', return_value=info), patch('experiment.http', return_value=raw) as http:
            result = collect_unit(self.directory, effective, unit)
        payload = http.call_args.args[2]
        self.assertFalse(payload['think'])
        self.assertEqual(payload['options']['seed'], 20261119)
        self.assertEqual(payload['options']['num_predict'], 8192)
        self.assertEqual(payload['options']['num_ctx'], 16384)
        self.assertEqual(result['settings_requested']['seed'], 20261119)
        self.assertEqual(result['input_mode'], 'structured')
        self.assertEqual(result['attachments'], [])
        request = read(self.directory / 'requests' / unit['request_file'])
        self.assertEqual(result['structured_input'], request['structured_input'])
        self.assertIn('objects', payload['messages'][1]['content'])
        self.assertFalse(any('images' in message for message in payload['messages']))
        self.assertEqual(json.dumps(self.config, sort_keys=True), before)

    def test_frozen_resolved_seed_cannot_be_edited(self):
        verify_frozen(self.directory)
        units = read(self.directory / 'order.json')
        units[0]['resolved_settings']['seed'] = 1
        (self.directory / 'order.json').write_text(json.dumps(units))
        with self.assertRaisesRegex(ValueError, 'Frozen input changed'):
            verify_frozen(self.directory)

    def test_preflight_confirms_context_without_generating_answer(self):
        running = {'models': [{'name': 'qwen3:14b', 'context_length': 32768, 'size': 1, 'size_vram': 1}]}
        with patch('calibrate_qwen.gpu_snapshot', return_value={'free_mib': 16000, 'utilization_percent': 0, 'compute_apps': []}), patch('calibrate_qwen.model_info', return_value={}), patch('calibrate_qwen.http', side_effect=[
                json.dumps({'done': True, 'done_reason': 'load', 'response': ''}).encode(),
                json.dumps(running).encode()]) as http:
            result = preflight(self.config)
        self.assertEqual(result['loaded_model']['context_length'], 32768)
        self.assertEqual(http.call_args_list[0].args[2]['prompt'], '')
        self.assertEqual(http.call_args_list[0].args[2]['options']['num_predict'], 0)

    def test_worker_continues_after_failure_without_fallbacks(self):
        session = self.directory / 'session'
        session.mkdir()
        calls = []

        def fake_collect(directory, config, unit):
            calls.append(unit['run_id'])
            (directory / 'runs' / unit['run_id']).mkdir()
            return {'collection_status': 'failed' if len(calls) == 1 else 'collected',
                    'finish_reason': 'length' if len(calls) == 1 else 'stop',
                    'output_tokens': 1, 'latency_seconds': 0.01}

        with patch('calibrate_qwen.preflight', return_value={'gpu_after_load': {'compute_apps': [
                {'server_identity': {'pid': 100, 'start_ticks': 200}}]}}), patch('calibrate_qwen.wait_for_gpu', return_value=True), patch(
                'calibrate_qwen.telemetry', side_effect=lambda *args: contextlib.nullcontext()), patch(
                'calibrate_qwen.collect_unit', side_effect=fake_collect), patch(
                'calibrate_qwen.report', return_value={}), patch('builtins.print'):
            run(self.directory, session)
        self.assertEqual(len(calls), 48)
        self.assertEqual(len(set(calls)), 48)
        self.assertFalse(any('fallback' in name for name in calls))

    def test_busy_gpu_blocks_model_load(self):
        with patch('calibrate_qwen.gpu_snapshot', return_value={'free_mib': 8000, 'utilization_percent': 96, 'compute_apps': []}), patch(
                'calibrate_qwen.http', side_effect=AssertionError('Model API must not be called')):
            with self.assertRaisesRegex(ValueError, 'GPU not ready'):
                preflight(self.config)

    def test_waiting_checks_gpu_before_model_operations(self):
        import time
        config = json.loads(json.dumps(self.config))
        config['collection']['gpu_guard']['idle_seconds'] = 0
        snapshots = [{'free_mib': 8000, 'utilization_percent': 96, 'compute_apps': []},
                     {'free_mib': 16000, 'utilization_percent': 0, 'compute_apps': []}]
        with patch('calibrate_qwen.gpu_snapshot', side_effect=snapshots), patch(
                'calibrate_qwen.http', side_effect=AssertionError('No model load during GPU wait')), patch(
                'calibrate_qwen.report'), patch('calibrate_qwen.time.sleep'), patch('builtins.print'):
            self.assertTrue(wait_for_gpu(config, self.directory, time.monotonic() + 60))


    def test_selected_structured_records_and_helper_are_frozen(self):
        manifest = read(self.directory / 'manifest.json')
        for task in self.config['pilot_task_ids']:
            self.assertIn(f'data/structured/tasks/{task}.json', manifest['source_hashes'])
        for path in ('scripts/structured_tasks.py', 'data/structured/manifest.json',
                     'scripts/calibrate_qwen.py', 'docs/calibration.md'):
            self.assertIn(path, manifest['source_hashes'])
        for path in (self.directory / 'requests').glob('*.json'):
            request = read(path)
            self.assertEqual(request['input_mode'], 'structured')
            self.assertEqual(request['attachments'], [])
            self.assertEqual(request['structured_input']['review_status'], 'ai_source_checked')
        # Alter only the file returned to the verifier, preserving the real dataset.
        import experiment
        original = experiment.local_file
        changed = Path(self.temp.name) / 'changed-record.json'
        changed.write_text('{}')
        record_path = f"data/structured/tasks/{self.config['pilot_task_ids'][0]}.json"
        def substitute(path, root):
            return changed if path == record_path else original(path, root)
        with patch('experiment.local_file', side_effect=substitute):
            with self.assertRaisesRegex(ValueError, 'Frozen input changed'):
                verify_frozen(self.directory)

    def test_legacy_calibration_input_is_rejected_before_preparation(self):
        config = json.loads(json.dumps(self.config))
        config['input_mode'] = 'text'
        path = Path(self.temp.name) / 'legacy.json'
        path.write_text(json.dumps(config))
        with self.assertRaisesRegex(ValueError, 'requires structured'):
            prepare_calibration(path, Path(self.temp.name) / 'legacy')

    def test_launcher_arguments_parse_without_running_model(self):
        import calibrate_qwen
        with patch('calibrate_qwen.Path.iterdir', return_value=iter([])), patch(
                'calibrate_qwen.subprocess.Popen') as process, patch('builtins.print'):
            process.return_value.pid = 12345
            calibrate_qwen.launch(self.directory)
        command = process.call_args.args[0]
        self.assertEqual(command[command.index('--directory') + 1], str(self.directory))
        with patch.object(sys, 'argv', [command[2]] + command[3:]), patch(
                'calibrate_qwen.run') as worker:
            calibrate_qwen.main()
        self.assertEqual(worker.call_args.args[0], self.directory.resolve())

    def test_generic_collector_cannot_bypass_calibration_settings_or_gpu_guard(self):
        import experiment
        with patch.object(sys, 'argv', ['experiment.py', 'collect', str(self.directory)]), patch(
                'experiment.preflight', side_effect=AssertionError('Must not call models')), patch(
                'sys.stderr'), self.assertRaises(SystemExit) as stopped:
            experiment.main()
        self.assertEqual(stopped.exception.code, 1)


    def test_desktop_activity_allowed_but_foreign_compute_always_blocked(self):
        from calibrate_qwen import gpu_available
        desktop = {'free_mib': 15500, 'utilization_percent': 38, 'compute_apps': []}
        self.assertTrue(gpu_available(self.config, desktop))
        foreign = dict(desktop, utilization_percent=1, compute_apps=[{'pid': 42}])
        self.assertFalse(gpu_available(self.config, foreign))
        own = dict(desktop, free_mib=2000, compute_apps=[{'pid': 42}])
        self.assertTrue(gpu_available(self.config, own, credit=13500, allowed_compute_pids={42}))
        self.assertFalse(gpu_available(self.config, own, credit=13500))
        self.assertFalse(gpu_available(self.config, dict(desktop, utilization_percent=80)))
        self.assertFalse(gpu_available(self.config, dict(desktop, free_mib=14000)))
        with self.assertRaisesRegex(ValueError, 'compute-process ownership'):
            gpu_available(self.config, {'free_mib': 16000, 'utilization_percent': 0})


    def test_context_reload_accepts_new_runner_only_under_same_server_identity(self):
        from calibrate_qwen import gpu_available
        server = {'pid': 100, 'start_ticks': 200}
        reloaded = {'free_mib': 2000, 'utilization_percent': 20,
                    'compute_apps': [{'pid': 999, 'server_identity': server}]}
        self.assertTrue(gpu_available(self.config, reloaded, credit=13500, allowed_server=server))
        self.assertFalse(gpu_available(self.config, reloaded, credit=13500))
        reused_pid = {'pid': 100, 'start_ticks': 201}
        self.assertFalse(gpu_available(self.config, reloaded, credit=13500, allowed_server=reused_pid))
        unknown = dict(reloaded, compute_apps=[{'pid': 999, 'server_identity': None}])
        self.assertFalse(gpu_available(self.config, unknown, credit=13500, allowed_server=server))


if __name__ == '__main__':
    unittest.main()
