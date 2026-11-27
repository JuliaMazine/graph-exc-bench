"""Collect local primary evidence and verify the mathematical examples; no submissions run."""
import argparse, collections, functools, hashlib, json, re, shutil
from pathlib import Path
BASE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--study-repo',type=Path,default=BASE.parents[1].parent/'graph-exc-bench-machine-readable')
args=parser.parse_args();ROOT=args.study_repo;RUN=ROOT/'results/full-exam-compact-v1';REVIEW=RUN/'review-20261126'
DEST=BASE/'evidence';DEST.mkdir(exist_ok=True);records=[]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def copy(p,name,kind):
 q=DEST/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
 records.append(dict(local=name,original=str(p.relative_to(ROOT)),sha256=sha(p),kind=kind));return q
for name in ['analysis.json','condition-summary.csv','paired-contrasts.csv','response-metrics.csv','by-family.csv','by-source.csv','per-task.csv']:
 copy(REVIEW/'analysis-20261127'/name,'statistics/'+name,'derived_statistics')
copy(ROOT/'configs/compact-exam-settings-v1.json','protocol/config.json','frozen_design')
copy(RUN/'manifest.json','protocol/collection-manifest.json','frozen_design')
copy(ROOT/'prompts/code.md','protocol/code-track.md','frozen_design')
copy(ROOT/'docs/evaluation.md','protocol/evaluation.md','frozen_rubric')
copy(ROOT/'docs/compact-exam-study.md','protocol/compact-plan.md','precollection_plan')
copy(REVIEW/'review-protocol.json','protocol/review-protocol.json','original_review_record')
copy(REVIEW/'double-check/report.json','protocol/double-check.json','AI_computational_audit')
copy(ROOT/'docs/results/compact-exam-v1/human-review-attestation.json','protocol/human-acceptance.json','user_reported_subsequent_acceptance')
copy(ROOT/'docs/results/compact-exam-v1/environment.json','protocol/environment.json','retained_environment_export')
D={x['key']:x for p in (REVIEW/'decisions').glob('*.json') for x in [read(p)]}
INDEX=read(REVIEW/'index.json'); lookup={u['key']:u for u in INDEX}
tasks=['g2024-e1-v3-q2','g2024-e1-v1-q3','g2024-e2-v4-q2','g2024-e2-v3-q1']
G={}
for task in tasks:
 src=ROOT/f'data/structured/tasks/{task}.json'
 copy(src,'tasks/'+task+'.json','structured_instance')
 copy(REVIEW/'references'/f'{task}.json','references/'+task+'.json','post_hoc_AI_reference')
 G[task]=read(src)['objects'][0]
selected=[(c,t,'no_code') for t in ['g2024-e1-v3-q2','g2024-e1-v1-q3'] for c in ['qwen_base','qwen_check']]+[('sol_medium','g2024-e2-v4-q2','code')]
responses={}
for condition,task,track in selected:
 model='sol' if condition.startswith('sol') else 'thinking';rid=f'{task}.{model}.{track}.r1';key=condition+'/'+rid
 run=RUN/'conditions'/condition/'runs'/rid
 assert sha(run/'response.txt')==D[key]['response_sha256']==lookup[key]['response_sha256']
 for name in ['response.txt','rendered_request.json','request.json','metadata.json']:
  copy(run/name,f'responses/{condition}/{task}/{name}','retained_response_or_request')
 dp=DEST/f'decisions/{condition}-{task}.json';dp.parent.mkdir(exist_ok=True);dp.write_text(json.dumps(D[key],indent=2)+'\n')
 original=REVIEW/'decisions'/(hashlib.sha256(key.encode()).hexdigest()[:20]+'.json')
 assert read(original)==D[key]
 records.append(dict(local=str(dp.relative_to(DEST)),original=str(original.relative_to(ROOT)),sha256=sha(original),kind='initial_AI_judgment'))
 # Exact original serialization retained, not rewritten as a human judgment.
 shutil.copyfile(original,dp)
 responses[condition,task]=(run/'response.txt').read_text()
 for name in ['execution/stdout.txt','execution/result.json']:
  if (run/name).exists():copy(run/name,f'responses/{condition}/{task}/{name}','retained_execution')

# Check the actual delivered structured object against the canonical source.
for condition,task,track in selected:
 p=DEST/f'responses/{condition}/{task}/rendered_request.json';req=read(p)
 payload=json.loads(re.search(r'```json\s*(.*?)```',req['messages'][1]['content'],re.S)[1])
 assert payload['objects'][0]==G[task]
 assert req['attachments']==[]
 if condition.startswith('qwen'):
  actual=read(DEST/f'responses/{condition}/{task}/request.json')
  assert actual['messages']==req['messages']

