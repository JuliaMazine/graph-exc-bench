"""Finalize explicit AI judgments for the structured Sol pilot; never run model code."""
import argparse
import ast
import csv
import io
import itertools
import json
import re
import statistics
from collections import Counter
from pathlib import Path

from experiment import ROOT, digest, read, save, verify_frozen
from finalize_calibration_review import save_once
from check_pilot_references import graph, connected, tree_key


def verify_route(route):
    expected = Counter(itertools.combinations_with_replacement(range(7), 2))
    assert len(route) == 29 and route[0] == route[-1]
    assert Counter(tuple(sorted(e)) for e in zip(route, route[1:])) == expected
    return {'route': route, 'all_28_tiles_once': True}


def verify_tree_edges(edges, expected_keys):
    adjacent = graph(10, edges)
    assert len(edges) == 9 and connected(adjacent)
    assert all(len(a) % 2 for a in adjacent)
    key = tree_key(adjacent)
    assert key in expected_keys
    return key


def verify_degree_edges(edges):
    adjacent = graph(8, edges)
    assert len(edges) == 16 and connected(adjacent)
    degrees = list(map(len, adjacent))
    assert sorted(degrees) == [1, 3, 3, 5, 5, 5, 5, 5]
    return {'edges_zero_based': edges, 'degrees': degrees, 'connected': True}


def supplementary(base, reference):
    evidence = {'domino_routes': {}, 'tree_output_keys': {}, 'degree_witnesses': {}}
    expected_keys = {tree_key(graph(10, edges)) for edges in reference['g2024-e1-v1-q1']['witness_edges_zero_based']}
    assert len(expected_keys) == 7
    for rep in (1, 2):
        prefix = f'g2024-e1-v3-q3.sol.'
        code_id = prefix + f'code.r{rep}'
        stdout = (base / 'runs' / code_id / 'execution/stdout.txt').read_text()
        tiles = [(int(a), int(b)) for a, b in re.findall(r'\[(\d)\|(\d)\]', stdout)]
        assert len(tiles) == 28 and all(a[1] == b[0] for a, b in zip(tiles, tiles[1:]))
        evidence['domino_routes'][code_id] = verify_route([tiles[0][0]] + [b for a, b in tiles])
        no_code_id = prefix + f'no_code.r{rep}'
        answer = (base / 'runs' / no_code_id / 'response.txt').read_text()
        math = answer.split('\\[')[1].split('\\]')[0]
        route = [int(n) for n in re.findall(r'(?<!\d)[0-6](?!\d)', math)]
        evidence['domino_routes'][no_code_id] = verify_route(route)
        tree_id = f'g2024-e1-v1-q1.sol.code.r{rep}'
        stdout = (base / 'runs' / tree_id / 'execution/stdout.txt').read_text()
        blocks = re.split(r'\nДерево \d+\n', stdout)[1:]
        assert len(blocks) == 7
        keys = []
        for block in blocks:
            if rep == 1:
                edges = ast.literal_eval(re.search(r'Рёбра ядра: (.*)', block)[1])
                leaves = ast.literal_eval(re.search(r'Число листьев при вершинах ядра: (.*)', block)[1])
                edges = [(u - 1, v - 1) for u, v in edges]
                next_vertex = len(leaves)
                for v, count in enumerate(leaves):
                    for _ in range(count):
                        edges.append((v, next_vertex))
                        next_vertex += 1
                assert next_vertex == 10
            else:
                line = re.search(r'Ребра: (.*)', block)[1]
                edges = [(int(u)-1, int(v)-1) for u, v in re.findall(r'(\d+)-(\d+)', line)]
            keys.append(verify_tree_edges(edges, expected_keys))
        assert len(set(keys)) == 7 and set(keys) == expected_keys
        evidence['tree_output_keys'][tree_id] = keys
        degree_id = f'g2024-e1-v3-q1.sol.code.r{rep}'
        stdout = (base / 'runs' / degree_id / 'execution/stdout.txt').read_text()
        if rep == 1:
            edges = ast.literal_eval(re.search(r'Рёбра: (.*)', stdout)[1])
        else:
            line = re.search(r'Рёбра: (.*)', stdout)[1]
            edges = [(int(u), int(v)) for u, v in re.findall(r'(\d+)-(\d+)', line)]
        evidence['degree_witnesses'][degree_id + '.stdout'] = verify_degree_edges([(u-1,v-1) for u,v in edges])
    # Separately transcribed claimed witnesses from all four visible answers.
    complete = list(itertools.combinations(range(5), 2))
    additions = {
        'code.r1': [(0,5),(1,6),(2,5),(3,6),(4,5),(6,7)],
        'code.r2': [(0,5),(1,6),(2,5),(3,6),(4,5),(6,7)],
        'no_code.r1': [(0,5),(1,5),(2,6),(3,6),(4,7),(5,6)],
        'no_code.r2': [(5,0),(5,1),(5,7),(6,2),(6,3),(6,4)]}
    for suffix, extra in additions.items():
        evidence['degree_witnesses']['g2024-e1-v3-q1.sol.' + suffix + '.claimed'] = verify_degree_edges(complete + extra)
    evidence['scope'] = 'Response-specific construction checks; proof, numeric stdout and compliance judgments are explicit AI review decisions.'
    return evidence


