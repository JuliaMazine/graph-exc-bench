import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from experiment import ROOT, collect_unit, parse_codex, prepare, read, resolve_codex, status, verify_frozen


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name) / 'pilot'
        fixture = read(ROOT / 'configs/calibration.qwen14b.structured.json')
        fixture['repetitions'] = 1
        fixture['models'] = [dict(fixture['models'][0], id='qwen'), {
            'id': 'sol', 'provider': 'codex_cli', 'model_snapshot': 'gpt-6.1-sol',
            'reasoning_setting': 'high'}]
        self.fixture_config = Path(self.temp.name) / 'fixture-config.json'
        self.fixture_config.write_text(json.dumps(fixture))
        self.units = prepare(self.fixture_config, self.directory)
        self.config = read(self.directory / 'config.json')
        self.unit = next(u for u in self.units if u['model_id'] == 'qwen')
        self.environment = {'models': {'qwen': {'digest': 'test-digest'}}}

    def response(self, content='Ответ', **extra):
        return json.dumps({'model': 'qwen3:14b', 'done': True, 'done_reason': 'stop',
                           'message': {'content': content}, 'eval_count': 20,
                           'prompt_eval_count': 30, **extra}).encode()

    def test_preparation_is_reproducible_without_model_calls(self):
        self.assertEqual(len(self.units), 24)
        with patch('experiment.http', side_effect=AssertionError('Unexpected network')):
            again = prepare(self.fixture_config, Path(self.temp.name) / 'other')
        self.assertEqual(self.units, again)
        self.assertEqual(status(self.directory), {'pending': 24})
        with self.assertRaises(FileExistsError):
            prepare(self.fixture_config, self.directory)

    def test_frozen_requests_detect_tampering(self):
        verify_frozen(self.directory)
        next((self.directory / 'requests').iterdir()).write_text('{}')
        with self.assertRaisesRegex(ValueError, 'Frozen input changed'):
            verify_frozen(self.directory)

    def test_ollama_retains_original_and_never_repeats(self):
        raw = self.response()
        with patch('experiment.model_info', return_value=self.environment), patch(
                'experiment.http', return_value=raw) as http:
            result = collect_unit(self.directory, self.config, self.unit)
        self.assertEqual(result['collection_status'], 'collected')
        run = self.directory / 'runs' / self.unit['run_id']
        self.assertEqual((run / 'response.json').read_bytes(), raw)
        self.assertEqual((run / 'response.txt').read_text(), 'Ответ')
        self.assertEqual(read(run / 'assessment.json')['review_status'], 'pending')
        payload = http.call_args.args[2]
        self.assertTrue(payload['think'])
        self.assertNotIn('tools', payload)
        self.assertEqual(len(payload['messages']), 2)
        self.assertEqual(status(self.directory), {'pending': 23, 'collected': 1})
        with self.assertRaises(FileExistsError):
            collect_unit(self.directory, self.config, self.unit)

    def test_provider_retry_retains_each_attempt(self):
        failure = urllib.error.HTTPError('http://test', 503, 'Unavailable', {}, io.BytesIO(b'failed'))
        with patch('experiment.model_info', return_value=self.environment), patch(
                'experiment.http', side_effect=[failure, self.response()]) as http:
            result = collect_unit(self.directory, self.config, self.unit)
        self.assertEqual(http.call_count, 2)
        self.assertEqual(result['collection_status'], 'collected')
        self.assertNotIn('last_error', result)
        attempts = self.directory / 'runs' / self.unit['run_id'] / 'attempts'
        self.assertEqual((attempts / '01/http_error.txt').read_bytes(), b'failed')
        self.assertTrue((attempts / '02/response.json').exists())

    def test_empty_final_answer_retained_without_repair(self):
        raw = self.response(content='', done_reason='length')
        with patch('experiment.model_info', return_value=self.environment), patch(
                'experiment.http', return_value=raw) as http:
            result = collect_unit(self.directory, self.config, self.unit)
        self.assertEqual(http.call_count, 1)
        self.assertEqual(result['collection_status'], 'failed')
        self.assertEqual(result['finish_reason'], 'length')
        self.assertEqual((self.directory / 'runs' / self.unit['run_id'] /
                          'attempts/01/response.json').read_bytes(), raw)

    def test_codex_fresh_session_and_usage_capture(self):
        unit = next(u for u in self.units if u['model_id'] == 'sol')
        events = '\n'.join(json.dumps(event) for event in [
            {'type': 'thread.started', 'thread_id': 'test'},
            {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'Ответ'}},
            {'type': 'turn.completed', 'usage': {'input_tokens': 10, 'output_tokens': 5}}])

        def fake_run(command, **kwargs):
            self.assertEqual(list(Path(kwargs['cwd']).iterdir()), [])
            self.assertIn('--ignore-user-config', command)
            self.assertIn('shell_tool', command)
            self.assertIn('model_reasoning_effort="high"', command)
            self.assertNotIn(b'PREPARATION PREVIEW', kwargs['input'])
            Path(command[command.index('--output-last-message') + 1]).write_text('Ответ')
            return CompletedProcess(command, 0, events.encode(), b'')

        with patch('experiment.resolve_codex', return_value='/test/codex'), patch(
                'experiment.subprocess.run', side_effect=fake_run):
            result = collect_unit(self.directory, self.config, unit)
        self.assertEqual(result['collection_status'], 'collected')
        self.assertEqual(result['output_tokens'], 5)
        self.assertTrue(result['protocol_deviations'])
        self.assertIsNone(result['model_actual'])

    def test_codex_tool_activity_detected(self):
        raw = json.dumps({'type': 'item.completed', 'item': {
            'type': 'command_execution', 'command': 'python solution.py'}})
        _, calls, _, _ = parse_codex(raw)
        self.assertEqual(len(calls), 1)
        with self.assertRaises(json.JSONDecodeError):
            parse_codex('not an event')

    def test_nonfatal_codex_warning_is_not_tool_use(self):
        events = [
            {'type': 'item.completed', 'item': {'type': 'error', 'message': 'Code Mode disabled'}},
            {'type': 'turn.completed', 'usage': {'output_tokens': 10}},
        ]
        _, calls, usage, failed = parse_codex('\n'.join(json.dumps(e) for e in events))
        self.assertEqual(calls, [])
        self.assertFalse(failed)
        self.assertEqual(usage['output_tokens'], 10)
        self.assertTrue(parse_codex(json.dumps({'type': 'turn.failed'}))[3])

    def test_keyboard_interrupt_retains_explicit_status(self):
        with patch('experiment.model_info', return_value=self.environment), patch(
                'experiment.http', side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                collect_unit(self.directory, self.config, self.unit)
        run = self.directory / 'runs' / self.unit['run_id']
        self.assertEqual(read(run / 'metadata.json')['collection_status'], 'interrupted')
        self.assertEqual(read(run / 'attempts/01/error.json')['kind'], 'user_interrupt')

    def test_codex_detected_in_extension_without_path_entry(self):
        home = Path(self.temp.name)
        binary = home / '.vscode/extensions/openai.chatgpt-test/bin/linux-x86_64/codex'
        binary.parent.mkdir(parents=True)
        binary.write_text('#!/bin/sh\n')
        binary.chmod(0o755)
        with patch.dict('os.environ', {}, clear=True), patch('experiment.shutil.which', return_value=None), patch(
                'experiment.Path.home', return_value=home), patch(
                'experiment.platform.system', return_value='Linux'), patch(
                'experiment.platform.machine', return_value='x86_64'):
            self.assertEqual(resolve_codex(self.config), str(binary))

    def test_explicit_missing_codex_does_not_fall_back(self):
        with patch.dict('os.environ', {'CODEX_BIN': '/missing/codex'}), patch(
                'experiment.shutil.which', return_value=None):
            with self.assertRaisesRegex(ValueError, 'CODEX_BIN'):
                resolve_codex(self.config)


if __name__ == '__main__':
    unittest.main()
