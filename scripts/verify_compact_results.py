#!/usr/bin/env python3
"""Verify the portable compact-study release and reproduce its primary statistics.

Standard library only; reads exported scores, never executes model submissions.
This checks data consistency, not the truth of the underlying AI judgments.
"""
import argparse
import collections
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import statistics


def check(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, label):
    check(math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-10),
          f'{label}: {actual} != {expected}')


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def quantile(values, p):
    values = sorted(values)
    index = (len(values) - 1) * p
    low, high = math.floor(index), math.ceil(index)
    return (values[low] * (high-index) + values[high] * (index-low)
            if high != low else values[low])


def verify(directory):
    manifest = json.loads((directory / 'artifact-sha256.json').read_text())
    for name, expected in manifest.items():
        path = directory / name
        check(path.resolve().is_relative_to(directory.resolve()), 'Invalid manifest path')
        check(hashlib.sha256(path.read_bytes()).hexdigest() == expected,
              f'Artifact hash mismatch: {name}')
    report = json.loads((directory / 'analysis.json').read_text())
    check(report['reviewer_type'] == 'AI' and report['human_verification'] == 'pending'
          and report['blinded_review'] is False, 'Review provenance changed')
    rows = read_csv(directory / 'response-metrics.csv')
    booleans = ('math_correct', 'track_compliant', 'language_compliant', 'success',
                'pilot_task', 'interpretation_sensitive')
    for row in rows:
        for name in booleans:
            check(row[name] in ('True', 'False'), f'Invalid boolean: {name}')
            row[name] = row[name] == 'True'
        check(row['output_correct'] in ('', 'True', 'False'), 'Invalid output status')
        row['output_correct'] = {'': None, 'True': True, 'False': False}[row['output_correct']]
        for name in ('criteria_satisfied', 'criteria_denominator', 'explanation_score'):
            row[name] = int(row[name])
        for name in ('partial_fraction', 'latency_seconds', 'input_tokens', 'output_tokens'):
            row[name] = float(row[name]) if row[name] else None
        close(row['partial_fraction'], row['criteria_satisfied']/row['criteria_denominator'],
              'Partial-credit denominator')
        check(not row['success'] or (row['math_correct'] and row['track_compliant']
              and row['language_compliant'] and (row['track'] != 'code'
              or row['output_correct'] is True)), 'Invalid strict success')
    conditions = list(report['by_condition'])
    tasks = sorted({row['task_id'] for row in rows})
    check(len(rows) == report['coverage']['scheduled'] == 564, 'Scheduled coverage')
    check(len(tasks) == 47 and len(conditions) == 6, 'Task/condition coverage')
    lookup = {(r['condition'], r['task_id'], r['track']): r for r in rows}
    check(len(lookup) == 564, 'Duplicate units')
    check(set(lookup) == {(c, t, k) for c in conditions for t in tasks
                         for k in ('code', 'no_code')}, 'Unbalanced design')

    def summary_check(selected, expected, label):
        check(len(selected) == expected['n'], label + ' denominator')
        for name, field in [('strict_successes', 'success'), ('math_correct', 'math_correct'),
                            ('track_compliant', 'track_compliant')]:
            check(sum(r[field] for r in selected) == expected[name], label + ' ' + name)
        close(100*statistics.mean(r['success'] for r in selected),
              expected['strict_percent'], label + ' strict percent')
        close(100*statistics.mean(r['partial_fraction'] for r in selected),
              expected['mean_task_normalized_partial_percent'], label + ' partial credit')
        close(statistics.mean(r['explanation_score'] for r in selected),
              expected['mean_explanation_0_to_4'], label + ' explanation')
        check(dict(collections.Counter(r['verdict'] for r in selected)) == expected['verdict_counts'],
              label + ' verdicts')
        check(sum(r['collection_status'] == 'collected' for r in selected) == expected['collected'],
              label + ' collection')
        codes = [r for r in selected if r['track'] == 'code']
        check(dict(collections.Counter(r['execution_status'] for r in codes))
              == expected['execution_counts'], label + ' execution')
        check(sum(r['output_correct'] is True for r in codes) == expected['correct_code_output'],
              label + ' correct outputs')
        for metric in ('latency_seconds', 'input_tokens', 'output_tokens'):
            values = [r[metric] for r in selected if r[metric] is not None]
            check(len(values) == expected[metric]['count'], label + ' ' + metric + ' count')
            close(statistics.median(values), expected[metric]['median'], label + ' ' + metric)

    summary_check(rows, report['totals'], 'All units')
    for condition in conditions:
        selected = [r for r in rows if r['condition'] == condition]
        summary_check(selected, report['by_condition'][condition], condition)
        for track in ('code', 'no_code'):
            summary_check([r for r in selected if r['track'] == track],
                          report['by_track'][condition][track], condition + '/' + track)
        summary_check([r for r in selected if not r['interpretation_sensitive']],
                      report['interpretation_sensitivity']['comparison_omitting_these_two_tasks'][condition],
                      condition + '/interpretation sensitivity')
        for label, pilot in [('six_rerun_pilot_tasks', True), ('other_41_exam_tasks', False)]:
            summary_check([r for r in selected if r['pilot_task'] == pilot],
                          report['pilot_exposure_sensitivity'][label][condition], condition + '/' + label)
    for group_key, row_key in [('by_family', 'family'), ('by_source_document', 'source')]:
        for group, values in report[group_key].items():
            for condition, expected in values.items():
                summary_check([r for r in rows if r[row_key] == group and r['condition'] == condition],
                              expected, condition + '/' + group)
    for filename, row_key, report_key in [('by-family.csv','family','by_family'),
                                          ('by-source.csv','source','by_source_document')]:
        for row in read_csv(directory/filename):
            expected = report[report_key][row['group']][row['condition']]
            for name in ('n','strict_successes','strict_percent','math_correct'):
                close(float(row[name]), expected[name], filename + '/' + name)
    for row in read_csv(directory/'condition-summary.csv'):
        expected = report['by_condition'][row['condition']]
        for name in ('n','strict_successes','strict_percent','math_correct','math_percent'):
            close(float(row[name]), expected[name], 'Condition CSV/' + name)
    per_task = read_csv(directory/'per-task.csv')
    check({r['task_id'] for r in per_task} == set(tasks) and len(per_task) == 47, 'Per-task coverage')
    for row in per_task:
        for c in conditions:
            check(int(row[c+'_successes_of_2']) == sum(lookup[c,row['task_id'],k]['success']
                  for k in ('code','no_code')), 'Per-task count')
    rates = {c: [statistics.mean(lookup[c,t,k]['success'] for k in ('code','no_code'))
                 for t in tasks] for c in conditions}
    contrasts = report['paired_contrasts']
    exported = read_csv(directory/'paired-contrasts.csv')
    check(len(exported) == len(contrasts) == 6, 'Contrast coverage')
    for contrast, csv_row in zip(contrasts, exported):
        a, b = contrast['baseline'], contrast['condition']
        gain = sum(lookup[b,t,k]['success'] and not lookup[a,t,k]['success']
                   for t in tasks for k in ('code','no_code'))
        loss = sum(lookup[a,t,k]['success'] and not lookup[b,t,k]['success']
                   for t in tasks for k in ('code','no_code'))
        check((gain,loss,94-gain-loss) == (contrast['paired_gains'],contrast['paired_losses'],
                                         contrast['paired_ties']), 'Paired gains/losses')
        close(100*(gain-loss)/94, contrast['strict_difference_pp'], contrast['name'])
        close(float(csv_row['strict_difference_pp']), contrast['strict_difference_pp'], 'Contrast CSV')
        check(csv_row['baseline'] == a and csv_row['condition'] == b, 'Contrast identity')
    rng = random.Random(20261127)
    draws = [[] for _ in contrasts]
    for _ in range(20000):
        indices = rng.choices(range(47), k=47)
        means = {c: sum(rates[c][i] for i in indices)/47 for c in conditions}
        for j, contrast in enumerate(contrasts):
            draws[j].append(100*(means[contrast['condition']]-means[contrast['baseline']]))
    for contrast, samples in zip(contrasts, draws):
        for actual, expected in zip([quantile(samples,.025),quantile(samples,.975)],
                                    contrast['task_bootstrap_percentile_95_pp']):
            close(actual, expected, contrast['name'] + ' bootstrap')
    print(json.dumps({'status':'verified','scheduled':len(rows),'tasks':len(tasks),
                      'strict_successes':sum(r['success'] for r in rows),
                      'math_correct':sum(r['math_correct'] for r in rows),
                      'paired_contrasts_reproduced':len(contrasts),'bootstrap_draws':20000,
                      'reviewer_type':'AI','human_verification':'pending'}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path,
                        default=Path(__file__).resolve().parents[1]/'docs/results/compact-exam-v1')
    args = parser.parse_args()
    verify(args.directory)
