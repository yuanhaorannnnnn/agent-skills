from __future__ import annotations

import json
from datetime import datetime
from zoneinfo import ZoneInfo
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import run_monthly_harness_eval as monthly


class MonthlyEvalTests(unittest.TestCase):
    def setUp(self):
        model = patch.object(monthly, 'configured_model', return_value='gpt-6.1-sol')
        model.start()
        self.addCleanup(model.stop)

    def test_run_manifest_preserves_model_after_upgrade(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "manifest.json").write_text(json.dumps({"model": "gpt-6.1-sol"}))
            (directory / 'manifest.json').write_text(json.dumps({'model': 'gpt-6-sol'}))
            self.assertEqual(monthly.model_for_run(directory), 'gpt-6-sol')

    def test_missing_run_manifest_does_not_use_current_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                monthly.model_for_run(Path(tmp))

    def test_explicit_model_is_propagated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(monthly, 'ROOT', root), patch.object(monthly.subprocess, 'check_output', side_effect=OSError):
                self.assertEqual(monthly.main('gpt-7-sol'), 1)
            manifest = next((root / '.eval/monthly').glob('*/manifest.json'))
            self.assertEqual(json.loads(manifest.read_text())['model'], 'gpt-7-sol')
            self.assertIn('gpt-7-sol', (manifest.parent / 'report.md').read_text())

    def test_blind_grading_cannot_override_failed_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "manifest.json").write_text(json.dumps({"model": "gpt-6.1-sol"}))
            arms = {a: {'returncode': 0, 'response': 'answer', 'artifact_pass': False,
                        'artifact_checks': [{'passed': False}]} for a in ('baseline', 'skill')}
            report = {'cases': [{'id': 1, 'prompt': 'task', 'expected_output': 'oracle', **arms}]}
            (directory / 'execute.json').write_text(json.dumps(report))
            scores = {'cases': [{'id': 'execute:1', **{label: {'verdict': 'pass', 'reason': 'judge claim'}
                                                      for label in ('A', 'B')}}]}
            with patch.dict('os.environ', {'CODEX_HOME': tmp + '/custom-auth'}), patch.object(monthly, 'run_arm', return_value={'returncode': 0, 'response': json.dumps(scores)}) as call:
                grading = monthly.grade(directory)
            self.assertEqual(call.call_args.args[1], directory / "custom-auth/auth.json")
            prompt = call.call_args.args[3]
            self.assertNotIn('"baseline"', prompt)
            self.assertNotIn('"skill"', prompt)
            self.assertEqual(grading['scores']['cases'][0]['A']['verdict'], 'fail')
            self.assertEqual(grading['scores']['cases'][0]['B']['verdict'], 'fail')
            self.assertEqual(len(grading['disputes']), 2)
            self.assertEqual(grading['raw_scores']['cases'][0]['A']['verdict'], 'pass')
            monthly.write_report(directory, grading)
            self.assertIn('真实人工介入', (directory / 'report.md').read_text())

    def test_blind_input_withholds_arm_paths_and_preserves_raw_logs(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "manifest.json").write_text(json.dumps({"model": "gpt-6.1-sol"}))
            arms = {arm: {'returncode': 0, 'response': 'reader-visible answer',
                          'artifact_checks': [],
                          'command_executions': [{'command': f'cat /tmp/skill-ab-{arm}-secret/home/.agents/skills/paperwork/SKILL.md',
                                                  'exit_code': 0}]}
                    for arm in ('baseline', 'skill')}
            report = {'cases': [{'id': 1, 'prompt': 'task', 'expected_output': 'oracle', **arms}]}
            source = directory / 'execute.json'
            raw = json.dumps(report)
            source.write_text(raw)
            scores = {'cases': [{'id': 'execute:1', **{label: {'verdict': 'pass', 'reason': 'ok'}
                                                      for label in ('A', 'B')}}]}
            with patch.object(monthly, 'run_arm', return_value={'returncode': 0, 'response': json.dumps(scores)}) as call:
                grading = monthly.grade(directory)
            judge_input = (directory / 'judge-input.json').read_text()
            for text in (judge_input, call.call_args.args[3]):
                self.assertNotIn('skill-ab-baseline', text)
                self.assertNotIn('skill-ab-skill', text)
                self.assertNotIn('command_executions', text)
            self.assertEqual(source.read_text(), raw)
            self.assertEqual(set(grading['mapping']['execute:1'].values()), {'baseline', 'skill'})
            self.assertEqual(json.loads(judge_input)[0]['answers']['A']['response'], 'reader-visible answer')

    def test_suite_preserves_scoped_source_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            names = ['scripts/run_skill_ab_eval.py', 'scripts/run_monthly_harness_eval.py',
                     'tests/test_skill_ab_eval.py', 'tests/test_monthly_harness_eval.py',
                     'references/model-skill-ab-eval.md', 'skills/execute/SKILL.md',
                     'skills/execute/evals/evals.json', *monthly.TELEMETRY_SOURCES]
            for name in names:
                p = root / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text('source snapshot')
            arm = {'returncode': 0, 'response': 'answer', 'artifact_checks': [], 'artifact_pass': None}
            def fake_run(command, **kwargs):
                self.assertEqual(command[command.index('--model') + 1], 'gpt-7-sol')
                output = Path(command[command.index('--output') + 1])
                output.write_text(json.dumps({'cases': [{'id': 1, 'prompt': 'task',
                    'expected_output': 'oracle', 'baseline': arm, 'skill': arm}]}))
                return monthly.subprocess.CompletedProcess(command, 0)
            score = {'cases': [{'id': 'execute:1', **{label: {'verdict': 'pass', 'reason': 'ok'}
                        for label in ('A', 'B')}}]}
            with patch.object(monthly, 'ROOT', root), patch.object(monthly, 'SKILLS', ('execute',)), \
                    patch.object(monthly.subprocess, 'check_output', return_value='fixture') as check, \
                    patch.object(monthly.subprocess, 'run', side_effect=fake_run), \
                    patch.object(monthly, 'run_arm', return_value={'returncode': 0, 'response': json.dumps(score)}):
                self.assertEqual(monthly.main('gpt-7-sol'), 0)
            directory = next((root / '.eval/monthly').iterdir())
            self.assertEqual((directory / 'sources/scripts/run_monthly_harness_eval.py').read_text(), 'source snapshot')
            self.assertTrue(any(c.args[0][:3] == ['git', 'diff', 'HEAD'] for c in check.call_args_list))
            self.assertTrue((directory / 'report.md').is_file())
            self.assertEqual(json.loads((directory / 'grading.json').read_text())['model'], 'gpt-7-sol')

    def test_initialization_failure_leaves_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(monthly, 'ROOT', root), patch.object(monthly.subprocess,
                    'check_output', side_effect=FileNotFoundError('codex absent')):
                self.assertEqual(monthly.main(), 1)
            dirs = list((root / '.eval/monthly').iterdir())
            self.assertEqual(len(dirs), 1)
            self.assertTrue((dirs[0] / 'report.md').is_file())
            self.assertEqual(json.loads((dirs[0] / 'manifest.json').read_text())['error'], 'initialization_failed')

    def test_judge_missing_cases_is_not_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "manifest.json").write_text(json.dumps({"model": "gpt-6.1-sol"}))
            report = {'cases': [{'id': 1, 'prompt': 'task', 'expected_output': 'oracle',
                       **{a: {'returncode': 0, 'response': 'answer', 'artifact_checks': []}
                          for a in ('baseline', 'skill')}}]}
            (directory / 'codify.json').write_text(json.dumps(report))
            bad_outputs = [
                {"cases": []},
                {"cases": [{"id": "codify:1", "A": {"verdict": "pass"}, "B": {"verdict": "pass"}}]},
            ]
            for output in bad_outputs:
                with self.subTest(output=output), patch.object(monthly, 'run_arm', return_value={
                        'returncode': 0, 'response': json.dumps(output)}):
                    grading = monthly.grade(directory)
                self.assertIsNone(grading['scores'])
                self.assertEqual(grading['error'], 'judge_output_invalid')

    def test_telemetry_uses_previous_shanghai_month_and_no_private_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'events.jsonl'
            def event(timestamp, **extra):
                return {'skill': 'breach', 'outcome': 'pass', 'timestamp': timestamp, **extra}
            events = [
                event('2026-08-31T15:59:59+00:00'),  # before September in Shanghai
                event('2026-08-31T16:00:00+00:00', route='general-page',
                      expected_route='discussion-digest', steps={'render': 'pending'}, prompt='PRIVATE'),
                event('2026-09-30T15:59:59+00:00'),  # legacy event, within September
                event('2026-09-30T16:00:00+00:00'),  # October start: excluded
                event('2026-09-01T00:00:00'),  # no timezone: excluded with warning
                event('invalid'),
            ]
            path.write_text('\n'.join(json.dumps(row) for row in events) + '\npartial')
            summary = monthly.collect_telemetry(datetime(2026, 10, 1, 3, tzinfo=ZoneInfo('Asia/Shanghai')), path)
            self.assertEqual(summary['period'], '2026-09')
            data = summary['skills']['breach']
            self.assertEqual(data['outcomes'], {'breach:pass': 2})
            self.assertEqual(data['routes']['breach:unobserved'], 1)
            self.assertEqual(data['unknown_expectations'], 1)
            self.assertEqual(data['mismatches'], {'breach:discussion-digest->general-page': 1})
            self.assertEqual(data['invalid_timestamps'], 2)
            self.assertEqual(data['invalid_lines'], 1)
            self.assertNotIn('PRIVATE', json.dumps(summary))
            self.assertNotIn('partial', json.dumps(summary))
            self.assertEqual(summary['skills']['execute']['outcomes'], {})
            report = '\n'.join(monthly.telemetry_lines(summary))
            self.assertIn('| breach | 2 | 2 / 0 / 0 / 0 | 1/2 | 1 | 1 |', report)
            self.assertIn('步骤状态', report)

    def test_missing_telemetry_is_unmeasured_and_year_rollover_is_correct(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary = monthly.collect_telemetry(datetime(2027, 1, 1, tzinfo=ZoneInfo('Asia/Shanghai')),
                                               Path(tmp) / 'missing')
            self.assertEqual(summary['period'], '2026-12')
            self.assertEqual(summary['status'], 'missing')
            self.assertIn('未测', '\n'.join(monthly.telemetry_lines(summary)))

    def test_anomaly_cohorts_references_and_later_pass_are_only_clues(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'events.jsonl'
            def row(timestamp, outcome, **extra):
                return {'timestamp': timestamp, 'skill': 'execute', 'outcome': outcome, **extra}
            path.write_text('\n'.join(json.dumps(e) for e in [
                row('2026-10-01T00:00:00+08:00', 'blocked', route='direct',
                    steps={'validation': 'blocked', 'review': 'pending'}, artifacts=['/PRIVATE/task']),
                row('2026-10-01T01:00:00+08:00', 'pass', route='direct', steps={'review': 'pending'}),
                row('2026-10-01T02:00:00+08:00', 'error', route='direct', gate='gate-code'),
                row('2026-10-03T00:00:00+08:00', 'pass', artifacts=['/PRIVATE/task'], steps={'review': 'pass'}),
                row('2026-10-04T00:00:00+08:00', 'blocked', artifacts=['/PRIVATE/late']),
                row('2026-11-01T02:00:00+08:00', 'pass', artifacts=['/PRIVATE/late']),
                row('2026-11-01T04:00:00+08:00', 'pass', artifacts=['/PRIVATE/future']),
                row('2026-10-05T00:00:00+08:00', 'error', artifacts=['/PRIVATE/future']),
                row('2026-10-06T00:00:00', 'blocked'),
            ]) + '\nnot-json\n')
            summary = monthly.collect_telemetry(datetime(2026, 11, 1, 3, tzinfo=ZoneInfo('Asia/Shanghai')), path)
            data = summary['anomalies']['execute']
            self.assertEqual((data['events'], data['without_reference']), (5, 1))
            self.assertEqual((data['later_pass_clue'], data['no_later_pass_clue']), (2, 3))
            self.assertEqual(data['groups'][0], {'date': '2026-10-01', 'route': 'direct', 'events': 3})
            rendered = json.dumps(summary, ensure_ascii=False) + '\n'.join(monthly.telemetry_lines(summary))
            self.assertNotIn('/PRIVATE', rendered)
            self.assertIn('不能称已恢复', rendered)

    def test_anomaly_same_time_or_another_skill_is_not_recovery_clue(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'events.jsonl'
            events = [
                {'timestamp': '2026-10-01T00:00:00+08:00', 'skill': 'execute', 'outcome': 'error', 'artifacts': ['/same']},
                {'timestamp': '2026-10-01T00:00:00+08:00', 'skill': 'execute', 'outcome': 'pass', 'artifacts': ['/same']},
                {'timestamp': '2026-10-02T00:00:00+08:00', 'skill': 'breach', 'outcome': 'pass', 'artifacts': ['/same']},
                {'timestamp': '2026-10-03T00:00:00+08:00', 'skill': 'execute', 'outcome': 'pass', 'artifacts': ['/same'], 'steps': {'review': 'pending'}},
            ]
            path.write_text('\n'.join(json.dumps(e) for e in events))
            summary = monthly.collect_telemetry(datetime(2026, 11, 1, tzinfo=ZoneInfo('Asia/Shanghai')), path)
            self.assertEqual(summary['anomalies']['execute']['later_pass_clue'], 0)

    def test_eval_failure_report_still_includes_saved_telemetry(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "manifest.json").write_text(json.dumps({"model": "gpt-6.1-sol"}))
            log = directory / 'events.jsonl'
            log.write_text('')
            summary = monthly.collect_telemetry(datetime(2026, 10, 1, tzinfo=ZoneInfo('Asia/Shanghai')), log)
            (directory / 'telemetry-summary.json').write_text(json.dumps(summary))
            monthly.write_report(directory, {'scores': None})
            report = (directory / 'report.md').read_text()
            self.assertIn('Judge 未产生有效结果', report)
            self.assertIn('Skill 使用遥测 — 2026-09', report)
            self.assertIn('| sanitize | 0 |', report)

    def test_report_includes_baseline_vs_skill_cost_and_tok_per_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "manifest.json").write_text(json.dumps({"model": "gpt-6.2-sol"}))
            report_data = {
                'cases': [{
                    'id': 1, 'prompt': 'task', 'expected_output': 'oracle',
                    'baseline': {
                        'returncode': 0, 'response': 'a', 'artifact_pass': True, 'artifact_checks': [],
                        'elapsed_seconds': 10.5,
                        'usage': {'input_tokens': 1000, 'cached_input_tokens': 600, 'output_tokens': 200},
                    },
                    'skill': {
                        'returncode': 0, 'response': 'b', 'artifact_pass': True, 'artifact_checks': [],
                        'elapsed_seconds': 15.0,
                        'usage': {'input_tokens': 2000, 'cached_input_tokens': 1000, 'output_tokens': 400},
                    },
                }]
            }
            (directory / 'sanitize.json').write_text(json.dumps(report_data))
            grading = {
                'mapping': {'sanitize:1': {'A': 'baseline', 'B': 'skill'}},
                'scores': {'cases': [{'id': 'sanitize:1',
                                      'A': {'verdict': 'pass', 'reason': 'ok'},
                                      'B': {'verdict': 'fail', 'reason': 'bad'}}]},
            }
            monthly.write_report(directory, grading)
            text = (directory / 'report.md').read_text()
            self.assertIn('## 效能与成本对照（Baseline vs Skill）', text)
            self.assertIn('| sanitize | baseline | 1 / 0 / 0 | 1,000 | 400 | 200 | 10.5 | 1,200 |', text)
            self.assertIn('| sanitize | skill | 0 / 1 / 0 | 2,000 | 1,000 | 400 | 15.0 | N/A |', text)



if __name__ == '__main__':
    unittest.main()