# Intervention: exact system prompt difference in the matched conditions.
task='g2024-e1-v3-q2'
p0=read(DEST/f'responses/qwen_base/{task}/rendered_request.json')
p1=read(DEST/f'responses/qwen_check/{task}/rendered_request.json')
assert p1['messages'][1]==p0['messages'][1]
wire0=read(DEST/f'responses/qwen_base/{task}/request.json');wire1=read(DEST/f'responses/qwen_check/{task}/request.json')
assert all(wire0[k]==wire1[k] for k in ['model','think','options'])
base_system=p0['messages'][0]['content'];check_system=p1['messages'][0]['content']
assert check_system.startswith(base_system)
checklist=check_system[len(base_system):].strip();(DEST/'protocol/checklist-exact.txt').write_text(checklist+'\n')

# Hamiltonian witnesses parsed from the retained response text.
g=G['g2024-e1-v1-q3'];edges={frozenset((e['u'],e['v'])) for e in g['edges']}
s=responses['qwen_base','g2024-e1-v1-q3'];pairs=[tuple(x) for x in re.findall(r'(\d+)-(\d+) \(e\d+\)',s)]
base_cycle=[pairs[0][0]]+[v for u,v in pairs]
check_cycle=re.search(r'\*\*([\d →]+)\*\*',responses['qwen_check','g2024-e1-v1-q3'])[1].split(' → ')
def cycle_check(c):
 assert c[0]==c[-1] and set(c[:-1])==set(g['vertices']) and len(set(c[:-1]))==15
 return [list((u,v)) for u,v in zip(c,c[1:]) if frozenset((u,v)) not in edges]
assert cycle_check(base_cycle)==[['12','14']]
assert cycle_check(check_cycle)==[]
assert next(e for e in g['edges'] if e['id']=='e24')['v']=='13'

# Prim traces: compare each selected edge with the minimum crossing weight.
g=G['g2024-e1-v3-q2'];byid={e['id']:e for e in g['edges']};pairs={frozenset((e['u'],e['v'])):e for e in g['edges']}
raw=responses['qwen_base','g2024-e1-v3-q2']
plain_trace=[(u,v,int(w)) for u,v,w in re.findall(r'Selected Edge:\*\*\s+(\w+)[–-](\w+) \((\d+)\)',raw)]
assert len(plain_trace)==13 and sum(w for _,_,w in plain_trace)==57
assert plain_trace[4]==('B2','M2',3) and frozenset(('B2','M2')) not in pairs
raw=responses['qwen_check','g2024-e1-v3-q2']
check_trace=[(eid,u,v,int(w)) for eid,u,v,w in re.findall(r'Add edge (e\d+) \((\w+)-(\w+), (\d+)\)',raw)]
assert len(check_trace)==13
reached={'S'};prim_checked=[];total=0
for eid,u,v,w in check_trace:
 e=byid[eid];assert {u,v}=={e['u'],e['v']} and w==e['weight']
 assert (u in reached)!=(v in reached)
 cross=[e['weight'] for e in g['edges'] if (e['u'] in reached)!=(e['v'] in reached)]
 assert w==min(cross);reached.update((u,v));total+=w
 prim_checked.append(dict(edge=eid,u=u,v=v,weight=w,total=total))
assert reached==set(g['vertices']) and total==54

# Check all retained matching states and alternating-path flips, without executing code.
g=G['g2024-e2-v4-q2'];byid={e['id']:e for e in g['edges']};byuv={frozenset((e['u'],e['v'])):e['id'] for e in g['edges']}
stdout=(DEST/'responses/sol_medium/g2024-e2-v4-q2/execution/stdout.txt').read_text()
blocks=re.findall(r'(?:Initial matching|Matching after augmentation): (\d+) edges\n((?:  e\d+:.*\n)+)',stdout)
states=[]
for n,block in blocks:
 ids=re.findall(r'  (e\d+):',block);assert len(ids)==int(n)
 used=[]
 for eid in ids:used.extend((byid[eid]['u'],byid[eid]['v']))
 assert len(used)==len(set(used));states.append(set(ids))
assert [len(s) for s in states]==[6,7,8,9,10]
assert states[0]=={byuv[frozenset(edge)] for edge in g['initial_matching']}
paths=[line.split(' -> ') for line in re.findall(r'Augmenting path \d+: (.*)',stdout)]
for i,p in enumerate(paths):
 pe=[byuv[frozenset((u,v))] for u,v in zip(p,p[1:])]
 assert all((eid in states[i])==(j%2==1) for j,eid in enumerate(pe))
 assert states[i].symmetric_difference(pe)==states[i+1]
S={'r1c1','r1c3','r2c1','r2c3'}
adj={v:set() for v in g['vertices']}
for e in g['edges']:adj[e['u']].add(e['v']);adj[e['v']].add(e['u'])
remaining=set(g['vertices'])-S;components=[]
while remaining:
 start=min(remaining);remaining.remove(start);todo=[start];component=[]
 while todo:
  u=todo.pop();component.append(u)
  for v in sorted(adj[u]&remaining):remaining.remove(v);todo.append(v)
 components.append(sorted(component))
