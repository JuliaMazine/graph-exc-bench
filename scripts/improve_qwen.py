"""Run a frozen, GPU-guarded Qwen language/checklist prompt ablation."""
import argparse
import fcntl
import json
import os
import random
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from experiment import ROOT, collect_unit, digest, http, now, prepare, read, save, verify_frozen
from calibrate_qwen import gpu_available, gpu_snapshot, preflight, resolved_config, telemetry
from structured_tasks import render_statement

CONFIG = ROOT / 'configs/qwen14b.improvements.json'
CONDITIONS = ('thinking', 'english', 'english_check')
CHECKLIST = ('Before presenting your final answer, verify that every stated constraint is satisfied, '
             'that every requested subquestion is answered, and that each claimed construction actually '
             'has the properties you state. Where completeness, optimality or impossibility is required, '
             'supply a sufficient mathematical argument. Check that the claimed answer agrees with '
             'your construction and, for the code track, with what the submitted program computes. '
             'Return the required answer and concise checkable justification; do not expose private '
             'chain-of-thought or claim to have executed code.')
LEGEND_EN = ('Diagram and table data are given below in JSON. This is the complete input description. '
             'Each edge of an undirected graph is listed once; a pair absent from the list is not an edge. '
             'Labels are added only to identify objects. Layout coordinates specify positions in the '
             'drawing, not lengths or weights. The weight field gives a weight only where explicitly '
             'specified. Different edge IDs denote different physical objects, even when their endpoints '
             'coincide. Matrix rows run from top to bottom and columns from left to right. '
             'For physical fences, vertices denote fence junctions, not park enclosures.')


def condition_request(original, record, translation, condition):
    request = json.loads(json.dumps(original))
    if condition not in CONDITIONS:
        raise ValueError('Unknown prompt condition')
    if condition == 'thinking':
        return request  # Exact historical Russian control, including its request hash.
    assert digest(record['statement_ru'].encode()) == translation['original_statement_sha256']
    system = request['messages'][0]['content']
    assert system.count('Answer in Russian.') == 1
    system = system.replace('Answer in Russian.', 'Answer in English.')
    if condition == 'english_check':
        system += '\n' + CHECKLIST + '\n'
    request['messages'][0]['content'] = system
    old = render_statement(record)
    new = (translation['statement_en'] + '\n\n' + LEGEND_EN + '\n\n```json\n' +
           json.dumps({'objects': record['objects']}, ensure_ascii=False, indent=2) + '\n```\n')
    user = request['messages'][1]['content']
    assert user.count(old) == 1
    request['messages'][1]['content'] = user.replace(old, new)
    request['request_sha256'] = digest(json.dumps(
        {'messages': request['messages'], 'attachments': request['attachments']},
        ensure_ascii=False, sort_keys=True).encode())
    request['prompt_condition'] = condition
    request['translation_review'] = 'AI checked; independent review pending'
    return request


