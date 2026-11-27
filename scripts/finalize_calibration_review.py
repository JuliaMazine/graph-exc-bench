"""Finalize a retained AI calibration review from explicit per-response judgments.

This command does not generate answers or claim human verification. Mathematical
judgments are supplied in the decisions file; checks and unchanged execution are
retained separately for audit.
"""
import argparse
import csv
import io
import json
import re
from collections import Counter
from pathlib import Path

from experiment import ROOT, digest, now, read, save, verify_frozen
from check_pilot_references import connected, graph



def save_once(path, value):
    value = json.loads(json.dumps(value))
    if path.exists():
        assert read(path) == value, f'Existing evidence differs: {path}'
    else:
        save(path, value)


def supplementary_checks(base):
    # Independently verify the concrete route printed by the submitted program.
    rid = 'g2024-e1-v3-q3.direct.code.r2'
    text = (base / 'runs' / rid / 'execution/stdout.txt').read_text()
    line = next(s for s in text.splitlines() if s.startswith('Example layout:'))
    route = [int(x) for x in re.findall(r'\d+', line)]
    pairs = Counter(tuple(sorted(e)) for e in zip(route, route[1:]))
    expected = Counter((u, v) for u in range(7) for v in range(u, 7))
    assert len(route) == 29 and pairs == expected and route[0] == route[-1]
    # A witness with seven isolates refutes the claimed exact count of two.
    active = [(0,1),(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,3),(2,5)]
    witness = active + [(i, j) for i in range(8, 13) for j in range(i + 1, 13)]
    degrees = list(map(len, graph(18, witness)))
    assert len(witness) == 19 and degrees.count(0) == 7
    assert degrees.count(3) == degrees.count(2) == 1 and degrees.count(1) <= 2
    # Degree-existence no-code r2 has B adjacent to A,C,D,E,F,G,H.
    vertices = list('ABCDEFGH')
    edges = {tuple(sorted((u, v))) for u in 'BCDEF' for v in 'BCDEF' if u != v}
    edges.update({('A','B'),('C','G'),('D','G'),('E','H'),('F','H'),('B','G'),('B','H')})
    d = {v: sum(v in edge for edge in edges) for v in vertices}
    assert len(edges) == 17 and d['B'] == 7
    # Distinct edge-slot subsets explain the erroneous duplicate-edge count 89.
    import itertools
    fan = [(i, i+1) for i in range(1,5)] + [(i,0) for i in range(1,6)]
    valid = [part for part in itertools.combinations(fan,5) if connected(graph(6,part))]
    counts = Counter(sum(0 in edge for edge in part) for part in valid)
    duplicate = fan + [(5,0)]
    repeated = sum(connected(graph(6, set(part))) for part in itertools.combinations(duplicate,5))
    assert len(valid) == 55 and [counts[i] for i in range(1,6)] == [5,20,21,8,1] and repeated == 89
    return {'domino_route': {'run_id': rid, 'vertices': route, 'all_28_tiles_once': True},
            'isolation_seven_isolates': {'n':18,'edges':witness,'degrees':degrees},
            'invalid_degree_witness': {'n':8,'edge_count':len(edges),'degrees':d,'edges':sorted(edges)},
            'tunnels': {'correct_count':55,'by_university_spokes':dict(counts),'duplicate_edge_slot_count':89}}


