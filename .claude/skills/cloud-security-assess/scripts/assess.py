#!/usr/bin/env python3
"""ThinkCNAP assessment helper: fetch the framework, review, submit, build the report.

  assess.py fetch  <framework.json>                      framework, plus saved scores when a token is set
  assess.py list   <framework.json> [--layer L] [--domain N] [--id ID]
  assess.py review <framework.json> <assessment.json>    scores and priorities, nothing is sent
  assess.py submit <framework.json> <assessment.json> --confirmed
  assess.py report <framework.json> <assessment.json> <report.html>

Environment: THINKCNAP_API_TOKEN (optional), THINKCNAP_URL (self-hosted instance).
Standard library only. The token is read from the environment and never printed.
"""
import argparse
import datetime
import json
import math
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

LAYERS = ['cloud', 'cluster', 'container', 'code']
LEVELS = {-2: 'Not applicable', -1: 'Not assessed', 0: 'No adoption', 1: 'Low adoption', 2: 'Medium adoption', 3: 'High adoption'}
FIELDS = ('initial', 'present', 'desired')
WEIGHT = {'low': 1, 'medium': 2, 'high': 3}
MAX_P0 = 10
PRIORITIES = ('P0', 'P1', 'P2')


def fail(message):
    sys.exit(f'error: {message}')


# ---------------------------------------------------------------- API

class NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect would carry the token to another address."""
    def redirect_request(self, *args):
        return None


def call(path, token=None, body=None):
    base = os.environ.get('THINKCNAP_URL', 'https://app.thinkcnap.org').rstrip('/')
    url = urllib.parse.urlsplit(base)
    if url.scheme != 'https' and url.hostname not in ('localhost', '127.0.0.1'):
        fail('THINKCNAP_URL must use https (http is allowed for localhost only)')
    headers = {'User-Agent': 'cloud-security-mindset', 'Accept': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    data = None
    if body is not None:
        headers['Content-Type'] = 'application/json'
        data = json.dumps(body).encode()
    request = urllib.request.Request(base + path, data=data, headers=headers)
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        try:
            detail = json.load(error).get('error', '')
        except ValueError:
            detail = ''
        raise RuntimeError(f'{path}: HTTP {error.code} {detail}'.strip()) from None
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        raise RuntimeError(f'{path}: {error}') from None


def token():
    return os.environ.get('THINKCNAP_API_TOKEN', '').strip() or None


def fetch(path):
    measures = []
    if token():
        for domain in call('/api/integrations/get-user-maturity', token())['domains']:
            for control in domain['controls']:
                for m in control['measures']:
                    measures.append(measure(domain['name'], control['code'], control['description'], control['layer'], m,
                                            m, [m[f'{f}_maturity'] for f in FIELDS]))
    else:
        defaults = call('/api/scoring/default')['measures']
        for domain in call('/api/controls')['security_domains']:
            for control in domain['security_controls']:
                for m in control['action_items']:
                    measures.append(measure(domain['name'], control['code'], control['text'], control['layer'], m,
                                            defaults.get(m['measure_id'], {}), [-1, -1, -1]))
    write_json(path, {'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
                      'saved_scores': bool(token()), 'measures': measures})
    counts = ', '.join(f"{layer} {sum(m['layer'] == layer for m in measures)}" for layer in LAYERS)
    saved = sum(has_baseline(m) for m in measures)
    print(f'{len(measures)} measures ({counts})')
    print(f'{saved} already scored on ThinkCNAP' if token() else 'no API token: saved scores are not loaded, nothing can be submitted')


def measure(domain, control, control_text, layer, m, weights, scores):
    # 0/0/0 is how older accounts store "nobody has scored this yet"
    if scores == [0, 0, 0]:
        scores = [-1, -1, -1]
    kind, _, title = m['measure'].partition(': ')
    return {'id': m['measure_id'], 'domain': domain, 'control': control, 'control_text': control_text, 'layer': layer,
            'kind': kind.lower() if title else '', 'title': (title or kind).strip(), 'comment': (m.get('comment') or '').strip(),
            'impact': weights.get('impact') or 'medium', 'effort': weights.get('effort') or 'medium',
            **dict(zip(FIELDS, scores))}


# ---------------------------------------------------------------- model

def has_baseline(m):
    return m['initial'] >= 0


def load(framework_path, assessment_path):
    """Merges the answers into the framework. Every measure gets a state: scored, na or todo."""
    framework, assessment = read_json(framework_path), read_json(assessment_path)
    answers = assessment.get('measures', {})
    unknown = sorted(set(answers) - {m['id'] for m in framework['measures']})
    if unknown:
        fail(f"measure ids not in the framework: {', '.join(unknown)}")
    for m in framework['measures']:
        a = answers.get(m['id'], {})
        m['answered'] = 'present' in a
        m['had_baseline'] = has_baseline(m)
        if m['answered']:
            check(m['id'], a)
            if a['present'] == -2:
                m.update(initial=-2, present=-2, desired=-2)
            else:
                m.update(initial=m['initial'] if m['had_baseline'] else a.get('initial', a['present']),
                         present=a['present'], desired=a['desired'])
        m['state'] = 'na' if m['present'] == -2 else 'scored' if min(m[f] for f in FIELDS) >= 0 else 'todo'
        m['title'] = a.get('title', m['title'])
        for key in ('finding', 'risk', 'action', 'evidence', 'skipped'):
            m[key] = str(a.get(key, '')).strip()
        m['override'] = a.get('priority')
    prioritize(framework['measures'])
    return assessment, framework['measures']


def check(measure_id, a):
    present = a['present']
    if type(present) is not int or present not in (-2, 0, 1, 2, 3):
        fail(f'{measure_id}: present must be 0 to 3, or -2 for not applicable; leave it out when the answer is unknown')
    if present == -2:
        return
    for field in ('desired', 'initial'):
        if field == 'initial' and field not in a:
            continue
        if type(a.get(field)) is not int or not 0 <= a[field] <= 3:
            fail(f'{measure_id}: {field} must be 0 to 3')
    if a.get('priority') not in (None, *PRIORITIES):
        fail(f'{measure_id}: priority must be P0, P1 or P2')


def prioritize(measures):
    """P0: high impact, nothing in place, at most MAX_P0. P1: other high impact. P2: the rest."""
    for m in measures:
        m['priority'] = None
    gaps = sorted((m for m in measures if m['state'] == 'scored' and m['desired'] > m['present']),
                  key=lambda m: (WEIGHT[m['effort']], -(m['desired'] - m['present']), -WEIGHT[m['impact']], m['id']))
    free = MAX_P0 - sum(m['override'] == 'P0' for m in gaps)
    for m in gaps:
        if m['override']:
            m['priority'] = m['override']
        elif m['impact'] == 'high' and m['present'] == 0 and free > 0:
            m['priority'] = 'P0'
            free -= 1
        else:
            m['priority'] = 'P1' if m['impact'] == 'high' else 'P2'


def roadmap(measures, priority):
    rows = [m for m in measures if m['priority'] == priority]
    # high-impact gaps with nothing in place that did not fit into P0 lead P1
    return sorted(rows, key=lambda m: (not (priority == 'P1' and m['present'] == 0), WEIGHT[m['effort']],
                                       m['present'] - m['desired'], m['id']))


def domain_score(measures, field):
    """Same formula as the 4C Radar on ThinkCNAP: average weighted by impact / effort, one decimal."""
    scored = [m for m in measures if m['state'] == 'scored']
    total = sum(WEIGHT[m['impact']] / WEIGHT[m['effort']] for m in scored)
    if not total:
        return 0
    value = sum(m[field] * WEIGHT[m['impact']] / WEIGHT[m['effort']] for m in scored) / total
    return math.floor(value * 10 + 0.5) / 10


def domains(measures):
    return list(dict.fromkeys(m['domain'] for m in measures))


# ---------------------------------------------------------------- commands

def show_list(path, layer, domain, measure_id):
    measures = read_json(path)['measures']
    names = domains(measures)
    if measure_id:
        m = next((m for m in measures if m['id'] == measure_id), None) or fail(f'no measure {measure_id}')
        print(json.dumps(m, indent=2, ensure_ascii=False))
        return
    if layer:
        measures = [m for m in measures if m['layer'] == layer]
    if domain:
        if not 1 <= domain <= len(names):
            fail(f'domain must be 1 to {len(names)}')
        measures = [m for m in measures if m['domain'] == names[domain - 1]]
    for number, name in enumerate(names, 1):
        rows = [m for m in measures if m['domain'] == name]
        if rows:
            print(f'\n{number}. {name}')
        for m in rows:
            print(f"  {m['id']:<26}{LEVELS[m['present']]:<17}{m['title']}")


def review(measures):
    print('| Measure | Title | Initial | Present | Desired | Priority | Finding |\n|---|---|---|---|---|---|---|')
    for m in measures:
        if m['answered']:
            cells = ['n/a'] * 3 if m['state'] == 'na' else [str(m[f]) for f in FIELDS]
            print(f"| {m['id']} | {m['title']} | {' | '.join(cells)} | {m['priority'] or ''} | {m['finding']} |")
    skipped = [m for m in measures if m['skipped'] and not m['answered']]
    for m in skipped:
        print(f"skipped: {m['id']} {m['title']}: {m['skipped']}")
    counts = ', '.join(f"{p} {sum(m['priority'] == p for m in measures)}" for p in PRIORITIES)
    print(f"\n{sum(m['answered'] for m in measures)} answered, {len(skipped)} skipped. Roadmap: {counts}")


def submit(measures, confirmed):
    if not token():
        fail('THINKCNAP_API_TOKEN is not set')
    if not confirmed:
        fail('show the review table to the user first, then run again with --confirmed')
    sent = errors = 0
    for m in measures:
        if not m['answered']:
            continue
        # A baseline that is already recorded is left out: the API keeps the fields it does not get
        fields = [f for f in FIELDS if f != 'initial' or m['state'] == 'na' or not m['had_baseline']]
        try:
            call('/api/integrations/update-measure', token(), {'measure_id': m['id'], **{f'{f}_maturity': m[f] for f in fields}})
            sent += 1
        except RuntimeError as error:
            errors += 1
            print(f"{m['id']}: {error}")
            if 'HTTP 401' in str(error):
                break
    print(f'{sent} submitted, {errors} failed')
    if errors:
        sys.exit(1)


PRIVATE = {'AWS account id': r'(?<![\d.])\d{12}(?!\d)', 'ARN': r'\barn:aws[\w-]*:', 'AWS access key': r'\b(AKIA|ASIA)[0-9A-Z]{16}\b',
           'IP address': r'\b(?:\d{1,3}\.){3}\d{1,3}\b', 'token': r'\b(ghp_|github_pat_|xox[bp]-|eyJ)[\w-]{10,}'}


def build_report(assessment, measures, out):
    if not any(m['state'] == 'scored' for m in measures):
        fail('nothing is scored yet, there is nothing to report')
    texts = json.dumps(assessment, ensure_ascii=False)
    found = [name for name, pattern in PRIVATE.items() if re.search(pattern, texts)]
    if found:
        fail(f"the assessment contains: {', '.join(found)}. The report may be shared: describe the resource instead")
    sys.path.insert(0, str(Path(__file__).parent))
    from report import render
    Path(out).write_text(render(assessment, measures), encoding='utf-8')
    print(f'report: {Path(out).resolve()}')


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except FileNotFoundError:
        fail(f'no such file: {path}')
    except ValueError as error:
        fail(f'{path} is not valid JSON: {error}')


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('fetch').add_argument('framework')
    p = commands.add_parser('list')
    p.add_argument('framework')
    p.add_argument('--layer', choices=LAYERS)
    p.add_argument('--domain', type=int)
    p.add_argument('--id')
    for name in ('review', 'submit', 'report'):
        p = commands.add_parser(name)
        p.add_argument('framework')
        p.add_argument('assessment')
        if name == 'submit':
            p.add_argument('--confirmed', action='store_true')
        if name == 'report':
            p.add_argument('out')
    args = parser.parse_args()
    if args.command == 'fetch':
        try:
            return fetch(args.framework)
        except RuntimeError as error:
            fail(error)
    if args.command == 'list':
        return show_list(args.framework, args.layer, args.domain, args.id)
    assessment, measures = load(args.framework, args.assessment)
    if args.command == 'review':
        review(measures)
    elif args.command == 'submit':
        submit(measures, args.confirmed)
    else:
        build_report(assessment, measures, args.out)


if __name__ == '__main__':
    main()
