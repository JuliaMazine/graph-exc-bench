"""Prepare, verify, and collect the compact full exam settings study; no calls on prepare."""
import argparse
import fcntl
import json
import random
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from experiment import ROOT, collect_unit, digest, http, model_info, now, read, save, verify_frozen
from render_prompt import render
from improve_qwen import condition_request
from calibrate_qwen import gpu_snapshot, gpu_available, telemetry
from collect_sol import preflight as sol_preflight

CONFIG = ROOT/'configs/compact-exam-settings-v1.json'
DEFAULT = ROOT/'results/full-exam-compact-v1'


def requests_for(task_id, track, condition, translations):
    task=read(ROOT/f'data/tasks/{task_id}.json')
    record=read(ROOT/f'data/structured/tasks/{task_id}.json')
    if record['review']['status']!='ai_source_checked':
        raise ValueError('Unresolved task cannot be rendered for collection: '+task_id)
    request=render(task,track,input_mode='structured')
    request['structured_input']={
        'record_path':f'data/structured/tasks/{task_id}.json',
        'record_sha256':digest((ROOT/f'data/structured/tasks/{task_id}.json').read_bytes()),
        'manifest_sha256':digest((ROOT/'data/structured/manifest.json').read_bytes()),
        'source_pdf_sha256':record['source']['sha256'],
        'review_status':record['review']['status'],
        'independent_review_status':record['review']['independent_review']}
    return condition_request(request,record,translations['tasks'][task_id],condition['prompt'])


