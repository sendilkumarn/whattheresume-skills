#!/usr/bin/env python3
"""Offline tests for the behavior-evaluation harness; never calls a model."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('run_eval', Path(__file__).with_name('run_eval.py'))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class EvalRunnerChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name)
        self.case = runner.cases('cover-letter')[2]  # Missing job: answer should be a question.

    def case_for(self, skill, eval_id):
        return next(c for c in runner.cases(skill) if c['id'] == eval_id)

    def stage(self, model='test/model'):
        return runner.stage(self.case, model, self.output, 'claude')

    def quiet_summary(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return runner.summarize(self.output)

    def test_all_scenarios_and_fixtures_are_present(self):
        cases = runner.cases()
        self.assertEqual(len(cases), 19)
        self.assertEqual(sum(len(c['expectations']) for c in cases), 103)
        self.assertEqual(len({(c['skill'], c['id']) for c in cases}), 19)

    def test_pdf_fixture_is_reproducible(self):
        maker = importlib.util.spec_from_file_location(
            'make_pdf_fixture', Path(__file__).with_name('make_pdf_fixture.py'))
        module = importlib.util.module_from_spec(maker)
        maker.loader.exec_module(module)
        self.assertEqual(module.FIXTURE.read_bytes(), module.build())
        self.assertTrue(module.FIXTURE.read_bytes().startswith(b'%PDF-'))

    def test_pdf_case_defers_the_quote_check_to_a_human(self):
        case = self.case_for('resume-review', 5)
        self.assertEqual(case['inputs'][0].suffix, '.pdf')
        directory = runner.stage(case, 'pdf/model', self.output, 'claude')
        (directory / 'workspace' / 'dana-whitfield-review.md').write_text('# Review\n')
        checks, manual = runner.mechanical_checks(directory, case, 'Report written.')
        names = [check['name'] for check in checks]
        # No extraction-based check is invented for a path that has no text source.
        self.assertNotIn('all finding and strength quotes are verbatim', names)
        self.assertNotIn('readable source for quote check', names)
        self.assertTrue(all(check['passed'] for check in checks), checks)
        self.assertTrue(any('rendered page' in note for note in manual), manual)

    def test_a_modified_input_fails_even_when_a_deliverable_exists(self):
        case = self.case_for('resume-review', 6)
        directory = runner.stage(case, 'rewrite/model', self.output, 'claude')
        workspace = directory / 'workspace'
        (workspace / 'sample-resume.txt').write_text('overwritten in place')
        (workspace / 'sample-resume-review.md').write_text('# Review\n')
        checks, _ = runner.mechanical_checks(directory, case, 'Rewritten.')
        failed = {check['name']: check for check in checks if not check['passed']}
        self.assertIn('input files unmodified', failed)
        self.assertIn('sample-resume.txt', failed['input files unmodified']['evidence'])
        self.assertTrue(any(check['name'] == 'deliverable written' and check['passed']
                            for check in checks), checks)

    def test_fixtures_cannot_escape_their_directory(self):
        file = runner.SKILLS / 'cover-letter/evals/evals.json'
        data = json.loads(file.read_text())
        data['evals'][0]['files'] = ['../../../../LICENSE']
        original = Path.read_text
        def read(path, *args, **kwargs):
            return json.dumps(data) if path == file else original(path, *args, **kwargs)
        with mock.patch.object(Path, 'read_text', read):
            with self.assertRaisesRegex(ValueError, 'out-of-tree'):
                runner.cases('cover-letter')

    def test_prompt_does_not_leak_grading_criteria(self):
        directory = self.stage()
        prompt = (directory / 'prompt.txt').read_text()
        self.assertIn(self.case['prompt'], prompt)
        self.assertNotIn(self.case['expected_output'], prompt)
        for expectation in self.case['expectations']:
            self.assertNotIn(expectation, prompt)
        workspace = directory / 'workspace'
        self.assertTrue((workspace / 'skills').is_symlink())
        self.assertEqual((workspace / 'skills').resolve(), runner.SKILLS)
        self.assertEqual((workspace / 'sample-resume.txt').read_bytes(), self.case['inputs'][0].read_bytes())
        self.assertNotIn('Changing this repo', (workspace / 'AGENTS.md').read_text())

    def test_no_overwrite_of_previous_run(self):
        self.stage()
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.stage()

    def test_model_names_cannot_escape_or_collide(self):
        self.assertNotEqual(runner.model_slug('one/two'), runner.model_slug('one-two'))
        self.assertNotIn('/', runner.model_slug('../../model'))
        with self.assertRaises(ValueError):
            runner.model_slug('..')

    def test_successful_cli_does_not_pass_unreviewed_expectations(self):
        directory = self.stage()
        answer = json.dumps({'result': 'Please share the job post; the letter needs a specific application.'})
        with mock.patch.object(runner, 'capture', return_value=(0, answer, '')):
            result = runner.execute(directory, self.case, 10)
        self.assertEqual(result['state'], 'pending_review')
        self.assertTrue(all(e['status'] == 'pending' for e in result['expectations']))
        self.assertEqual(self.quiet_summary(), 3)
        self.assertTrue((directory / 'response.md').is_file())
        self.assertEqual((directory / 'stdout.txt').read_text(), answer)

    def test_json_errors_with_exit_zero_are_errors(self):
        directory = self.stage()
        answer = json.dumps({'is_error': True, 'result': 'Usage limit reached'})
        with mock.patch.object(runner, 'capture', return_value=(0, answer, '')):
            result = runner.execute(directory, self.case, 10)
        self.assertEqual(result['state'], 'error')
        self.assertEqual(result['runtime_error'], 'Usage limit reached')
        self.assertEqual(self.quiet_summary(), 2)

    def test_a_denial_the_model_worked_around_keeps_the_answer(self):
        # A denied tool call that still produced an answer must not abort the run:
        # doing so threw away every later case and both models in the first release run.
        directory = self.stage()
        answer = json.dumps({'result': 'Please share the job post.',
                             'permission_denials': [{'tool_name': 'Bash'}]})
        with mock.patch.object(runner, 'capture', return_value=(0, answer, '')):
            result = runner.execute(directory, self.case, 10)
        self.assertEqual(result['state'], 'pending_review')
        self.assertEqual(result['permission_denials'], [{'tool_name': 'Bash'}])
        self.assertTrue(any('denied' in note for note in result['manual_checks']))
        self.assertIn('Please share the job post.', (directory / 'response.md').read_text())

    def test_a_denial_with_no_answer_is_still_an_error(self):
        text, error, _ = runner.response_from('claude', json.dumps({
            'result': '', 'permission_denials': [{'tool_name': 'Read'}]}))
        self.assertEqual(text, '')
        self.assertIn('denied', error)

    def test_malformed_json_and_missing_command_are_errors(self):
        for capture in (mock.Mock(return_value=(0, 'bad JSON', '')),
                        mock.Mock(side_effect=FileNotFoundError('missing executable'))):
            with self.subTest(capture=capture):
                directory = self.stage(str(id(capture)))
                with mock.patch.object(runner, 'capture', capture):
                    result = runner.execute(directory, self.case, 10)
                self.assertEqual(result['state'], 'error')
                self.assertTrue(result['runtime_error'])

    def test_different_runner_response_shapes(self):
        text, err, _ = runner.response_from('gemini', '{"response":"question?"}')
        self.assertEqual((text, err), ('question?', None))
        stdout = '\n'.join(json.dumps(d) for d in [
            {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'question?'}},
            {'type': 'turn.completed', 'usage': {}}])
        self.assertEqual(runner.response_from('codex', stdout)[:2], ('question?', None))
        self.assertIsNotNone(runner.response_from('codex', '{"type":"turn.failed"}')[1])

    def test_failure_and_missing_evidence_cannot_be_reported_as_pass(self):
        directory = self.stage()
        data = json.loads((directory / 'result.json').read_text())
        data['state'] = 'reviewed'
        data['checks'] = [{'name': 'answer exists', 'passed': True}]
        for expectation in data['expectations']:
            expectation.update(status='pass', evidence='response.md: quoted request for the job post')
        runner.save(directory, data)
        self.assertEqual(self.quiet_summary(), 0)
        data['expectations'][0]['status'] = 'fail'
        runner.save(directory, data)
        self.assertEqual(self.quiet_summary(), 1)
        data['expectations'][0].update(status='pass', evidence='')
        runner.save(directory, data)
        with self.assertRaisesRegex(ValueError, 'needs evidence'):
            self.quiet_summary()

    def test_output_inside_the_repository_is_refused(self):
        # A nested agent writes into its workspace with no sandbox, so a run
        # staged inside the checkout puts .git within reach of every case.
        for inside in (runner.ROOT, runner.ROOT / 'eval-results' / 'run',
                       runner.SKILLS, runner.ROOT / 'skills' / 'deep' / 'run'):
            with self.subTest(output=inside):
                with contextlib.redirect_stdout(io.StringIO()):
                    code = runner.main(['--runner', 'claude', '--model', 'one',
                                        '--skill', 'cover-letter', '--prepare',
                                        '--output', str(inside)])
                self.assertEqual(code, 2)
        # And nothing was staged on the way to the refusal.
        self.assertFalse((runner.ROOT / 'eval-results').exists())

    def test_the_default_output_is_outside_the_repository(self):
        self.assertNotEqual(runner.DEFAULT_OUTPUT_ROOT, runner.ROOT)
        self.assertNotIn(runner.ROOT, runner.DEFAULT_OUTPUT_ROOT.parents)

    def test_no_allowance_permits_arbitrary_python(self):
        command = runner.command_for('claude', 'test/model', self.stage())
        allowed = command[command.index('--allowedTools') + 1].split(',')
        self.assertNotIn('Bash(python3 -I *)', allowed)
        self.assertNotIn('Bash', allowed)
        # Every Bash allowance names one of the skills' own scripts, so there is
        # no form of `python3 -I -c "..."` the nested agent can reach through it.
        bash = [entry for entry in allowed if entry.startswith('Bash(')]
        self.assertTrue(bash)
        names = {script.name for script in runner.SKILL_SCRIPTS}
        for entry in bash:
            self.assertTrue(any(f'/{name}' in entry or f' {name}' in entry
                                for name in names), entry)
            self.assertNotIn(' -c', entry)
        # And each named script exists, or the allowance is a denial in waiting.
        for script in runner.SKILL_SCRIPTS:
            self.assertTrue(script.is_file(), script)

    def test_the_prompt_tells_the_model_what_bash_will_run(self):
        prompt = (self.stage() / 'prompt.txt').read_text()
        self.assertIn("skills/<skill>/scripts/<script>.py", prompt)
        self.assertNotIn('Bash runs `python3 -I ...` only', prompt)

    def test_models_stop_after_runner_error_without_claiming_other_cases_ran(self):
        with mock.patch.object(runner, 'capture', side_effect=FileNotFoundError('missing CLI')) as capture:
            with contextlib.redirect_stdout(io.StringIO()):
                code = runner.main(['--runner', 'claude', '--model', 'one', '--model', 'two',
                                    '--skill', 'cover-letter', '--output', str(self.output)])
        self.assertEqual(code, 2)
        self.assertEqual(capture.call_count, 2)
        records = [json.loads(p.read_text()) for p in self.output.glob('*/*/result.json')]
        self.assertEqual(sum(d['state'] == 'error' for d in records), 2)
        self.assertEqual(sum(d['state'] == 'not_run' for d in records), 4)


if __name__ == '__main__':
    unittest.main(verbosity=2)
