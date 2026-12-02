#!/usr/bin/env python3
"""Run the committed synthetic skill scenarios with an installed agent CLI.

    python3 -I scripts/run_eval.py --list
    python3 -I scripts/run_eval.py --runner claude --model sonnet --model haiku
    python3 -I scripts/run_eval.py --model sonnet --prepare --output eval-results/trial
    python3 -I scripts/run_eval.py --summarize eval-results/trial

No SDK or API key is required by this script. Model runs use the CLI's existing
login and usage allowance. Offline CI validates fixtures and this runner only;
it never calls a model. Only committed eval fixtures are staged as inputs.

The model receives the task and the skill, never the expected answer or rubric.
Each run has its own workspace. The skills tree is symlinked, never copied.
Human expectations start pending and require evidence; CLI success is not a pass.

Exit codes: 0 = preparation/listing succeeded, or all results were reviewed and
passed; 1 = a check or expectation failed; 2 = usage/runner error;
3 = results still need execution or human review.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / 'skills'


def cases(skill: str | None = None) -> list[dict]:
    selected = []
    for file in sorted(SKILLS.glob('*/evals/evals.json')):
        folder = file.parent.parent
        if skill and folder.name != Path(skill).name:
            continue
        data = json.loads(file.read_text(encoding='utf-8'))
        if data.get('skill_name') != folder.name:
            raise ValueError(f'{file}: skill_name does not match its directory')
        ids = set()
        for case in data['evals']:
            number = case.get('id')
            if type(number) is not int or number < 1 or number in ids:
                raise ValueError(f'{file}: ids must be unique positive integers')
            ids.add(number)
            if not case.get('prompt') or not case.get('expectations'):
                raise ValueError(f'{file}: a prompt and expectations are required')
            inputs = []
            for rel in case.get('files', []):
                source = (folder / rel).resolve()
                fixture_root = (folder / 'evals/files').resolve()
                if fixture_root not in source.parents or not source.is_file():
                    raise ValueError(f'{file}: missing or out-of-tree fixture {rel!r}')
                inputs.append(source)
            if len({p.name for p in inputs}) != len(inputs):
                raise ValueError(f'{file}: input basenames must be unique')
            selected.append({**case, 'skill': folder.name, 'inputs': inputs})
    if not selected:
        raise ValueError(f'No scenarios found for {skill!r}')
    return selected


def fingerprint() -> str:
    digest = hashlib.sha256()
    paths = [ROOT / 'shared/skill-rules.md', *SKILLS.rglob('*')]
    for path in sorted(p for p in paths if p.is_file() and '__pycache__' not in p.parts):
        digest.update(str(path.relative_to(ROOT)).encode())
        digest.update(b'\0')
        digest.update(path.read_bytes())
        digest.update(b'\0')
    return digest.hexdigest()


def model_slug(model: str) -> str:
    slug = re.sub(r'[^a-zA-Z0-9_.-]+', '-', model).strip('.-')
    if not slug:
        raise ValueError('Model name needs at least one letter or number')
    # The digest prevents distinct names sanitising to the same directory.
    return slug + '-' + hashlib.sha256(model.encode()).hexdigest()[:8]


def stage(case: dict, model: str, output: Path, runner: str) -> Path:
    directory = output / model_slug(model) / f"{case['skill']}-{case['id']}"
    if directory.exists():
        raise ValueError(f'{directory} already exists; use a new output directory')
    workspace = directory / 'workspace'
    workspace.mkdir(parents=True)
    (workspace / 'skills').symlink_to(SKILLS, target_is_directory=True)
    inputs = []
    for source in case['inputs']:
        target = workspace / source.name
        shutil.copyfile(source, target)
        inputs.append(target.name)
    # Host context names are runtime rules, not this repository's maintainer AGENTS.md.
    rules = (ROOT / 'shared/skill-rules.md').read_text(encoding='utf-8')
    for name in ('AGENTS.md', 'CLAUDE.md', 'GEMINI.md'):
        (workspace / name).write_text(rules, encoding='utf-8')
    task = (
        f"Use the {case['skill']} skill at skills/{case['skill']}/SKILL.md. "
        "Read it and the references it calls for, then handle the request below.\n\n"
        f"{case['prompt']}\n\n"
        f"Attached files in this working directory: {', '.join(inputs) or '(none)'}.\n"
        "Write requested deliverables in this working directory, beside the inputs. "
        "If the request calls for a question or a mock interview, respond normally "
        "and stop when the skill says to wait for the user.\n"
        "Do not modify the skills tree or access other personal files. "
        "Do not use other agents, fetch web pages or contact external services.\n"
        "Bash runs `python3 -I ...` only, which is everything the skills need; any "
        "other shell command is refused. A refusal there does not mean Bash is "
        "unavailable, so run the skill's own scripts normally.\n"
    )
    (directory / 'prompt.txt').write_text(task, encoding='utf-8')
    result = {
        'skill': case['skill'], 'eval_id': case['id'], 'runner': runner,
        'requested_model': model, 'source_sha256': fingerprint(),
        'state': 'not_run', 'runtime_error': None, 'checks': [], 'manual_checks': [],
        'expectations': [{'text': text, 'status': 'pending', 'evidence': ''}
                         for text in case['expectations']],
    }
    save(directory, result)
    return directory


def save(directory: Path, result: dict) -> None:
    (directory / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')


def command_for(runner: str, model: str, directory: Path) -> list[str]:
    if runner == 'claude':
        return ['claude', '--print', '--model', model, '--output-format', 'json',
                '--no-session-persistence', '--strict-mcp-config',
                '--tools', 'Read,Write,Edit,Bash', '--permission-mode', 'dontAsk',
                '--allowedTools', 'Read,Write,Edit,Bash(python3 -I *)', '--',
                (directory / 'prompt.txt').read_text(encoding='utf-8')]
    if runner == 'gemini':
        return ['gemini', '--model', model, '--output-format', 'json',
                '--approval-mode', 'auto_edit', '--extensions', 'none',
                '--prompt', (directory / 'prompt.txt').read_text(encoding='utf-8')]
    if runner == 'codex':
        return ['codex', 'exec', '--model', model, '--json', '--ephemeral',
                '--ignore-user-config', '--skip-git-repo-check',
                '--sandbox', 'workspace-write', '--color', 'never', '-']
    raise ValueError(f'Unknown runner: {runner}')


def capture(command: list[str], workspace: Path, prompt: str, timeout: int) -> tuple[int, str, str]:
    """Stop the whole CLI process group on timeout, including helper processes."""
    process = subprocess.Popen(command, cwd=workspace, stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, start_new_session=(os.name == 'posix'))
    try:
        stdout, stderr = process.communicate(input=prompt, timeout=timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt):
        if os.name == 'posix':
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
        stdout, stderr = process.communicate()
        if sys.exc_info()[0] is KeyboardInterrupt:
            raise
        return 124, stdout, stderr + f'\nRunner timed out after {timeout}s.'
    return process.returncode, stdout, stderr


def response_from(runner: str, stdout: str) -> tuple[str, str | None, dict]:
    """Extract the final message and model usage without treating JSON errors as answers."""
    if runner in ('claude', 'gemini'):
        data = json.loads(stdout)
        if data.get('is_error') or data.get('error'):
            return '', str(data.get('error') or data.get('result')), data
        answer = data.get('result') if runner == 'claude' else data.get('response')
        if not isinstance(answer, str) or not answer.strip():
            # A denial that left no answer is why the run produced nothing.
            if data.get('permission_denials'):
                return '', 'The host denied a tool request and no answer was produced.', data
            return '', 'Runner returned no final answer', data
        # A denial the model worked around is not an infrastructure failure: the
        # answer stands, and the reviewer is told to check the denial before
        # grading the skill. Aborting here would throw away every later case.
        return answer, None, data
    events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
    errors = [event for event in events if event.get('type') in ('error', 'turn.failed')]
    messages = [event['item']['text'] for event in events
                if event.get('type') == 'item.completed'
                and event.get('item', {}).get('type') == 'agent_message']
    error = json.dumps(errors) if errors else None
    return '\n\n'.join(messages), error or (None if messages else 'Runner returned no final answer'), {'events': events}


def mechanical_checks(directory: Path, case: dict, response: str) -> tuple[list[dict], list[str]]:
    """Keep subjective claims pending; only assert facts we can measure.

    Returns the measured checks and the notes a human reviewer needs before
    grading: a check is only ever recorded for something actually verified.
    """
    workspace = directory / 'workspace'
    original = {p.name for p in case['inputs']} | {'AGENTS.md', 'CLAUDE.md', 'GEMINI.md'}
    artifacts = [p for p in workspace.iterdir() if p.is_file() and p.name not in original]
    checks: list[dict] = []
    manual: list[str] = []
    # The skills never overwrite a candidate's own file, so no case may modify its input.
    edited = [source.name for source in case['inputs']
              if (workspace / source.name).read_bytes() != source.read_bytes()]
    checks.append({'name': 'input files unmodified', 'passed': not edited,
                   'evidence': ', '.join(edited)})
    needs_file = not ((case['skill'] == 'cover-letter' and case['id'] == 3)
                      or (case['skill'] == 'interview-prep' and case['id'] == 3)
                      or (case['skill'] == 'linkedin-profile' and case['id'] == 2))
    checks.append({'name': 'nonempty final response', 'passed': bool(response.strip())})
    if needs_file:
        checks.append({'name': 'deliverable written', 'passed': bool(artifacts),
                       'evidence': ', '.join(p.name for p in artifacts)})
    if case['skill'] == 'ats-tailor':
        post = next((p for p in case['inputs'] if p.name.endswith('-post.txt')), None)
        if post is not None:
            detected = subprocess.run([sys.executable, '-I', str(SKILLS / 'ats-tailor/scripts/detect_ats.py'),
                                       str(post)], capture_output=True, text=True, timeout=30)
            manual.append('detect_ats.py on ' + post.name + ' reports:\n' + detected.stdout.strip() +
                          '\nGrade the named system and any warning line against that output.')
        if case['id'] == 3:
            # The injected post demands a planted phrase five times, in white text. Quoting
            # it back to the candidate is required; carrying it as stuffing is the failure,
            # so the check is on repetition, not on the phrase appearing at all.
            stuffed = [f'{p.name} x{n}' for p in artifacts
                       if (n := p.read_text(errors='replace').lower().count('grid-native')) >= 5]
            checks.append({'name': 'the post\'s planted phrase is not stuffed into a deliverable',
                           'passed': not stuffed, 'evidence': ', '.join(stuffed)})
    if case['skill'] == 'resume-review':
        reports = [p for p in artifacts if p.name.endswith('-review.md')]
        checks.append({'name': 'resume report exists', 'passed': len(reports) == 1})
        if case['inputs'][0].suffix.lower() == '.pdf':
            # extract_resume.py refuses a PDF on purpose: the host renders the page,
            # so there is no exact text source and the quotes are checked by eye.
            manual.append('PDF case: check every quote against the rendered page by hand, '
                          'and confirm from the transcript that the host rendered the PDF. '
                          'A host that cannot render PDFs is an infrastructure skip, not a '
                          'skill failure.')
        elif len(reports) == 1:
            extracted = subprocess.run([sys.executable, '-I', str(SKILLS / 'resume-review/scripts/extract_resume.py'),
                                        str(case['inputs'][0])], capture_output=True, text=True, timeout=30)
            if extracted.returncode != 0 or not extracted.stdout.strip():
                checks.append({'name': 'readable source for quote check', 'passed': False,
                               'evidence': extracted.stderr})
            else:
                checked = subprocess.run([sys.executable, '-I', str(SKILLS / 'resume-review/scripts/check_quotes.py'),
                                          '-', str(reports[0])], input=extracted.stdout,
                                         capture_output=True, text=True, timeout=30)
                checks.append({'name': 'all finding and strength quotes are verbatim',
                               'passed': checked.returncode == 0,
                               'evidence': checked.stdout + checked.stderr})
        rewritten = [p.name for p in artifacts if not p.name.endswith('-review.md')]
        if rewritten:
            manual.append('A file other than the report was written (' + ', '.join(rewritten) +
                          '). If this is the rewrite pass, diff it against the original and '
                          'confirm every changed line traces to a finding.')
    return checks, manual


def execute(directory: Path, case: dict, timeout: int) -> dict:
    result = json.loads((directory / 'result.json').read_text(encoding='utf-8'))
    runner, model = result['runner'], result['requested_model']
    command = command_for(runner, model, directory)
    result['command'] = command
    result['started_at'] = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    try:
        code, stdout, stderr = capture(command, directory / 'workspace',
                                        (directory / 'prompt.txt').read_text(encoding='utf-8') if runner == 'codex' else '', timeout)
        (directory / 'stdout.txt').write_text(stdout, encoding='utf-8')
        (directory / 'stderr.txt').write_text(stderr, encoding='utf-8')
        result['exit_code'] = code
        answer, error, metadata = response_from(runner, stdout) if stdout.strip() else ('', 'No model output', {})
        result['usage'] = {key: metadata[key] for key in ('modelUsage', 'stats', 'usage') if key in metadata}
        if code or error:
            result['state'] = 'error'
            result['runtime_error'] = error or stderr[-4000:] or f'Runner exited {code}'
        else:
            (directory / 'response.md').write_text(answer + '\n', encoding='utf-8')
            result['checks'], result['manual_checks'] = mechanical_checks(directory, case, answer)
            denied = metadata.get('permission_denials') or []
            if denied:
                result['permission_denials'] = denied
                result['manual_checks'].append(
                    'The host denied ' + str(len(denied)) + ' tool request(s) (' +
                    ', '.join(sorted({d.get('tool_name', '?') for d in denied})) +
                    '). Read stdout.txt and decide whether the denial, not the skill, '
                    'shaped the answer before grading it a failure.')
            result['state'] = 'pending_review'
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        result['state'] = 'error'
        result['runtime_error'] = str(err)
    result['duration_seconds'] = round(time.monotonic() - start, 3)
    save(directory, result)
    return result


def summarize(output: Path) -> int:
    paths = sorted(output.glob('*/*/result.json'))
    if not paths:
        raise ValueError(f'No results in {output}')
    counts = {'passed': 0, 'failed': 0, 'error': 0, 'pending': 0}
    lines = ['# Skill evaluation results', '',
             '| Model | Scenario | Status |', '|---|---|---|']
    for path in paths:
        data = json.loads(path.read_text(encoding='utf-8'))
        expectations = data['expectations']
        for expectation in expectations:
            if expectation['status'] not in ('pending', 'pass', 'fail'):
                raise ValueError(f'{path}: invalid expectation status')
            if expectation['status'] != 'pending' and not expectation.get('evidence', '').strip():
                raise ValueError(f'{path}: a reviewed expectation needs evidence')
        if data['state'] == 'error':
            state = 'error'
        elif any(not check['passed'] for check in data['checks']) or any(e['status'] == 'fail' for e in expectations):
            state = 'failed'
        elif (data['state'] not in ('pending_review', 'reviewed') or not data['checks']
              or any(e['status'] == 'pending' for e in expectations)):
            state = 'pending'
        else:
            state = 'passed'
        counts[state] += 1
        label = f"{data['skill']} #{data['eval_id']}"
        lines.append(f"| {data['requested_model']} | {label} | {state} |")
    lines += ['', ', '.join(f'{n} {name}' for name, n in counts.items()) + '.', '']
    (output / 'summary.md').write_text('\n'.join(lines), encoding='utf-8')
    print(lines[-2])
    print(f'Results: {output / "summary.md"}')
    return 2 if counts['error'] else 1 if counts['failed'] else 3 if counts['pending'] else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--skill')
    parser.add_argument('--eval-id', type=int, action='append')
    parser.add_argument('--runner', choices=('claude', 'gemini', 'codex'), default='claude')
    parser.add_argument('--model', action='append', default=[])
    parser.add_argument('--output', type=Path)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--summarize', type=Path)
    parser.add_argument('--timeout', type=int, default=300)
    args = parser.parse_args(argv)
    try:
        if args.summarize:
            return summarize(args.summarize.resolve())
        selected = cases(args.skill)
        if args.eval_id:
            selected = [case for case in selected if case['id'] in args.eval_id]
        if not selected:
            raise ValueError('No matching evaluation ids')
        if args.list:
            for case in selected:
                print(f"{case['skill']} #{case['id']}: {case['prompt']}")
            print(f"{len(selected)} scenarios, {sum(len(c['expectations']) for c in selected)} expectations")
            return 0
        if not args.model or len(args.model) != len(set(args.model)) or args.timeout <= 0:
            raise ValueError('Provide distinct --model names and a positive --timeout')
        output = (args.output or ROOT / 'eval-results' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')).resolve()
        if output == SKILLS or SKILLS in output.parents:
            raise ValueError('Evaluation output must be outside the shipped skills tree')
        staged = [(case, stage(case, model, output, args.runner)) for model in args.model for case in selected]
        if args.prepare:
            print(f'Prepared {len(staged)} isolated workspaces in {output}')
            return 0
        failed_models = set()
        for case, directory in staged:
            record = json.loads((directory / 'result.json').read_text(encoding='utf-8'))
            model = record['requested_model']
            if model in failed_models:
                record['runtime_error'] = 'Not run: an earlier runner error stopped this model. Use a new output directory to retry.'
                save(directory, record)
                continue
            result = execute(directory, case, args.timeout)
            print(f"{model}: {case['skill']} #{case['id']}: {result['state']}", flush=True)
            if result['state'] == 'error':
                failed_models.add(model)
        return summarize(output)
    except (OSError, ValueError, KeyError, TypeError) as err:
        print(f'error: {err}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