def strict_success(metadata, decision, track, execution):
    return bool(metadata['collection_status'] == 'collected' and decision['math_correct']
                and decision['track_compliant'] and decision['language_compliant']
                and (track != 'code' or execution == 'passed'))


def finalize(base, decisions_path):
    verify_frozen(base)
    review = base / 'assessment-20261120'
    judgments = read(decisions_path)
    assert judgments['reviewer_type'] == 'AI' and judgments['independent_human_validation'] == 'pending'
    order = read(base / 'order.json')
    decisions = judgments['decisions']
    assert len(order) == 24 and set(decisions) == {u['run_id'] for u in order}
    previous = read(review / 'previous-assessments.json')
    for rid, files in read(review / 'original-evidence-hashes.json').items():
        for name, expected in files.items():
            raw = ((json.dumps(previous[rid], ensure_ascii=False, indent=2) + '\n').encode()
                   if name == 'assessment.json' else (base / 'runs' / rid / name).read_bytes())
            assert digest(raw) == expected, (rid, name)
    save_once(review / 'supplementary-checks.json', supplementary(base, read(review / 'reference-checks.json')))
    save_once(review / 'review-decisions.json', judgments)
    records = []
    for unit in order:
        rid = unit['run_id']; run = base / 'runs' / rid
        metadata = read(run / 'metadata.json'); decision = decisions[rid]
        assert digest((run / 'response.txt').read_bytes()) == decision['response_sha256']
        assert decision['math_correct'] == all(decision['subquestions_correct'])
        assert len(decision['subquestions_correct']) == (2 if unit['task_id'].endswith('v3-q3') else 1)
        execution = 'not_applicable'
        if unit['track'] == 'code':
            raw = read(run / 'execution/result.json')
            host = read(run / 'execution/container.json')['HostConfig']
            assert host['NetworkMode'] == 'none' and host['ReadonlyRootfs']
            assert host['Memory'] == 512*1024*1024 and host['PidsLimit'] == 32
            assert raw['source_sha256'] == digest((run / 'submitted/solution.py').read_bytes())
            extraction = read(run / 'submitted/extraction.json')
            assert extraction['response_sha256'] == decision['response_sha256']
            assert extraction['source_sha256'] == raw['source_sha256']
            assert raw['status'] == 'completed' and raw['exit_code'] == 0
            execution = 'passed' if decision['output_correct'] else 'wrong_output'
            save_once(run / 'execution/verification.json', {
                'reviewer': 'Codex', 'reviewer_type': 'AI', 'reviewed_on': '2026-11-21', 'status': execution,
                'stdout_sha256': digest((run / 'execution/stdout.txt').read_bytes()),
                'stderr_sha256': digest((run / 'execution/stderr.txt').read_bytes()), 'details': decision['notes']})
        record = dict(previous[rid])
        record.update(review_status='reviewed', verdict='correct' if decision['math_correct'] else 'incorrect',
                      reviewer='Codex', reviewer_type='AI', reviewed_on='2026-11-21',
                      source_locator_verified=True, independent_human_validation='pending', blinded=False,
                      math_correct=decision['math_correct'], explanation_score=decision['explanation_score'],
                      track_compliant=decision['track_compliant'], language_compliant=decision['language_compliant'],
                      execution_status=execution, success=strict_success(metadata,decision,unit['track'],execution),
                      reference_developed_after_response=False, response_evidence_sha256=decision['response_sha256'],
                      reference_notes_path=str((review/'reference-checks.json').relative_to(ROOT)),
                      notes=decision['notes'], error_categories=decision['error_categories'], unresolved_questions=[],
                      subquestions=[{'id': str(i+1), 'correct': value, 'evidence': decision['notes']} for i,value in enumerate(decision['subquestions_correct'])],
                      checks=[{'type': 'exact_reference', 'path': str((review/'reference-checks.json').relative_to(ROOT))},
                              {'type': 'supplementary_construction_checks', 'path': str((review/'supplementary-checks.json').relative_to(ROOT))},
                              {'type': 'execution', 'status': execution}],
                      review_method='Unblinded single-reviewer AI assessment of all visible answers, proofs and unchanged sandbox program outputs. No human validation.',
                      revision_history=[{'on': '2026-11-21', 'action': 'Initial AI review; previous pending assessment preserved.'}])
        correction = decision.get('explanation_score_correction')
        if correction:
            record['revision_history'].append({'on': '2026-11-21', 'action': correction['reason']})
        current = read(run / 'assessment.json')
        if current == previous[rid]:
            temp = run / 'assessment.reviewed.json'; save(temp, record); temp.replace(run/'assessment.json')
        elif current != record:
            assert correction, f'Existing review differs: {rid}'
            expected_previous = dict(record, explanation_score=correction['previous_score'], revision_history=record['revision_history'][:-1])
            assert current == expected_previous, f'Unexpected amendment scope: {rid}'
            temp = run / 'assessment.reviewed.json'; save(temp, record); temp.replace(run/'assessment.json')
        records.append(dict(unit, assessment=record, metadata=metadata))
    fields = (ROOT/'templates/scores.csv').read_text().splitlines()[0].split(',')
    out = io.StringIO(newline=''); writer = csv.DictWriter(out,fieldnames=fields); writer.writeheader()
    for r in records:
        a=r['assessment']; m=r['metadata']
        writer.writerow(dict(experiment_id=m['experiment_id'],run_id=r['run_id'],task_id=r['task_id'],
            model_snapshot=m['model_requested'],track=r['track'],repetition=r['repetition'],
            collection_status=m['collection_status'],review_status=a['review_status'],verdict=a['verdict'],
            math_correct=a['math_correct'],correct_subquestions=sum(q['correct'] for q in a['subquestions']),
            total_subquestions=len(a['subquestions']),explanation_score=a['explanation_score'],
            track_compliant=a['track_compliant'],execution_status=a['execution_status'],success=a['success'],
            grader_id='Codex (AI)',adjudicated=False,error_category=';'.join(a['error_categories']),notes=a['notes']))
    score=review/'scores.csv'
    if score.exists(): assert score.read_bytes() == out.getvalue().encode()
    else: score.write_bytes(out.getvalue().encode())
    summary = {'reviewer': 'Codex', 'reviewer_type': 'AI', 'blinded': False,
               'independent_human_validation': 'pending', 'scheduled': len(records), 'reviewed': len(records),
               'collected': sum(r['metadata']['collection_status']=='collected' for r in records),
               'math_correct': sum(r['assessment']['math_correct'] for r in records),
               'strict_success': sum(r['assessment']['success'] for r in records),
               'median_latency_seconds': statistics.median(r['metadata']['latency_seconds'] for r in records),
               'tracks': {t: {'scheduled': sum(r['track']==t for r in records), 'strict_success': sum(r['assessment']['success'] for r in records if r['track']==t)} for t in ('code','no_code')},
               'by_task': {t: sum(r['assessment']['success'] for r in records if r['task_id']==t) for t in sorted({r['task_id'] for r in records})}}
    save_once(review/'summary.json',summary)
    save_once(review/'final-assessment-hashes.json',{r['run_id']:digest((base/'runs'/r['run_id']/'assessment.json').read_bytes()) for r in records})
    save_once(review/'review-code-hashes.json',{p:digest((ROOT/p).read_bytes()) for p in ('scripts/finalize_sol_review.py','scripts/check_pilot_references.py','scripts/assess_code.py','scripts/finalize_calibration_review.py')})
    verify_frozen(base)
    print(json.dumps(summary,indent=2))
    return summary


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--decisions',type=Path,required=True)
    args=parser.parse_args()
    finalize(args.directory.resolve(),args.decisions.resolve())