def prepare_improvement(config_path, directory, reference=None):
    config = read(config_path)
    assert config['input_mode'] == 'structured' and config['experiment_kind'] == 'qwen_prompt_ablation'
    assert {m['id'] for m in config['models']} == set(CONDITIONS)
    assert len(config['pilot_task_ids']) == 6 and config['repetitions'] == 2
    assert len(set(config['repetition_seeds'])) == 2 and config['retry_policy']['max_retries'] == 0
    assert not config['collection']['fallbacks']
    settings = [{k:v for k,v in m.items() if k not in ('id','label')} for m in config['models']]
    assert all(m == settings[0] for m in settings) and settings[0]['think'] is True
    assert 0 < settings[0]['max_output_tokens'] < settings[0]['num_ctx'] - 2048
    reference = reference or ROOT / config['collection']['reference_bundle']
    verify_frozen(reference)
    translations = read(ROOT / config['collection']['translation_file'])
    assert set(translations['tasks']) == set(config['pilot_task_ids'])
    original_units = prepare(config_path, directory)
    lookup = {(u['task_id'],u['track'],u['repetition'],u['model_id']):u for u in original_units}
    for task in config['pilot_task_ids']:
        record = read(ROOT / f'data/structured/tasks/{task}.json')
        for track in config['tracks']:
            name = f'{task}.{track}.json'
            original = read(directory/'requests'/name)
            assert original == read(reference/'requests'/name), 'Russian control differs from reference'
            for condition in CONDITIONS:
                request = condition_request(original, record, translations['tasks'][task], condition)
                filename = f'{task}.{condition}.{track}.json'
                save(directory/'requests'/filename,request)
                for repetition in (1,2):
                    lookup[(task,track,repetition,condition)]['request_file'] = filename
    rng=random.Random(config['order_seed'])
    blocks=[(t,r) for t in config['pilot_task_ids'] for r in (1,2)];rng.shuffle(blocks)
    order=[]
    for task,repetition in blocks:
        tracks=list(config['tracks']);rng.shuffle(tracks)
        for track in tracks:
            conditions=list(CONDITIONS);rng.shuffle(conditions)
            for condition in conditions:
                unit=lookup[(task,track,repetition,condition)]
                _,model=resolved_config(config,unit)
                unit['resolved_settings']={k:model[k] for k in ('seed','think','num_ctx','temperature','top_p','top_k','max_output_tokens')}
                unit['scheduled_order']=len(order)+1;order.append(unit)
    (directory/'order.json').write_text(json.dumps(order,indent=2)+'\n')
    manifest=read(directory/'manifest.json')
    manifest['frozen_hashes']['order.json']=digest((directory/'order.json').read_bytes())
    for path in (directory/'requests').glob('*.json'):
        manifest['frozen_hashes'][str(path.relative_to(directory))]=digest(path.read_bytes())
    for name in ('scripts/improve_qwen.py','scripts/calibrate_qwen.py','docs/qwen-improvements.md',
                 str(config_path.resolve().relative_to(ROOT)),config['collection']['translation_file']):
        manifest['source_hashes'][name]=digest((ROOT/name).read_bytes())
    save(directory/'reference-inputs.json',{'reference_manifest_sha256':digest((reference/'manifest.json').read_bytes()),
         'matched_russian_requests':12,'reference_bundle':str(reference),'translation_reviewer_type':'AI','independent_review':'pending'})
    manifest['frozen_hashes']['reference-inputs.json']=digest((directory/'reference-inputs.json').read_bytes())
    (directory/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (directory/'telemetry').mkdir()
    verify_frozen(directory)
    return order


def report(directory,state,active=None):
    units=read(directory/'order.json');by_condition={k:Counter() for k in CONDITIONS}
    for unit in units:
        row=by_condition[unit['model_id']];row['scheduled']+=1
        run=directory/'runs'/unit['run_id'];metadata=run/'metadata.json'
        if metadata.exists():
            m=read(metadata);row[m['collection_status']]+=1
            row['token_limit']+=m.get('finish_reason')=='length'
        else: row['active_or_incomplete' if run.exists() else 'pending']+=1
    result={'at':now(),'state':state,'active_run':active,'by_condition':by_condition,
            'correctness_assessment':'pending','adaptive_fallbacks':False}
    (directory/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def wait_for_gpu(config,directory,deadline,own_server=None):
    guard=config['collection']['gpu_guard'];ready_since=None
    with (directory/'gpu-readiness.jsonl').open('a') as log:
        while time.monotonic()<deadline:
            record={'at':now(),'allowed_server':own_server};available=False
            try:
                snapshot=gpu_snapshot(config);credit=0
                if own_server:
                    ps=json.loads(http(config['collection']['ollama_url'],'/api/ps',timeout=5))
                    credit=sum(m.get('size_vram',0) for m in ps['models'] if m['name']==config['models'][0]['model_snapshot'])//(1024*1024)
                available=gpu_available(config,snapshot,credit,allowed_server=own_server)
                record.update(snapshot,cached_model_credit_mib=credit)
            except Exception as error: record['error']=str(error)
            record['available']=available;log.write(json.dumps(record)+'\n');log.flush()
            if available:
                ready_since=time.monotonic() if ready_since is None else ready_since
                if time.monotonic()-ready_since >= (0 if own_server else guard['idle_seconds']): return True
            else: ready_since=None
            report(directory,'waiting_for_gpu')
            print('Waiting for GPU: '+json.dumps(record),flush=True)
            time.sleep(guard['poll_seconds'])
    return False


def run(directory,session):
    with (directory/'collection.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        config=verify_frozen(directory);state='completed'
        deadline=time.monotonic()+config['collection']['max_session_hours']*3600
        save(session/'started.json',{'at':now(),'pid':os.getpid()})
        try:
            if not wait_for_gpu(config,directory,deadline): state='time_limit';return
            audit=json.loads(http(config['collection']['ollama_url'],'/api/show',{'model':config['models'][0]['model_snapshot']}))
            save(session/'ollama-model-audit.json',audit)
            checked=preflight(config);save(session/'preflight.json',checked)
            servers=[app.get('server_identity') for app in checked['gpu_after_load']['compute_apps']]
            if len(servers)!=1 or not servers[0]: raise ValueError('Cannot establish exclusive Ollama server ownership')
            own_server=servers[0]
            units=read(directory/'order.json')
            for unit in units:
                if (directory/'runs'/unit['run_id']).exists():continue
                reserve=config['generation_limits']['timeout_seconds']+60
                if deadline-time.monotonic()<reserve or not wait_for_gpu(config,directory,deadline-reserve,own_server):
                    state='time_limit';break
                verify_frozen(directory);effective,model=resolved_config(config,unit)
                assert unit['resolved_settings']=={k:model[k] for k in unit['resolved_settings']}
                print(f"{now()} Collecting {unit['scheduled_order']}/{len(units)} {unit['run_id']}",flush=True)
                report(directory,'running',unit['run_id'])
                with telemetry(effective,unit,directory): result=collect_unit(directory,effective,unit)
                save(directory/'runs'/unit['run_id']/'prompt-condition.json',{
                    'condition':unit['model_id'],'label':model['label'],'resolved_settings':unit['resolved_settings'],
                    'requested_answer_language':'ru' if unit['model_id']=='thinking' else 'en',
                    'input_mode':'structured','tool_execution':False,'adaptive_fallbacks':False})
                print(f"  {result['collection_status']}; finish={result.get('finish_reason')}; seconds={result['latency_seconds']:.1f}",flush=True)
                report(directory,'running')
        except KeyboardInterrupt: state='interrupted';raise
        except Exception: state='runner_error';raise
        finally: print(json.dumps(report(directory,state)),flush=True)


def launch(directory):
    verify_frozen(directory)
    with (directory/'collection.lock').open('a') as lock: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    session=directory/'sessions'/str(time.time_ns());session.mkdir(parents=True)
    with (session/'collection.log').open('x') as log:
        proc=subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve()),'run','--directory',str(directory),'--session',str(session)],
            cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
    info={'pid':proc.pid,'at':now(),'session':str(session),'log':str(session/'collection.log')}
    save(session/'launcher.json',info)
    (directory/'latest-session.json').write_text(json.dumps(info,indent=2)+'\n')
    print(json.dumps(info))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['prepare','launch','run','status'])
    p.add_argument('--config',type=Path,default=CONFIG)
    p.add_argument('--directory',type=Path,default=ROOT/'results/qwen14b-prompt-ablation-v1')
    p.add_argument('--session',type=Path)
    args=p.parse_args();directory=args.directory.resolve()
    if args.command=='prepare':
        units=prepare_improvement(args.config,directory);report(directory,'prepared');print(f'Prepared {len(units)} units')
    elif args.command=='launch':launch(directory)
    elif args.command=='run':
        if not args.session:p.error('run requires --session')
        run(directory,args.session.resolve())
    else:print(json.dumps(read(directory/'summary.json'),indent=2))


if __name__=='__main__':main()