def finalize(base, decisions_path):
    verify_frozen(base)
    review = base / 'assessment-20261120'
    judgments = read(decisions_path)
    assert judgments['reviewer_type'] == 'AI'
    assert judgments['independent_human_validation'] == 'pending'
    decisions = judgments['decisions']
    order = read(base / 'order.json')
    assert set(decisions) == {unit['run_id'] for unit in order}
    previous = read(review / 'previous-assessments.json')
    snapshots = read(review / 'original-evidence-hashes.json')
    # Nothing retained at collection has been changed by extraction/execution.
    for rid, files in snapshots.items():
        for name, expected in files.items():
            if name == 'assessment.json':
                original = (json.dumps(previous[rid], ensure_ascii=False, indent=2) + '\n').encode()
                assert digest(original) == expected, (rid, 'original pending assessment snapshot')
            else:
                assert digest((base / 'runs' / rid / name).read_bytes()) == expected, (rid,name)
    checks = supplementary_checks(base)
    save_once(review / 'supplementary-checks.json', checks)
    save_once(review / 'review-decisions.json', judgments)
    passed_outputs = {
        'g2024-e1-v3-q3.direct.code.r1', 'g2024-e1-v3-q3.direct.code.r2',
        'g2024-e1-v3-q3.thinking.code.r1', 'g2024-e1-v4-q1.direct.code.r1',
        'g2024-e1-v4-q1.thinking.code.r1', 'g2024-e1-v4-q2.direct.code.r2'}
    # These are explicit AI output judgments on the retained fixed instances,
    # not a generic grader. Justification is separately judged in each decision.
    records = []
    for unit in order:
        rid = unit['run_id']; run = base / 'runs' / rid
        decision = decisions[rid]; metadata = read(run / 'metadata.json')
        current = read(run / 'assessment.json')
        response = run / 'response.txt'
        response_hash = digest(response.read_bytes()) if response.exists() else None
        assert response_hash == decision['response_sha256']
        assert response.exists() or (metadata['collection_status'] == 'failed' and 'empty_final_answer' in decision['error_categories'])
        assert len(decision['subquestions_correct']) == (2 if unit['task_id'].endswith('v3-q3') else 1)
        expected_math = all(decision['subquestions_correct'])
        assert expected_math == decision['math_correct']
        execution = 'not_applicable' if unit['track'] == 'no_code' else 'not_run'
        if unit['track'] == 'code' and (run / 'execution/result.json').exists():
            raw = read(run / 'execution/result.json')
            host = read(run / 'execution/container.json')['HostConfig']
            assert host['NetworkMode'] == 'none' and host['ReadonlyRootfs']
            assert host['Memory'] == 512 * 1024 * 1024 and host['PidsLimit'] == 32
            assert raw['source_sha256'] == digest((run / 'submitted/solution.py').read_bytes())
            if raw['status'] == 'runtime_error':
                execution = 'runtime_error'
            else:
                assert raw['status'] == 'completed' and raw['exit_code'] == 0
                execution = 'passed' if rid in passed_outputs else 'wrong_output'
            verification = {
                'reviewer':'Codex','reviewer_type':'AI','verified_at':now(),'status':execution,
                'scope':'Answer values and explicit constructions; proof quality and claimed-answer consistency are assessed separately.',
                'stdout_sha256':digest((run / 'execution/stdout.txt').read_bytes()),
                'stderr_sha256':digest((run / 'execution/stderr.txt').read_bytes()),
                'details':decision['notes']}
            existing = run / 'execution/verification.json'
            if existing.exists():
                original = read(existing)
                verification['verified_at'] = original['verified_at']
            save_once(existing, verification)
        success = bool(metadata['collection_status'] == 'collected' and decision['math_correct'] and
                       decision['track_compliant'] and (unit['track'] != 'code' or execution == 'passed'))
        record = dict(previous[rid])
        record.update(review_status='reviewed', verdict=decision['verdict'], reviewer='Codex',
                      reviewer_type='AI', reviewed_on='2026-11-20', source_locator_verified=True,
                      math_correct=decision['math_correct'], explanation_score=decision['explanation_score'],
                      track_compliant=decision['track_compliant'], language_compliant=decision['language_compliant'],
                      execution_status=execution, success=success,
                      independent_human_validation='pending', blinded=False,
                      reference_developed_after_response=True,
                      reference_notes_path=str((review/'reference-checks.json').relative_to(ROOT)),
                      notes=decision['notes'], error_categories=decision['error_categories'],
                      unresolved_questions=[], response_evidence_sha256=decision['response_sha256'],
                      review_method='Single-reviewer AI post-hoc review of every visible final response, exact reference checks, and isolated execution of unchanged code; no human reviewer or adjudicator.',
                      subquestions=[{'id':str(i+1),'correct':value,'evidence':decision['notes']}
                                    for i,value in enumerate(decision['subquestions_correct'])],
                      checks=[{'type':'exact_reference','path':str((review/'reference-checks.json').relative_to(ROOT))},
                              {'type':'supplementary_witness_checks','path':str((review/'supplementary-checks.json').relative_to(ROOT))},
                              {'type':'mathematical_review','details':decision['notes']},
                              {'type':'execution','status':execution,'path':str((run/'execution').relative_to(ROOT)) if (run/'execution').exists() else None}],
                      revision_history=[{'at':now(),'action':'Initial AI review; previous pending assessment retained in assessment-20261120/previous-assessments.json.'}])
        if current == previous[rid]:
            temp = run / 'assessment.reviewed.json';save(temp,record);temp.replace(run/'assessment.json')
        else:
            assert current['reviewer'] == 'Codex' and current['reviewer_type'] == 'AI'
            record['revision_history'] = current['revision_history']
            assert current == record, f'Existing assessment differs: {rid}'
            record = current
        records.append({**unit, **record, 'collection_status':metadata['collection_status']})
    columns = (ROOT / 'templates/scores.csv').read_text().splitlines()[0].split(',')
    with io.StringIO(newline='') as f:
        writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader()
        for r in records:
            writer.writerow({'experiment_id':r['experiment_id'],'run_id':r['run_id'],'task_id':r['task_id'],
                'model_snapshot':'qwen3:14b','track':r['track'],'repetition':r['repetition'],
                'collection_status':r['collection_status'],'review_status':r['review_status'],'verdict':r['verdict'],
                'math_correct':r['math_correct'],'correct_subquestions':sum(q['correct'] for q in r['subquestions']),
                'total_subquestions':len(r['subquestions']),'explanation_score':r['explanation_score'],
                'track_compliant':r['track_compliant'],'execution_status':r['execution_status'],
                'success':r['success'],'grader_id':'Codex (AI)','adjudicated':False,
                'error_category':';'.join(r['error_categories']),'notes':r['notes']})
        csv_text = f.getvalue()
    score_path = review / 'scores.csv'
    if score_path.exists():
        assert score_path.read_bytes() == csv_text.encode()
    else:
        with score_path.open('x', newline='') as output:
            output.write(csv_text)
    summary={'reviewer':'Codex','reviewer_type':'AI','independent_human_validation':'pending',
             'blinded':False,'reviewed_on':'2026-11-20','scheduled':len(records),'reviewed':len(records),
             'correctness_successes':sum(r['math_correct'] for r in records),
             'strict_successes':sum(r['success'] for r in records),'by_condition':{},
             'execution_counts':dict(Counter(r['execution_status'] for r in records if r['track']=='code'))}
    for setting in ('direct','thinking'):
        selected=[r for r in records if r['model_id']==setting]
        summary['by_condition'][setting]={'scheduled':len(selected),'collected':sum(r['collection_status']=='collected' for r in selected),
            'math_correct':sum(r['math_correct'] for r in selected),'strict_success':sum(r['success'] for r in selected),
            'tracks':{track:{'scheduled':sum(r['track']==track for r in selected),
                             'strict_success':sum(r['success'] for r in selected if r['track']==track)}
                      for track in ('code','no_code')}}
    summary['by_task']={tid:{setting:sum(r['success'] for r in records if r['task_id']==tid and r['model_id']==setting)
                             for setting in ('direct','thinking')} for tid in sorted({r['task_id'] for r in records})}
    save_once(review/'summary.json',summary)
    # Record final assessment hashes for an independent reviewer to audit later.
    save_once(review/'final-assessment-hashes.json',{r['run_id']:digest((base/'runs'/r['run_id']/'assessment.json').read_bytes()) for r in records})
    verify_frozen(base)
    print(json.dumps(summary,indent=2))
    return summary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--decisions',type=Path,required=True)
    args=parser.parse_args()
    finalize(args.directory.resolve(),args.decisions.resolve())


if __name__ == '__main__':
    main()