def prepare(directory, config_path=CONFIG):
    config=read(config_path)
    translations=read(ROOT/config['translation_file'])
    inventory=sorted(p.stem for p in (ROOT/'data/structured/tasks').glob('*.json'))
    assert inventory==config['task_ids'] and len(inventory)==48
    assert set(translations['tasks'])==set(inventory)
    assert len({c['id'] for c in config['conditions']})==len(config['conditions'])==6
    assert config['repetitions']==len(config['repetition_seeds'])==1
    assert len(config['tracks'])==2
    eligible=[]; blocked=[]
    for task in inventory:
        record=read(ROOT/f'data/structured/tasks/{task}.json')
        assert translations['tasks'][task]['original_statement_sha256']==digest(record['statement_ru'].encode())
        if record['review']['status']=='ai_source_checked': eligible.append(task)
        else: blocked.append({'task_id':task,'review':record['review']})
    directory.mkdir(parents=True,exist_ok=False)
    (directory/'sessions').mkdir()
    save(directory/'config.json',config)
    schedules={}; matches={}
    source_names=['scripts/compact_exam.py','scripts/experiment.py','scripts/render_prompt.py',
                  'scripts/validate.py','scripts/structured_tasks.py','scripts/improve_qwen.py',
                  'scripts/calibrate_qwen.py','scripts/collect_sol.py','prompts/system.md',
                  'prompts/code.md','prompts/no_code.md','templates/run_metadata.json',
                  'templates/assessment.json','data/raw/sources.json','data/structured/manifest.json',
                  'data/structured/task.schema.json','configs/compact-exam-settings-v1.json',
                  config['translation_file'],'docs/compact-exam-study.md','docs/evaluation.md']
    for task in inventory:
        record=read(ROOT/f'data/structured/tasks/{task}.json')
        source_names.extend([f'data/tasks/{task}.json',f'data/structured/tasks/{task}.json',record['source']['path']])
    hashes={name:digest((ROOT/name).read_bytes()) for name in set(source_names)}
    commit=subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,capture_output=True,text=True,check=True).stdout.strip()
    for condition in config['conditions']:
        base=directory/'conditions'/condition['id']
        for name in ['requests','runs','telemetry']: (base/name).mkdir(parents=True,exist_ok=False)
        model=condition['model']
        bundle={'experiment_id':config['experiment_id']+'-'+condition['id'],
                'experiment_kind':'full_exam_settings','models':[model],
                'repetitions':config['repetitions'],'repetition_seeds':config['repetition_seeds'],
                'generation_limits':{'timeout_seconds':1800,'max_output_tokens':model.get('max_output_tokens')},
                'retry_policy':{'max_retries':0},'collection':config['collection']}
        save(base/'config.json',bundle)
        units=[]; systems=set()
        for task in eligible:
            for track in config['tracks']:
                request=requests_for(task,track,condition,translations)
                systems.add(request['messages'][0]['content'])
                filename=f'{task}.{track}.json'; save(base/'requests'/filename,request)
                matches.setdefault((task,track,condition['prompt']),set()).add(request['request_sha256'])
                for repetition in range(1,config['repetitions']+1):
                    effective=dict(model)
                    if model['provider']=='ollama':effective['seed']=config['repetition_seeds'][repetition-1]
                    units.append({'run_id':f'{task}.{model["id"]}.{track}.r{repetition}',
                                  'task_id':task,'track':track,'model_id':model['id'],
                                  'condition':condition['id'],'repetition':repetition,
                                  'request_file':filename,'resolved_settings':effective})
        assert len(systems)==1
        (base/'system.md').write_text(systems.pop())
        save(base/'order.json',units)
        frozen=['config.json','order.json','system.md']+[str(p.relative_to(base)) for p in (base/'requests').glob('*.json')]
        save(base/'manifest.json',{'repo_commit':commit,'prepared_at':now(),'source_hashes':hashes,
             'frozen_hashes':{n:digest((base/n).read_bytes()) for n in frozen}})
        schedules[condition['id']]=units
    assert all(len(values)==1 for values in matches.values()),'Provider prompt mismatch'
    blocks=[(t,r) for t in eligible for r in range(1,config['repetitions']+1)]
    rng=random.Random(config['order_seed']);rng.shuffle(blocks)
    lookup={(u['condition'],u['task_id'],u['track'],u['repetition']):u for us in schedules.values() for u in us}
    order=[]
    for task,repetition in blocks:
        tracks=list(config['tracks']);rng.shuffle(tracks)
        for track in tracks:
            conditions=list(schedules);rng.shuffle(conditions)
            for condition in conditions:
                u=lookup[(condition,task,track,repetition)]
                u['scheduled_order']=len(order)+1;order.append(u)
    # Per-condition orders retain the same global scheduled_order for auditability.
    for condition in schedules:
        base=directory/'conditions'/condition
        (base/'order.json').write_text(json.dumps([u for u in order if u['condition']==condition],indent=2)+'\n')
        m=read(base/'manifest.json');m['frozen_hashes']['order.json']=digest((base/'order.json').read_bytes())
        (base/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    save(directory/'order.json',order)
    responses_per_task=len(config['conditions'])*len(config['tracks'])*config['repetitions']
    save(directory/'readiness.json',{'target_tasks':48,'eligible_tasks':len(eligible),'eligible_task_ids':eligible,
        'blocked_tasks':blocked,'target_responses':48*responses_per_task,'scheduled_responses':len(order),
        'blocked_responses':len(blocked)*responses_per_task,'generation_started':False,
        'coverage':'Full supplied exam benchmark. Six pilot tasks rerun prospectively; pilot answers not pooled.',
        'partial_run_requires_explicit_flag':True})
    frozen=[str(p.relative_to(directory)) for p in directory.rglob('*') if p.is_file()]
    save(directory/'manifest.json',{'repo_commit':commit,'source_hashes':hashes,
        'frozen_hashes':{n:digest((directory/n).read_bytes()) for n in frozen}})
    verify(directory)
    return status(directory)


def verify(directory):
    verify_frozen(directory)
    config=read(directory/'config.json')
    expected=set(config['task_ids']); readiness=read(directory/'readiness.json')
    assert set(readiness['eligible_task_ids'])|{t['task_id'] for t in readiness['blocked_tasks']}==expected
    blocked={t['task_id'] for t in readiness['blocked_tasks']}
    order=read(directory/'order.json')
    assert len(order)==readiness['scheduled_responses']
    assert not any(u['task_id'] in blocked for u in order)
    seen=set(); signatures={}
    for u in order:
        key=(u['condition'],u['task_id'],u['track'],u['repetition'])
        assert key not in seen;seen.add(key)
        base=directory/'conditions'/u['condition'];rq=read(base/'requests'/u['request_file'])
        assert rq['attachments']==[]
        assert (base/'system.md').read_text()==rq['messages'][0]['content']
        assert rq['request_sha256']==digest(json.dumps({'messages':rq['messages'],'attachments':[]},ensure_ascii=False,sort_keys=True).encode())
        prompt=next(c['prompt'] for c in config['conditions'] if c['id']==u['condition'])
        signatures.setdefault((u['task_id'],u['track'],prompt),set()).add(rq['request_sha256'])
    assert all(len(v)==1 for v in signatures.values())
    assert len(seen)==len(readiness['eligible_task_ids'])*len(config['conditions'])*len(config['tracks'])*config['repetitions']
    return config


def status(directory):
    result={'readiness':read(directory/'readiness.json'),'conditions':{}}
    for u in read(directory/'order.json'):
        run=directory/'conditions'/u['condition']/'runs'/u['run_id']
        state=read(run/'metadata.json')['collection_status'] if (run/'metadata.json').exists() else ('active_or_interrupted' if run.exists() else 'pending')
        row=result['conditions'].setdefault(u['condition'],Counter());row[state]+=1
    return result


def qwen_ready(config, base, session, owner):
    """Load-only GPU check; cached model credit requires the identified local server."""
    guard=config['collection']['gpu_guard']; stable=None
    while True:
        snapshot=gpu_snapshot(config)
        running=json.loads(http(config['collection']['ollama_url'],'/api/ps',timeout=10))
        candidates={json.dumps(a['server_identity'],sort_keys=True) for a in snapshot['compute_apps'] if a.get('server_identity')}
        if owner and candidates and json.dumps(owner,sort_keys=True) not in candidates:owner=None
        if owner is None and len(candidates)==1 and all(m['name']==config['models'][0]['model_snapshot'] for m in running['models']):
            owner=json.loads(next(iter(candidates)))
        credit=sum(m.get('size_vram',0) for m in running['models'] if m['name']==config['models'][0]['model_snapshot'])//(1024*1024) if owner else 0
        available=gpu_available(config,snapshot,credit,allowed_server=owner)
        if available:
            stable=time.monotonic() if stable is None else stable
            if time.monotonic()-stable >= (0 if owner else guard['idle_seconds']):break
        else:stable=None
        if (session.parent.parent/'STOP').exists():return None
        time.sleep(guard['poll_seconds'])
    info=model_info(config); model=config['models'][0]
    load=json.loads(http(config['collection']['ollama_url'],'/api/generate',{'model':model['model_snapshot'],'prompt':'','stream':False,'keep_alive':'10m','options':{'num_ctx':model['num_ctx'],'num_predict':0}},timeout=180))
    assert not load.get('response') and not load.get('eval_count',0)
    loaded=json.loads(http(config['collection']['ollama_url'],'/api/ps'))['models']
    found=next(m for m in loaded if m['name']==model['model_snapshot'])
    assert found['context_length']==32768 and found['size_vram']==found['size']>0
    assert found['digest'].startswith(model['expected_digest_prefix'])
    apps=gpu_snapshot(config)['compute_apps']; identities=[a.get('server_identity') for a in apps]
    assert len(identities)==1 and identities[0]
    save(session/f'gpu-preflight-{time.time_ns()}.json',{'at':now(),**info,'loaded_model':found,'gpu':gpu_snapshot(config)})
    return identities[0]


def run(directory,provider,allow_partial,limit):
    verify(directory)
    readiness=read(directory/'readiness.json')
    if readiness['blocked_tasks'] and not allow_partial:
        raise ValueError('One or more exam tasks remain blocked. Resolve and prepare a new version, or explicitly use --allow-partial to collect only eligible tasks.')
    with (directory/'collection.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        session=directory/'sessions'/str(time.time_ns());session.mkdir()
        owner=None;sol_checked=False;completed=0;deferred=set()
        for unit in read(directory/'order.json'):
            if (directory/'STOP').exists() or (limit is not None and completed>=limit):break
            base=directory/'conditions'/unit['condition'];config=read(base/'config.json')
            model=dict(unit['resolved_settings']);kind='qwen' if model['provider']=='ollama' else 'sol'
            if provider not in ('all',kind) or kind in deferred or (base/'runs'/unit['run_id']).exists():continue
            verify(directory)
            try:
                if kind=='qwen':
                    owner=qwen_ready(config,base,session,owner)
                    if owner is None:break
                elif not sol_checked:
                    save(session/'sol-preflight.json',sol_preflight(config));sol_checked=True
            except Exception as error:
                # No generation directory exists yet. Defer the unit; retry on a later invocation.
                with (session/'infrastructure-errors.jsonl').open('a') as out:out.write(json.dumps({'unit':unit,'at':now(),'error':repr(error),'generation_started':False})+'\n')
                owner=None;deferred.add(kind)
                continue
            effective=json.loads(json.dumps(config));effective['models']=[model]
            effective['generation_limits']['max_output_tokens']=model.get('max_output_tokens')
            print(now(),unit['scheduled_order'],unit['condition'],unit['run_id'],flush=True)
            try:
                if kind=='qwen':
                    log_path=base/'telemetry'/(unit['run_id']+'.jsonl')
                    if log_path.exists():log_path.rename(log_path.with_name(log_path.name+'.previous-'+str(time.time_ns())))
                    with telemetry(effective,unit,base): result=collect_unit(base,effective,unit)
                else:result=collect_unit(base,effective,unit)
                print(result['collection_status'],flush=True)
            except Exception as error:
                with (session/'collection-errors.jsonl').open('a') as out:out.write(json.dumps({'unit':unit,'at':now(),'error':repr(error),'policy':'Preserve started run; never regenerate.'})+'\n')
            completed+=1
        save(session/'finished.json',{'at':now(),'new_attempts':completed,'deferred_backends':sorted(deferred),'counts':status(directory)})
        if deferred and not (directory/'STOP').exists() and (limit is None or completed<limit):
            raise RuntimeError('Infrastructure deferred before generation for '+', '.join(sorted(deferred))+'; restart resumes untouched units.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['prepare','verify','status','run'])
    p.add_argument('--directory',type=Path,default=DEFAULT)
    p.add_argument('--provider',choices=['all','qwen','sol'],default='all')
    p.add_argument('--allow-partial',action='store_true')
    p.add_argument('--limit',type=int)
    a=p.parse_args()
    if a.limit is not None and a.limit<1:p.error('--limit must be positive')
    if a.command=='prepare':print(json.dumps(prepare(a.directory),indent=2))
    elif a.command=='verify':verify(a.directory);print('Verified all frozen exam inputs, prompts, settings, and paired conditions.')
    elif a.command=='status':print(json.dumps(status(a.directory),indent=2))
    else:run(a.directory,a.provider,a.allow_partial,a.limit)