assert sorted(map(len,components))==[1,1,7,7]

# Exhaust the residual minimum-degree tie choices on the actual nine-vertex coloring graph.
g=G['g2024-e2-v3-q1'];verts=g['vertices'];index={v:i for i,v in enumerate(verts)};adj=[0]*len(verts)
for e in g['edges']:
 u,v=index[e['u']],index[e['v']];adj[u]|=1<<v;adj[v]|=1<<u
@functools.lru_cache(None)
def round_sets(working):
 if not working:return frozenset([0])
 candidates=[i for i in range(len(verts)) if working>>i&1]
 degree=min((adj[i]&working).bit_count() for i in candidates);result=set()
 for i in candidates:
  if (adj[i]&working).bit_count()==degree:
   for rest in round_sets(working&~((1<<i)|adj[i])):result.add(rest|(1<<i))
 return frozenset(result)
@functools.lru_cache(None)
def possibilities(residual):
 if not residual:return {0:()}
 result={}
 for independent in sorted(round_sets(residual)):
  for k,witness in possibilities(residual&~independent).items():result.setdefault(k+1,(independent,)+witness)
 return result
attainable=possibilities((1<<len(verts))-1);assert sorted(attainable)==[3,4,5]
color_runs={str(k):[[v for i,v in enumerate(verts) if mask>>i&1] for mask in attainable[k]] for k in [3,5]}

# Exhaustive accounting of retained extraction errors and collection terminations.
extractions=collections.Counter()
for p in RUN.glob('conditions/*/runs/*/extraction-error.json'):
 err=read(p);number=int(re.search(r'found (\d+)',err['error'])[1]);extractions[number]+=1
 records.append(dict(local=None,original=str(p.relative_to(ROOT)),sha256=sha(p),kind='extraction_error_count_source'))
assert extractions=={2:30,3:2}
length=collections.Counter()
for u in INDEX:
 p=Path(u['run'])/'metadata.json';m=read(p)
 if m['finish_reason']=='length':length[u['condition']]+=1
assert length=={'qwen_base':2,'qwen_direct':2}
f=RUN/'conditions/qwen_base/runs/g2025-e2-v2-q3.thinking.no_code.r1'
copy(f/'metadata.json','collection/missing-final-metadata.json','retained_failed_unit')
provider=read(f/'attempts/01/response.json')
assert provider['eval_count']==16384 and provider['done_reason']=='length' and provider['message']['content']==''
provider_summary=dict(done_reason=provider['done_reason'],eval_count=provider['eval_count'],final_content_characters=0)
records.append(dict(local=None,original=str((f/'attempts/01/response.json').relative_to(ROOT)),sha256=sha(f/'attempts/01/response.json'),kind='provider_completion_summary_source'))
verified={'hamiltonian':{'task_id':'g2024-e1-v1-q3','plain_cycle':base_cycle,'checklist_cycle':check_cycle,'plain_invalid_edges':[['12','14']],'checklist_verified_edges':15,'actual_e24':['12','13']},
 'prim':{'task_id':'g2024-e1-v3-q2','plain_weight':57,'plain_first_nonedge':['B2','M2',3],'checklist_trace':prim_checked,'verified_weight':54},
 'matching':{'task_id':'g2024-e2-v4-q2','retained_augmenting_paths':paths,'state_edge_ids':[sorted(s,key=lambda x:int(x[1:])) for s in states],'state_sizes':[len(s) for s in states],'deleted_vertices':sorted(S),'actual_components':components,'actual_component_sizes':sorted(map(len,components)),'verified_perfect_matching_size':10,'written_claimed_maximum':8},
 'greedy_coloring':{'task_id':'g2024-e2-v3-q1','minimum_degree_attainable_color_counts':sorted(attainable),'runs':color_runs},
 'extraction':{'two_python_blocks':extractions[2],'three_python_blocks':extractions[3],'total_not_run':sum(extractions.values())},
 'collection':{'length_terminations':dict(length),'failed_final_provider_summary':provider_summary},
 'scope':'Checks of selected retained examples and complete extraction-error accounting; no new model generation, no program execution, no changes to grades.'}
(DEST/'verified-examples.json').write_text(json.dumps(verified,indent=2)+'\n')
(DEST/'source-manifest.json').write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps({'sources':len(records),'Hamiltonian':'plain: one absent edge; checklist: all 15 edges valid','Prim':'all 13 checklist cuts verified, weight 54; plain invents edge, weight 57','matching':'all 4 retained augmentations verified; perfect size 10; residual component sizes 7,7,1,1','coloring':'minimum-degree tie choices attain 3,4,5 colors','extraction':dict(extractions)},indent=2))
