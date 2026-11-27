"""Evidence-led English research talk. Does not generate model responses or execute submissions."""
from pathlib import Path
import json,csv,hashlib,textwrap
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE,MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

BASE=Path(__file__).resolve().parent;E=BASE/'evidence';OUT=BASE/'output';FIG=OUT/'figures'
OUT.mkdir(exist_ok=True);FIG.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text())
A=read(E/'statistics/analysis.json');C=A['by_condition'];V=read(E/'verified-examples.json');CFG=read(E/'protocol/config.json')
CONDITIONS=list(C);BG='F5F1E9';INK='202020';MUTED='706E68';YELLOW='FBF2BD';RULE='B0AAA0';GOOD='365E59';BAD='A34B3F'
FONT='Liberation Sans';W=13.333333;H=7.5
LABELS=['Qwen plain / thinking','Qwen checklist / thinking','Qwen plain / direct','SOL plain / high','SOL plain / medium','SOL checklist / high']
SHORT=['Qwen plain','Qwen checklist','Qwen direct','SOL high','SOL medium','SOL checklist']
G={t:read(E/f'tasks/{t}.json')['objects'][0] for t in ['g2024-e1-v3-q2','g2024-e1-v1-q3','g2024-e2-v4-q2','g2024-e2-v3-q1']}
plt.rcParams.update({'font.family':FONT,'font.size':12,'text.color':'#'+INK,'axes.labelcolor':'#'+INK,'axes.edgecolor':'#'+RULE,'xtick.color':'#'+MUTED,'ytick.color':'#'+INK,'svg.fonttype':'none'})

def savefig(fig,name):
 for ext in ['png','svg','pdf']:fig.savefig(FIG/f'{name}.{ext}',dpi=240,facecolor='#'+BG)
 plt.close(fig);return FIG/(name+'.png')
def axes_clean(ax):
 ax.set_facecolor('#'+BG)
 for s in ax.spines.values():s.set_visible(False)
 ax.tick_params(length=0)
def graph_ax(ax,g,weights=False,cycle=None,bad=None,matching=None,color_classes=None,deleted=None):
 ax.set_facecolor('#'+BG);pos={v:(float(p[0]),-float(p[1])) for v,p in g['layout'].items()}
 deleted=set(deleted or []);matched=set(matching or []);cycle_edges={frozenset((u,v)) for u,v in zip(cycle or [],(cycle or [])[1:])}
 for e in g['edges']:
  u,v=e['u'],e['v'];x,y=pos[u];xx,yy=pos[v];active=u not in deleted and v not in deleted
  highlight=e['id'] in matched or frozenset((u,v)) in cycle_edges
  ax.plot([x,xx],[y,yy],color=('#'+GOOD if highlight else '#AAA59A' if active else '#DDD8CE'),lw=2.9 if highlight else .85,zorder=1)
  if weights:
   ax.text((x+xx)/2,(y+yy)/2,str(e['weight']),fontsize=10,ha='center',va='center',bbox={'facecolor':'#'+BG,'edgecolor':'none','pad':.65},zorder=4)
 if bad:
  u,v=bad;x,y=pos[u];xx,yy=pos[v]
  ax.plot([x,xx],[y,yy],color='#'+BAD,lw=2.3,ls=(0,(4,3)),zorder=5)
 palette=['#FBF2BD','#D7E3E0','#E8D6CA','#D9D5E2','#E1E6CD']
 for vertex,(x,y) in pos.items():
  size=.125 if max(abs(p[0]) for p in pos.values())<10 else 12
  color='#'+BG
  if color_classes:
   color=palette[next(i for i,c in enumerate(color_classes) if vertex in c)]
  if vertex in deleted:
   ax.scatter([x],[y],s=140,c='#'+BG,edgecolors='#B9B2A7',zorder=6)
   ax.plot([x-.12,x+.12],[y-.12,y+.12],color='#888278',lw=1,zorder=7)
   ax.plot([x-.12,x+.12],[y+.12,y-.12],color='#888278',lw=1,zorder=7)
  else:ax.scatter([x],[y],s=240 if max(abs(p[0]) for p in pos.values())<10 else 270,c=color,edgecolors='#'+INK,linewidths=.75,zorder=6)
  # Long grid labels go below their nodes; integer and short labels stay centered.
  if vertex.startswith('r'):
   ax.text(x,y-.19,vertex,fontsize=9,ha='center',va='top',zorder=8)
  else:ax.text(x,y,vertex,fontsize=10,ha='center',va='center',zorder=8)
 xs=[p[0] for p in pos.values()];ys=[p[1] for p in pos.values()]
 padx=(max(xs)-min(xs))*.12 or .4;pady=(max(ys)-min(ys))*.18 or .4
 ax.set_xlim(min(xs)-padx,max(xs)+padx);ax.set_ylim(min(ys)-pady,max(ys)+pady);ax.set_aspect('equal');ax.axis('off')

fig,ax=plt.subplots(figsize=(6.2,3.6),facecolor='#'+BG);graph_ax(ax,G['g2024-e1-v3-q2'],weights=True)
fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.02);INPUT_GRAPH=savefig(fig,'supplied-prim-graph')

fig,(a,b)=plt.subplots(1,2,figsize=(12,3.9),facecolor='#'+BG)
for ax,cycle,caption,bad in [(a,V['hamiltonian']['plain_cycle'],'Plain: 14 real links + absent 12–14',['12','14']),(b,V['hamiltonian']['checklist_cycle'],'Checklist: all 15 links present',None)]:
 graph_ax(ax,G['g2024-e1-v1-q3'],cycle=cycle,bad=bad);ax.set_title(caption,fontsize=14,pad=6)
fig.subplots_adjust(left=.02,right=.98,wspace=.18,top=.88,bottom=.02);HAM=savefig(fig,'hamiltonian-actual-witnesses')

fig,(a,b)=plt.subplots(1,2,figsize=(12,3.5),facecolor='#'+BG,gridspec_kw={'width_ratios':[1.25,1]})
for ax in [a,b]:axes_clean(ax);ax.grid(axis='x',color='#D8D2C7',lw=.6);ax.set_axisbelow(True)
ys=list(range(6));values=[C[c]['strict_percent'] for c in CONDITIONS]
a.barh(ys,values,color=['#B6A66C']*3+['#68665F']*3,height=.58)
a.set_yticks(ys,LABELS);a.invert_yaxis();a.set_xlim(0,124);a.set_xticks([0,25,50,75,100]);a.set_xlabel('Strict success (%)')
for i,c in enumerate(CONDITIONS):a.text(values[i]+1.2,i,f"{C[c]['strict_successes']}/94",va='center',fontsize=12)
times=[C[c]['latency_seconds']['median'] for c in CONDITIONS]
b.barh(ys,times,color=['#B6A66C']*3+['#68665F']*3,height=.58);b.set_yticks(ys,['']*6);b.invert_yaxis();b.set_xlim(0,164);b.set_xticks([0,40,80,120,160]);b.set_xlabel('Median generation latency (s)')
for i,x in enumerate(times):b.text(x+2,i,f'{x:.1f}',va='center',fontsize=12)
fig.subplots_adjust(left=.255,right=.985,top=.98,bottom=.16,wspace=.24);RESULTS=savefig(fig,'success-and-latency')

contrasts=[A['paired_contrasts'][i] for i in [0,2,1,5]]
fig,ax=plt.subplots(figsize=(11.7,3.4),facecolor='#'+BG);axes_clean(ax)
labels=['Qwen: checklist − plain','Qwen: thinking on − off','SOL high: checklist − plain','SOL plain: high − medium']
for i,d in enumerate(contrasts):
 lo,hi=d['task_bootstrap_percentile_95_pp'];x=d['strict_difference_pp']
 ax.plot([lo,hi],[i,i],color='#'+INK,lw=1.8);ax.plot([lo,lo],[i-.08,i+.08],color='#'+INK);ax.plot([hi,hi],[i-.08,i+.08],color='#'+INK)
 ax.scatter([x],[i],s=42,c='#'+GOOD,zorder=3)
 ax.text(18.2,i,f"{x:+.1f}   [{lo:+.1f}, {hi:+.1f}]",va='center',fontsize=12)
ax.text(18.2,-.53,'Δ [95% interval]',fontsize=11,color='#'+MUTED)
ax.axvline(0,lw=.8,color='#999186');ax.set_xlim(-5,28);ax.set_ylim(3.65,-.65);ax.set_yticks(range(4),labels);ax.set_xticks([-5,0,5,10,15]);ax.set_xlabel('Paired strict-success difference (percentage points)')
fig.subplots_adjust(left=.31,right=.99,top=.98,bottom=.21);FOREST=savefig(fig,'within-system-paired-contrasts')

fig,ax=plt.subplots(figsize=(11.6,2.0),facecolor='#'+BG);axes_clean(ax)
statuses=[('Completed',[83,141],'#8D9F98'),('Runtime error',[24,0],'#C09A82'),('Resource limit (2)',[2,0],'#A4A0AD'),('Not run: multiple blocks',[32,0],'#D9C992')]
left=[0,0]
for label,counts,color in statuses:
 ax.barh([0,1],counts,left=left,height=.48,label=label,color=color)
 for i,n in enumerate(counts):
  if n>=10:ax.text(left[i]+n/2,i,str(n),ha='center',va='center',fontsize=13)
 left=[left[i]+counts[i] for i in range(2)]
ax.set_yticks([0,1],['Qwen (3 settings)','SOL (3 settings)']);ax.invert_yaxis();ax.set_xlim(0,141);ax.set_xticks([0,47,94,141]);ax.set_xlabel('Scheduled code responses');fig.legend(ncols=4,loc='lower center',bbox_to_anchor=(.56,.005),frameon=False,fontsize=10.4,columnspacing=1)
fig.subplots_adjust(left=.19,right=.98,top=.98,bottom=.42);EXECUTION=savefig(fig,'code-execution-accounting')

fig,ax=plt.subplots(figsize=(6.5,3.7),facecolor='#'+BG);graph_ax(ax,G['g2024-e2-v4-q2'],matching=V['matching']['state_edge_ids'][-1])
fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.03);MATCHING=savefig(fig,'retained-perfect-matching')
fig,ax=plt.subplots(figsize=(6.5,3.4),facecolor='#'+BG);graph_ax(ax,G['g2024-e2-v4-q2'],deleted=V['matching']['deleted_vertices'])
fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.02);COMPONENTS=savefig(fig,'actual-deleted-graph')

fig,(a,b)=plt.subplots(1,2,figsize=(11.7,3.0),facecolor='#'+BG)
for ax,k in [(a,'3'),(b,'5')]:
 graph_ax(ax,G['g2024-e2-v3-q1'],color_classes=V['greedy_coloring']['runs'][k]);ax.set_title(f'{k} nonempty greedy color classes',fontsize=14,pad=7)
fig.subplots_adjust(left=.03,right=.97,top=.83,bottom=.02,wspace=.2);COLORING=savefig(fig,'greedy-coloring-tie-witnesses')

# Native editable text/tables; scientific plots above have standalone SVG/PDF exports.
def rgb(v):return RGBColor.from_string(v)
def flat(sh):
 for node in list(sh._element):
  if node.tag.endswith('}style'):sh._element.remove(node)
 if hasattr(sh._element,'spPr'):
  for node in list(sh._element.spPr):
   if node.tag.endswith('}effectLst'):sh._element.spPr.remove(node)
  sh._element.spPr.append(OxmlElement('a:effectLst'))
 return sh
def rect(s,x,y,w,h,fill=BG,line=None,round_=False):
 sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));flat(sh)
 sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill)
 if line:sh.line.color.rgb=rgb(line);sh.line.width=Pt(.65)
 else:sh.line.fill.background()
 if round_:sh.adjustments[0]=.045
 return sh
def txt(s,t,x,y,w,h,size=21,bold=False,color=INK,font=FONT):
 sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.clear();tf.word_wrap=True
 tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
 for i,part in enumerate(t.split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=part;p.font.name=font;p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=rgb(color);p.line_spacing=1.08;p.space_after=Pt(5)
 return sh
def rule(s,x,y,w,color=RULE):
 sh=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x),Inches(y),Inches(x+w),Inches(y));flat(sh);sh.line.color.rgb=rgb(color);sh.line.width=Pt(.6)
def heading(s,t,sub=None):
 txt(s,t,.63,.67,12.05,.79,30)
 if sub:txt(s,sub,.66,1.52,11.95,.57,16,color=MUTED)
def image(s,p,x,y,w):s.shapes.add_picture(str(p),Inches(x),Inches(y),width=Inches(w))
def paragraph(s,t,y=2.25,size=22):txt(s,t,.75,y,11.8,1.4,size)
def tbl(s,headers,rows,y=2.1,widths=None,x=.66,row=.51,size=17):
 widths=widths or [12.0/len(headers)]*len(headers);w=sum(widths)
 rule(s,x,y,w);rule(s,x,y+row,w)
 for i,data in enumerate([headers]+rows):
  xx=x
  for j,v in enumerate(data):
   txt(s,str(v),xx+.07,y+i*row+.12,widths[j]-.14,row-.12,size,bold=i==0)
   xx+=widths[j]
  if i>0:rule(s,x,y+(i+1)*row,w,color='D6D0C5')


spec=[]
def add(title,section,steps,draw,notes,sources,appendix=False,framed=False):
 spec.append(dict(title=title,section=section,steps=steps,draw=draw,notes=notes,sources=sources,appendix=appendix,framed=framed))

def cover(s,k):
 s.background.fill.fore_color.rgb=rgb('080808');rect(s,.16,.28,13.01,7.0,round_=True)
 panel=rect(s,.58,.85,12.03,2.51,fill=YELLOW,round_=True);panel.adjustments[0]=.1
 txt(s,'Complete-solution correctness\non graph-theory exam tasks',.94,1.45,11.2,1.5,36)
 txt(s,'Qwen3-14B and SOL: a paired settings study',.8,4.08,11.6,.8,26)
 txt(s,'47 eligible tasks from four exam papers\n6 conditions × 2 tracks × 1 generation = 564 scheduled responses',.83,5.35,11.5,1.0,20)
 txt(s,'Experiment full-exam-compact-v1 · November 2026',.83,6.7,11.5,.35,13,color=MUTED)

def corpus(s,k):
 heading(s,'Corpus, exclusions and development exposure')
 rows=[['2024 · Graphs 1','12','12'],['2024 · Graphs 2','12','12'],['2025 · Graphs 1','12','11'],['2025 · Graphs 2','12','12']]
 tbl(s,['Source paper','Target tasks','Evaluated'],rows,y=2.18,widths=[6.5,2.6,2.8],row=.52,size=20)
 if k>=2:
  txt(s,'Excluded before collection: g2025-e1-v2-q3. The floor-plan door graph remained unresolved; its 12 condition–track units were not scheduled.',.78,5.25,11.7,.9,20)
  txt(s,'Six development tasks were rerun with fresh answers. Earlier pilot responses were not pooled. A separate 41-task analysis is reported.',.78,6.28,11.7,.7,18,color=MUTED)

def intervention(s,k):
 heading(s,'Checklist intervention: an appended verification instruction')
 txt(s,'The baseline already requests all subquestions, prescribed algorithms and checkable certificates. The checklist does not introduce those grading requirements.',.77,2.09,11.7,1.0,21)
 if k>=2:
  rule(s,.8,3.36,11.7)
  txt(s,'“verify that every stated constraint is satisfied”\n“each claimed construction actually has the properties you state”\n“Check that the claimed answer agrees with your construction and, for the code track, with what the submitted program computes.”',1.0,3.7,11.3,2.35,24)
  txt(s,'Exact request comparison: identical user message and objects; only the system suffix changes.',.8,6.45,11.7,.58,17,color=MUTED)

def main_results(s,k):
 heading(s,'Success and generation time under the tested settings','Strict success uses scheduled denominators; all rates are conditional on two coloring interpretations')
 image(s,RESULTS,.34,2.02,12.64)
 txt(s,'SOL medium: median 39.9 s vs 52.4 s at high effort, with 91 vs 94 strict successes.\nQwen direct: 22.0 s vs 132.4 s with thinking, with 2 vs 6 strict successes.',.8,6.05,11.7,.84,20)

def contrasts_slide(s,k):
 heading(s,'Within-system changes in strict success','Four within-system contrasts of the six prespecified comparisons')
 image(s,FOREST,.36,2.04,12.57)
 txt(s,'Qwen checklist: 10 gains, 2 losses, 82 ties among the 94 task–track pairs.',.8,5.98,11.7,.5,20)
 txt(s,'20,000 paired task-cluster percentile resamples, seed 20261127. Tracks stay together.\nIntervals condition on these responses and grades; they do not estimate generation variability.',.8,6.48,11.7,.6,15.5,color=MUTED)

def sensitivity(s,k):
 heading(s,'Separate sensitivity checks preserve the observed ordering')
 rows=[]
 for c,label in zip(CONDITIONS,SHORT):
  omit=A['interpretation_sensitivity']['comparison_omitting_these_two_tasks'][c]
  nondev=A['pilot_exposure_sensitivity']['other_41_exam_tasks'][c]
  rows.append([label,f"{C[c]['strict_successes']}/94",f"{omit['strict_successes']}/90",f"{nondev['strict_successes']}/82"])
 tbl(s,['Condition','47 eligible tasks','45: omit two flagged','41: omit development'],rows,y=2.17,widths=[3.0,2.8,3.15,3.05],row=.55,size=19)
 txt(s,'The two flagged coloring tasks leave exact-five vs at-most-five colors ambiguous.\nSeparate subsets; original answers retained. Neither check measures generation variability.',.8,6.35,11.7,.68,18)

def inputs(s,k):
 heading(s,'Delivered input: English statement and graph JSON','Actual delivered task: g2024-e1-v3-q2 · 14 vertices, 26 weighted edges')
 txt(s,'“Construct a minimum-weight spanning tree using Prim’s algorithm starting at the marked vertex. Demonstrate the algorithm’s steps.”',.78,2.27,5.35,1.75,23)
 txt(s,'The request resolves the ambiguous glyphs explicitly: labels that resemble 1 are sevens.',.8,4.32,5.3,1.05,19)
 if k>=2:
  image(s,INPUT_GRAPH,6.43,2.18,6.35)
  txt(s,'start_vertex: S; weights are fields, not layout distances.\nThis figure renders the structured object; the model received JSON.',6.64,6.16,5.82,.7,15,color=MUTED)

def collection(s,k):
 heading(s,'Collection accounting and post-hoc execution')
 rows=[['Scheduled / final responses','564 / 563'],['Collection window (UTC, 25 Nov)','10:17:56–23:09:13; 12 h 51 min elapsed'],['Generation policy','Fresh session; one attempt; no tools or feedback'],['Length terminations','Qwen plain/thinking: 2; Qwen direct: 2']]
 tbl(s,['Recorded quantity','Observation'],rows,y=2.1,widths=[4.25,7.65],row=.55,size=18)
 if k>=2:
  txt(s,'The failed Qwen no-code unit g2025-e2-v2-q3 returned 16,384 generated tokens at the length cap and zero final-content characters. It remains in the denominator.',.78,5.24,11.7,.99,20)
  txt(s,'Programs were executed only after collection: Python 3.12.3, no network, 1 CPU, 512 MiB,\n10 CPU seconds / 15 wall seconds, 32 processes, 1 MiB retained output.',.78,6.3,11.7,.75,17,color=MUTED)

def ham_case(s,k):
 heading(s,'Hamiltonicity: the conclusion agrees; the witness does not','g2024-e1-v1-q3 · Qwen no-code · plain vs checklist, thinking on in both')
 image(s,HAM,.36,2.0,12.57)
 if k>=2:
  txt(s,'Both responses say “Hamiltonian”. Plain labels 12–14 as e24, but e24 is 12–13.\nThe checklist cycle visits all 15 vertices once using 15 real edges: strict failure → success.',.8,6.24,11.7,.91,20)

def prim_case(s,k):
 heading(s,'An invented edge breaks the Prim trace','g2024-e1-v3-q2 · Qwen no-code · 14 vertices, 26 edges; start S')
 rows=[['After 4 valid selections','S, B1, T1, M1, B2 reached'],['Plain: next selected edge','B2–M2, weight 3 — absent from the graph'],['Checklist: next two edges','M1–M2 (5), then M2–T2 (3)']]
 tbl(s,['Trace position','Retained response / checked instance'],rows,y=2.25,widths=[3.8,8.1],row=.66,size=20)
 if k>=2:
  txt(s,'Plain reports total 57; its 13-edge list is infeasible because B2–M2 does not exist.',.8,5.23,11.7,.8,22)
  txt(s,'Checklist gives 13 real edges totaling 54. Every choice is minimum across the current cut, beginning at S; the cut property establishes optimality.',.8,6.09,11.7,.96,21)

def matching_case(s,k):
 heading(s,'A retained SOL program contradicts its written certificate','g2024-e2-v4-q2 · SOL medium · code track · supplied initial matching has 6 edges')
 image(s,MATCHING,.55,2.1,6.35)
 txt(s,'Retained stdout:\n6 → 7 → 8 → 9 → 10 edges\nAll four augmentations verified.\nPerfect matching on all 20 vertices.',7.08,2.42,5.48,1.72,21)
 if k>=2:
  txt(s,'Written claim: maximum 8.\nClaimed G−S: four triangles\nand four isolated vertices.',7.08,4.6,5.48,1.41,22,color=BAD)
  txt(s,'Actual component sizes: 7, 7, 1, 1. The perfect matching attains |V|/2 = 10.\nOutput correct; complete-solution grade fails the contradictory written claim.',.8,6.29,11.7,.87,20)

def coloring_slide(s,k):
 heading(s,'Greedy coloring depends on the interpretation and tie choices','g2024-e2-v3-q1 · actual 9-vertex graph; both witnesses use minimum-current-degree choices')
 image(s,COLORING,.48,2.13,12.3)
 if k>=2:
  txt(s,'Exhausting the minimum-degree tie choices gives 3, 4 or 5 nonempty classes.\n“With 5 colors” does not identify exact-five vs at-most-five grading.',.8,5.65,11.7,1.0,22)
  txt(s,'Two tasks (24 units) retain conditional grades. The course-specific convention needs clarification.',.8,6.75,11.7,.4,16,color=MUTED)

def summary(s,k):
 heading(s,'Full condition outcomes','Strict/math: denominator 94. Each track: denominator 47. Credit is task-specific rubric credit.')
 rows=[]
 for c in CONDITIONS:
  b=C[c];bt=A['by_track'][c]
  rows.append([c,str(b['strict_successes']),str(b['math_correct']),str(bt['no_code']['strict_successes']),str(bt['code']['strict_successes']),f"{b['mean_task_normalized_partial_percent']:.1f}%",f"{b['mean_explanation_0_to_4']:.2f}"])
 tbl(s,['Setting','Strict','Math','No code','Code','Credit','Expl. /4'],rows,y=2.25,widths=[3.2,1.25,1.25,1.5,1.2,1.8,1.7],row=.55,size=17)
 txt(s,'Explanation scores assess checkable justification, not causal faithfulness.\nAll four math-correct / strict-fail Qwen responses were multiple-block code submissions.',.8,6.3,11.7,.85,18)

def allcontrasts(s,k):
 heading(s,'All six prespecified paired comparisons')
 rows=[]
 for d in A['paired_contrasts']:
  lo,hi=d['task_bootstrap_percentile_95_pp'];rows.append([d['name'],f"{d['strict_difference_pp']:+.1f}",f"{d['paired_gains']} / {d['paired_losses']}",f'{lo:+.1f} to {hi:+.1f}'])
 tbl(s,['Comparison','Δ pp','Gains / losses','Task bootstrap 95% interval'],rows,y=2.13,widths=[4.15,1.15,2.35,4.25],row=.56,size=17)
 txt(s,'Task–track pairing; average two tracks within each of 47 tasks; 20,000 task resamples, seed 20261127.\nNo p-values or significance claims. Shared templates add dependence beyond task clustering.',.8,6.31,11.7,.85,17)

def family(s,k):
 heading(s,'Exploratory family counts','Each denominator is twice the family task count; groups are explicitly assigned, not random samples.')
 names=['Enumeration / existence','Weighted paths / MST','Spanning-tree counts','Tours / routes','Matching / assignment','Vertex coloring','Edge coloring / timetable','Purchasing optimization']
 rows=[]
 for label,(_,values) in zip(names,A['by_family'].items()):rows.append([label]+[f"{values[c]['strict_successes']}/{values[c]['n']}" for c in CONDITIONS])
 tbl(s,['Family','Q plain','Q check','Q direct','S high','S med.','S check'],rows,y=2.25,widths=[4.0]+[1.32]*6,row=.44,size=15)
 txt(s,'Vertex coloring includes the two conditional tasks. Small related families support descriptive comparisons only.',.8,6.6,11.7,.5,16,color=MUTED)

def technical(s,k):
 heading(s,'Serving controls and budget asymmetry')
 rows=[['Qwen model','qwen3:14b, Q4_K_M; Ollama 0.13.0'],['Qwen hardware','RTX 4070 Ti SUPER; 16,376 MiB VRAM'],['Context / output','32,768 / 16,384 tokens; output includes thinking'],['Sampling','T 0.6, top-p 0.95, top-k 20, repeat penalty 1'],['Seed','20261127 shared across Qwen conditions'],['SOL request','gpt-6.1-sol via Codex CLI, high / medium'],['Uncontrolled SOL details','Actual snapshot, seed, output cap and sampling'],['Generation CPU / RAM','Not attested in the retained environment export']]
 tbl(s,['Component','Recorded value / limitation'],rows,y=2.08,widths=[3.6,8.3],row=.45,size=17)
 txt(s,'Qwen digest: bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8',.8,6.55,11.7,.5,11,font='DejaVu Sans Mono')

def prim_trace(s,k):
 heading(s,'Verified checklist Prim trace, weight 54','g2024-e1-v3-q2 · every selected edge was minimum across the current cut from S')
 rows=[[i+1,f"{d['u']}–{d['v']}",d['edge'],d['weight'],d['total']] for i,d in enumerate(V['prim']['checklist_trace'])]
 tbl(s,['Step','Selected edge','ID','Weight','Cumulative'],rows,y=1.99,widths=[1.1,3.6,1.6,2.0,3.0],row=.32,size=14)
 txt(s,'13 edges connect 14 vertices; no invented weights or endpoints. Equal-weight alternatives were accepted.',.8,6.79,11.7,.42,16,color=MUTED)

def matching_components(s,k):
 heading(s,'The matching certificate fails on the actual residual graph','Delete S = {r1c1, r1c3, r2c1, r2c3}; crossed vertices are removed')
 image(s,COMPONENTS,.5,2.16,6.25)
 txt(s,'Actual components: 7, 7, 1, 1\nHence o(G−S) = 4 and |S| = 4.\n\nThe alleged deficiency 8 − 4 = 4\ndoes not exist in this graph.',7.08,2.48,5.4,2.65,23)
 txt(s,'The printed 10-edge perfect matching gives a simpler certificate: it attains |V|/2.',.8,6.29,11.7,.75,21)

def review(s,k):
 heading(s,'Assessment provenance and the limits of validation')
 rows=[['Initial grader','Codex (AI), unblinded; references developed after responses'],['Computational second pass','47 task references rechecked; 198 certificate checks on 115 judgments'],['Label amendment','One incorrect → partially_correct; no strict/math outcome changed'],['Subsequent human review','Independent review of all answers and grading; no changes requested'],['Agreement measurement','No independent pre-adjudication ratings; no agreement statistic'],['Interpretation status','Two coloring tasks remain conditional; no specific course-rule ruling']]
 tbl(s,['Stage','Recorded scope'],rows,y=2.1,widths=[3.5,8.4],row=.68,size=16)

def reproduction(s,k):
 heading(s,'Primary evidence and reproducible presentation checks')
 txt(s,'The supplement retains the selected delivered requests, response texts, execution stdout,\ninitial judgments, task objects, post-hoc references and their SHA-256 fingerprints.',.8,2.14,11.7,1.1,23)
 txt(s,'prepare_evidence.py checks:\n  • 15-edge Hamiltonian witnesses against supplied edges\n  • all 13 Prim cut choices and weight 54\n  • all four retained augmentations and the 10-edge matching\n  • residual component sizes and greedy tie-choice witnesses\n  • every retained extraction error (30 two-block, 2 three-block)',.9,3.56,11.3,2.62,21)
 txt(s,'No model calls, response repair, submitted-program execution or grade changes.\nAggregate source: full-exam-compact-v1 / review-20261126 / analysis-20261127.',.8,6.47,11.7,.65,17,color=MUTED)

# Main narrative: questions -> study design -> aggregate findings -> interpretation.
# Detailed cases are backups. One simple contradiction illustrates the endpoint.
def questions(s,k):
 heading(s,'What changes when we change the generation settings?')
 txt(s,'Does an explicit verification checklist improve complete solutions?',.8,2.35,11.5,1.0,28)
 if k>=2:
  rule(s,.8,3.67,11.7)
  txt(s,'How does reducing thinking or reasoning effort change success and response time?',.8,4.03,11.5,1.3,28)
  txt(s,'The comparison uses the same exam tasks and two response tracks.\nIt measures reasoning over supplied structured instances; no diagram reading is required.',.8,6.05,11.7,.85,19,color=MUTED)

def corpus_overview(s,k):
 heading(s,'A complete exam set, with one unresolved input excluded','Four Russian graph-theory papers, translated into English for all conditions')
 tbl(s,['Source paper','Supplied tasks','Evaluated'],[['2024 · Graphs 1','12','12'],['2024 · Graphs 2','12','12'],['2025 · Graphs 1','12','11'],['2025 · Graphs 2','12','12']],y=2.13,widths=[6.3,2.8,2.8],row=.49,size=20)
 if k>=2:
  txt(s,'47 tasks span paths and spanning trees, tours, matchings, coloring,\nenumeration and optimization. Models receive the statement plus structured data.',.8,5.05,11.7,.9,20)
  txt(s,'One floor-plan graph was unresolved before collection. Six development tasks were rerun\nwith fresh answers; the 41 other tasks are also analyzed separately.',.8,6.24,11.7,.74,17,color=MUTED)

def design_overview(s,k):
 heading(s,'Six settings on the same 47 tasks','Each setting: 47 tasks × 2 tracks × 1 generation = 94 scheduled responses')
 rows=[['Qwen3-14B','Plain','Thinking on'],['Qwen3-14B','Checklist','Thinking on'],['Qwen3-14B','Plain','Thinking off']]
 if k>=2:rows += [['SOL','Plain','High effort'],['SOL','Plain','Medium effort'],['SOL','Checklist','High effort']]
 tbl(s,['Tested service','English prompt','Thinking / reasoning'],rows,y=2.24,widths=[4.1,3.3,4.5],row=.5,size=21)
 txt(s,'Within Qwen, model weights, sampling, context and output cap stay fixed.\nAcross providers, compute and token budgets are not matched.',.8,6.15,11.7,.83,19,color=MUTED)

def checklist(s,k):
 heading(s,'The checklist adds an explicit verification step')
 txt(s,'All conditions already request every subquestion, required algorithm and checkable justification. The checklist adds a system-prompt suffix:',.8,2.13,11.7,1.15,23)
 if k>=2:
  rect(s,.75,3.65,11.85,1.75,fill=YELLOW)
  txt(s,'“verify that every stated constraint is satisfied”\n“Check that the claimed answer agrees with your construction and, for the code track, with what the submitted program computes.”',1.0,3.88,11.3,1.37,23)
  txt(s,'The delivered task data and user message stay identical.\nNo reference answer or correctness feedback is added.',.8,5.98,11.7,.85,20,color=MUTED)

def endpoint(s,k):
 heading(s,'The outcome is a complete, correct solution','A correct final value alone is insufficient when the task also requests a construction or proof')
 tbl(s,['Response track','What the model must deliver'],[['No code','A written solution with the requested justification'],['Code','A written solution plus one runnable Python block']],y=2.24,widths=[3.05,8.85],row=.72,size=21)
 if k>=2:
  rect(s,.75,4.82,11.85,1.03,fill=YELLOW)
  txt(s,'Strict success: all required mathematics and track requirements pass;\ncode responses also need verified program output.',.98,4.98,11.35,.8,23)
  txt(s,'One fresh session and one attempt per unit; no tools, feedback or repairs.\n563 final responses from 564 scheduled units; the missing response counts as failure.',.8,6.24,11.7,.72,18,color=MUTED)

def code_summary(s,k):
 heading(s,'Code execution exposes additional failure modes','Pooled across three settings per service: 141 scheduled code responses each')
 image(s,EXECUTION,.56,2.13,12.2)
 if k>=2:
  tbl(s,['Code outcome','Qwen','SOL'],[['Correct retained output','27 / 141','141 / 141'],['Complete strict success','9 / 141','139 / 141']],y=4.67,widths=[6.25,2.8,2.85],row=.52,size=21)
  txt(s,'32 Qwen submissions had multiple Python blocks and were not run.\nOnly four were mathematically correct: format alone does not explain the gap.',.8,6.52,11.7,.63,17)

def simple_example(s,k):
 heading(s,'Why correct output and a correct solution can differ','One illustration from SOL medium, code track; not an estimate of error frequency')
 txt(s,'The task asks for the largest possible matching: a set of edges\nthat do not share endpoints.',.8,2.12,11.7,.9,22)
 rule(s,.8,3.32,11.7)
 txt(s,'PROGRAM OUTPUT',.85,3.62,5.55,.4,14,color=MUTED)
 txt(s,'10 edges',.85,4.12,5.55,.8,36,color=GOOD)
 if k>=2:
  txt(s,'WRITTEN ANSWER',7.03,3.62,5.45,.4,14,color=MUTED)
  txt(s,'Maximum: 8 edges',7.03,4.12,5.45,.8,34,color=BAD)
  txt(s,'The verified program constructs 10 disjoint edges, contradicting the written claim.\nOutput-only grading passes; complete-solution grading fails.',.8,5.78,11.7,1.02,23)

def limitations(s,k):
 heading(s,'What this study can establish—and where it stops')
 txt(s,'These results describe one collected answer per task, track and setting.\nTask resampling does not measure variability across new generations.',.8,2.15,11.7,1.17,24)
 rule(s,.8,3.62,11.7)
 txt(s,'The services use different generation controls and compute budgets.\nThe comparison is between tested configurations, not equal-compute systems.',.8,3.96,11.7,1.17,24)
 if k>=2:
  txt(s,'Grading began as unblinded AI review with post-hoc references.\nA subsequent independent human review was carried out.\nTwo coloring tasks retain conditional interpretations.',.8,5.65,11.7,1.2,19,color=MUTED)

def conclusions(s,k):
 heading(s,'The main findings on this benchmark')
 txt(s,'Qwen: the checklist improves strict success from 6/94 to 14/94.\nMost responses still fail the complete-solution endpoint.',.8,2.16,11.7,1.14,26)
 rule(s,.8,3.65,11.7)
 if k>=2:
  txt(s,'SOL: plain/high reaches 94/94; medium reaches 91/94 with\n23.8% lower median generation time. The checklist reaches 93/94.',.8,3.99,11.7,1.15,26)
  txt(s,'The success ordering persists in both sensitivity checks.\nThinking off is much faster for Qwen, with only 2/94 strict successes.',.8,5.85,11.7,.95,21,color=MUTED)

add('Complete-solution correctness','STUDY',1,cover,'This talk concerns the eligible portion of the supplied exam benchmark, not unseen tasks or diagram perception. The endpoint grades all requested mathematical claims and, on the code track, retained program output. The source configuration requested gpt-6.1-sol; SOL is the provider service label, not a pinned attested snapshot.','protocol/config.json; statistics/analysis.json',appendix=False,framed=True)
add('Study questions','QUESTIONS',2,questions,'The study asks two setting questions on the supplied benchmark: checklist emphasis and thinking or reasoning effort. It does not include a temperature sweep, repeated seeds or original diagram perception. The main argument uses aggregate results; a single case later explains the endpoint.','protocol/config.json; protocol/compact-plan.md')
add('Benchmark and representation','BENCHMARK',2,corpus_overview,'All forty-eight supplied tasks were the target benchmark. The collection explicitly allowed the forty-seven eligible tasks while keeping the floor plan excluded, rather than inventing door data. The resulting sample is selected and contains related exercise templates. Six tasks had earlier development exposure, so neither all forty-seven nor the remaining forty-one should be described as a newly sampled independent test. Their responses were newly generated for this run. Models received English statements and identical structured objects, with no source PDFs or images attached.','protocol/config.json; statistics/analysis.json / coverage')
add('Experimental design','DESIGN',2,design_overview,'Six settings provide within-service checklist contrasts, Qwen thinking on/off and SOL high/medium reasoning. Each has 47 tasks and two tracks with one generation per unit. Qwen weights and sampling stay fixed; SOL is the requested gpt-6.1-sol service, not an attested model snapshot. Full serving controls and output limits are in the separate supplementary presentation.','protocol/config.json; protocol/environment.json')
add('Checklist intervention','PROMPTS',2,checklist,'These are exact excerpts of the appended checklist, with omitted intervening sentences; the full instruction is in the supplement. I compared the delivered qwen_base and qwen_check requests on the Prim task: the user message, structured instance and attachment list are identical, while the checklist is appended to the common system prompt. The baseline already asks the model not to invent graph data and to preserve subquestions, algorithm, initial state and proof requirements. Therefore the intervention is explicit checking emphasis, not an easier task or additional reference information. This one prospective seed does not estimate reproducibility across generations.','protocol/checklist-exact.txt; responses/qwen_base/g2024-e1-v3-q2/rendered_request.json; responses/qwen_check/g2024-e1-v3-q2/rendered_request.json')
add('Tracks and primary outcome','EVALUATION',2,endpoint,'Strict success requires all requested mathematical claims, constructions, traces and proofs, plus English and track compliance. Code requires one self-contained standard-library Python block, embedded data, no stdin and correct retained sandbox output. The denominator includes one final-content collection failure. Responses were generated once in fresh sessions without tools, correctness feedback or repairs. Initial grades came from unblinded AI review and post-hoc references; provenance and subsequent independent human review are documented separately.','protocol/evaluation.md; protocol/code-track.md; statistics/analysis.json / totals')
add('Success and latency','RESULTS',1,main_results,'These are measured service-and-setting outcomes. SOL high/plain has ninety-four complete successes, medium ninety-one and checklist/high ninety-three; a ceiling is present. Qwen has six, fourteen and two. Median latencies include the failed scheduled attempt and exclude mathematical grading and subsequent code execution. The SOL medium median is twenty-three point eight percent lower in time, not an equal-compute efficiency estimate. Provider-reported token accounting is different. The forty-five-task sensitivity appears later.','statistics/condition-summary.csv; statistics/analysis.json / by_condition',appendix=False,framed=False)
add('Paired effects','PAIRED ANALYSIS',1,contrasts_slide,'The two remaining prespecified contrasts are cross-service plain and cross-service checklist comparisons; all six are on slide B2 of the separate supplementary presentation. Task-track gains and losses explain the Qwen checklist change: ten minus two gives eight extra successes out of ninety-four, or eight point five percentage points. Bootstrap draws sample forty-seven tasks with replacement and retain both tracks. Related templates create dependence beyond these clusters. We report descriptive intervals and no significance claims or p-values. An observed perfect arm has a degenerate empirical bootstrap interval and does not prove generalization.','statistics/paired-contrasts.csv; statistics/analysis.json / definitions',appendix=False,framed=False)
add("Code execution and complete success","CODE RESULTS",2,code_summary,'These are frozen derived statistics linked to the retained judgments. Criterion denominators differ by task; do not describe the credit column as standardized subquestion accuracy. Verdict correct can coexist with strict failure when format or execution requirements are not met. The explanation scale is zero to four. The one final-content failure is a genuine retained provider outcome, not an unresolved grading cell. The provider response reports done_reason length, eval_count 16384 and empty message.content; metadata additionally retains a downstream KeyError only. This slide distinguishes that response failure from post-collection program errors. The elapsed window includes collection overhead; summed provider latency is about twelve point three two hours and is not the same quantity. The sandbox isolates code; no submitted program was rerun while preparing these slides.',"statistics/analysis.json / totals; verified-examples.json / extraction; protocol/code-track.md")
add("One illustration of the endpoint","ILLUSTRATION",2,simple_example,"This is one retained SOL-medium code response, g2024-e2-v4-q2. The saved stdout constructs a verified perfect matching of ten edges on twenty vertices, while the written answer claims maximum eight using a false component certificate. The main slide intentionally omits graph IDs and theorem details: its role is to explain why output correctness and complete-solution correctness differ. It is selected for clarity and does not quantify a general error mechanism. Full graph, augmentations and certificate checks are in the separate supplementary presentation.","responses/sol_medium/g2024-e2-v4-q2/response.txt; responses/sol_medium/g2024-e2-v4-q2/execution/stdout.txt; verified-examples.json / matching")
add('Sensitivity checks','ROBUSTNESS',1,sensitivity,'The development sensitivity removes six previously used pilot tasks but uses newly collected compact-run answers. The interpretation sensitivity separately removes the two conditional coloring tasks. The subsets overlap, and neither defines a new benchmark or a fresh held-out sample. Rates differ because the denominator changes; counts are shown to make that transparent. The Qwen checklist advantage and the ordering of the SOL settings persist descriptively on both subsets. Family-level counts are in the separate supplementary presentation, with small nonindependent groups clearly labeled.','statistics/analysis.json / interpretation_sensitivity and pilot_exposure_sensitivity',appendix=False,framed=False)
add("Limits and assessment provenance","SCOPE",2,limitations,"One generation per unit cannot establish repeatability over seeds. The bootstrap is conditional on the retained responses and grades and keeps both tracks within each task. Related templates and the selected exam set limit generalization. Different provider budgets prevent equal-compute claims. Initial AI review was unblinded and used post-hoc references; a subsequent independent human review was carried out, without independent pre-adjudication ratings or an agreement statistic. Two coloring interpretations remain conditional.","statistics/analysis.json / definitions; protocol/review-protocol.json; protocol/human-acceptance.json")
add("Main findings","DISCUSSION",2,conclusions,"Conclude with the aggregate contrasts and their practical scope. The checklist yields eight additional strict Qwen successes, from ten gains and two losses, while success remains low under all tested Qwen settings. SOL high is at the observed ceiling; medium has three fewer strict successes and lower median service latency. The checklist adds no success at that ceiling. These are benchmark-conditional descriptive findings, not seed-robust causal estimates or architecture-level rankings. The one matching illustration clarifies the metric and is not a basis for estimating error frequencies.","statistics/analysis.json; statistics/paired-contrasts.csv")
MAIN=len(spec)

add('Full outcomes','BACKUP',1,summary,'These are frozen derived statistics linked to the retained judgments. Criterion denominators differ by task; do not describe the credit column as standardized subquestion accuracy. Verdict correct can coexist with strict failure when format or execution requirements are not met. The explanation scale is zero to four.','statistics/condition-summary.csv; statistics/analysis.json',appendix=True,framed=False)
add('All paired contrasts','BACKUP',1,allcontrasts,'All six prespecified comparisons are shown here, including the two cross-provider gaps. The cross-provider values compare tested services rather than equal compute, pinned architectures or equally budgeted generations.','statistics/paired-contrasts.csv; protocol/config.json',appendix=True,framed=False)
add('Family counts','BACKUP',1,family,'The family map is exploratory and mutually exclusive. It is not a source of independent repeated observations and does not establish broad task-family performance. The purchasing group has one task.','statistics/by-family.csv; statistics/analysis.json / exploratory_family_assignment',appendix=True,framed=False)
add('Technical settings','BACKUP',1,technical,'The loaded Qwen model was checked for the full requested context on GPU. Its observed GPU allocation was 14,901,083,264 bytes. CPU model and installed RAM are not inferred from the current host. SOL serving hardware is unknown. The sandbox controls apply after collection, not to serving compute.','protocol/config.json; protocol/environment.json',appendix=True,framed=False)
add('Collection and execution','BACKUP',2,collection,'The one final-content failure is a genuine retained provider outcome, not an unresolved grading cell. The provider response reports done_reason length, eval_count 16384 and empty message.content; metadata additionally retains a downstream KeyError only. This slide distinguishes that response failure from post-collection program errors. The elapsed window includes collection overhead; summed provider latency is about twelve point three two hours and is not the same quantity. The sandbox isolates code; no submitted program was rerun while preparing these slides.','statistics/analysis.json / totals; collection/missing-final-metadata.json; verified-examples.json / collection; responses/sol_medium/g2024-e2-v4-q2/execution/result.json',appendix=True,framed=False)
add('Structured input','BACKUP',2,inputs,'The original exam language is Russian, but all compact-study conditions received English translations and identical structured objects. No source PDFs or images were attached. In this actual task, preserving the start vertex and requested Prim trace matters: a different algorithm or a fabricated weight does not meet the task. The displayed graph is rendered from the delivered object, not supplied to the model as an image. Source and translation checks were AI checks; the later reported answer-and-grading review does not separately establish transcription validity.','tasks/g2024-e1-v3-q2.json; responses/qwen_base/g2024-e1-v3-q2/rendered_request.json',appendix=True,framed=False)
add('Hamiltonian witness audit','BACKUP',2,ham_case,'These cycles were parsed from the retained response text, not invented illustrations. The plain cycle lists every vertex once but includes one absent edge, twelve–fourteen; it incorrectly calls that edge e24. The frozen object gives e24 as twelve–thirteen. The checklist cycle is one–twelve–three–four–five–thirteen–eight–nine–ten–eleven–two–fourteen–six–seven–fifteen–one. I checked closure, distinct coverage and every edge against the delivered object. Thus answer-only grading would miss a material certificate error. This is one paired realization, not proof the checklist always repairs such errors.','responses/qwen_base/g2024-e1-v1-q3/response.txt; responses/qwen_check/g2024-e1-v1-q3/response.txt; tasks/g2024-e1-v1-q3.json; verified-examples.json / hamiltonian',appendix=True,framed=False)
add('Prim trace audit','BACKUP',2,prim_case,'The first four edge selections agree: S–B1 weight three, S–T1 four, T1–M1 two, and B1–B2 four. The plain response then invents B2–M2 weight three. The real weight-three edge is M2–T2, which is not yet crossing because neither endpoint is reached. The checklist next uses M1–M2 five, bringing M2 in, then M2–T2 three. The full checklist trace was checked edge by edge for membership, given weights, one new vertex per step, minimum crossing weight and total fifty-four. Do not call the plain fifty-seven a merely suboptimal spanning tree: its selected edge set is infeasible on the actual input.','responses/qwen_base/g2024-e1-v3-q2/response.txt; responses/qwen_check/g2024-e1-v3-q2/response.txt; verified-examples.json / prim',appendix=True,framed=False)
add('Full Prim trace','BACKUP',1,prim_trace,'This is the sequence parsed from qwen_check, not only an independent reference sequence. The presentation evidence checker validates each edge, weight, cut and cumulative sum directly against the delivered graph.','responses/qwen_check/g2024-e1-v3-q2/response.txt; verified-examples.json / prim',appendix=True,framed=False)
add('Matching certificate contradiction','BACKUP',2,matching_case,'The diagram highlights the actual ten-edge matching printed by the retained program, not a generic matching example. I verified every saved state and the alternating-edge symmetric-difference flip for all four augmenting paths without executing the program. The written text claims maximum eight using S equal to r1c1, r1c3, r2c1, r2c3 and a false decomposition into four triangles plus four isolates. Direct connectivity on the delivered graph gives two seven-vertex components and two singletons; o(G−S)=4, not eight. The code output itself prints these correct components and reaches ten. The grade is sensitive to the stated all-required-claims endpoint: code-output-only assessment would pass this unit. Two other SOL failures have correct matching value eight but false written component certificates; the remaining SOL failure is an incomplete final answer.','responses/sol_medium/g2024-e2-v4-q2/response.txt; responses/sol_medium/g2024-e2-v4-q2/execution/stdout.txt; tasks/g2024-e2-v4-q2.json; verified-examples.json / matching',appendix=True,framed=False)
add('Residual matching graph','BACKUP',1,matching_components,'Edges e27 and e28 join the two top triangles through r1c2, while e41 and e42 similarly join the bottom parts through r2c2. Those edges make the components seven vertices each, invalidating the prose claim of four triangles and four isolates. The retained program prints the correct components, so this is an explanation/output contradiction rather than a failed program.','tasks/g2024-e2-v4-q2.json; responses/sol_medium/g2024-e2-v4-q2/response.txt; responses/sol_medium/g2024-e2-v4-q2/execution/stdout.txt',appendix=True,framed=False)
add('Greedy-coloring interpretation','BACKUP',2,coloring_slide,'This figure uses the actual task graph and two concrete runs found by exhaustively exploring minimum-current-degree tie choices while constructing each residual maximal independent set. Three classes can be TL TR BL BR; ML MC MR; TC BC. Five classes can be TL MC BR; TR ML; TC BL; MR; BC. Both are valid under the explored rule, so an asserted three-color trace is not by itself evidence that exactly five is impossible. Current grading assumes exactly five; the original English statement and unspecified course rule leave an interpretation question. The second flagged task is g2025-e2-v3-q2. No alternate-reading regrade or new generation was performed.','tasks/g2024-e2-v3-q1.json; references/g2024-e2-v3-q1.json; verified-examples.json / greedy_coloring',appendix=True,framed=False)
add('Review provenance','BACKUP',1,review,'The source manifest distinguishes original initial AI judgments from the later user-reported acceptance record. Neither reviewer identity nor date is being imposed as a new requirement. The important scientific distinction is that the existing grades originated from post-hoc unblinded AI review; reported human acceptance is subsequent and is not a second independent blind rating set. Source transcription and English translation checks are separate from answer-and-grading acceptance.','protocol/review-protocol.json; protocol/double-check.json; protocol/human-acceptance.json',appendix=True,framed=False)
add('Evidence and reproduction','BACKUP',1,reproduction,'A fresh copy of this supplement has selected raw evidence and the frozen aggregate exports; the full 564-response archive remains local. The evidence preparation script reads that archive and verifies the selected examples using trusted mathematical checks. It does not execute submitted Python. The separate original statistics verifier reproduces score aggregates and the task bootstrap intervals; neither script turns the AI grading into independent human adjudication.','source-manifest.json; verified-examples.json; statistics/analysis.json',appendix=True,framed=False)

assert MAIN==13 and len(spec)==27

def make(progressive,supplement=False):
 prs=Presentation();prs.slide_width=Inches(W);prs.slide_height=Inches(H)
 prs.core_properties.title='Complete-solution correctness on graph-theory exam tasks'+(' — supplementary material' if supplement else '')
 prs.core_properties.subject='Evidence-led compact study of Qwen3-14B and SOL';prs.core_properties.author='Graph Exercise Benchmark'
 mapping=[]
 for i,sp in enumerate(spec):
  if sp['appendix'] != supplement:continue
  stages=range(1,sp['steps']+1) if progressive and not sp['appendix'] else [sp['steps']]
  for k in stages:
   s=prs.slides.add_slide(prs.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(BG);sp['draw'](s,k)
   logical=str(i+1).zfill(2) if i<MAIN else 'B'+str(i-MAIN+1)
   if not sp['framed']:
    txt(s,sp['section'],.26,.19,11.75,.23,8.5,color=MUTED);txt(s,logical,12.5,.19,.54,.23,8.5,color=MUTED)
    short=sp['sources'].split(';')[0];txt(s,'Evidence: '+short,.3,7.23,11.82,.2,8,color=MUTED)
    if progressive and sp['steps']>1 and not sp['appendix']:txt(s,f'{k}/{sp["steps"]}',12.47,7.19,.6,.22,8,color=MUTED)
   s.notes_slide.notes_text_frame.text=sp['notes']+'\n\nPRIMARY / DERIVED SOURCES:\n'+sp['sources']+f'\nLogical slide {logical}; reveal {k}/{sp["steps"]}.'
   mapping.append(dict(physical_slide=len(prs.slides),logical_slide=logical,title=sp['title'],reveal=k,total_reveals=sp['steps'],appendix=sp['appendix']))
 name='graph-benchmark-'+('supplement' if supplement else 'progressive' if progressive else 'static')+'-v4';prs.save(OUT/(name+'.pptx'))
 (OUT/(name+'-map.json')).write_text(json.dumps(mapping,indent=2)+'\n');return len(prs.slides)
counts=dict(static=make(False),progressive=make(True),supplement=make(False,True),main=MAIN,backup=len(spec)-MAIN)
notes=['# Evidence-led research talk: speaker notes','',f'{MAIN} main slides, approximately 10–12 minutes, with {len(spec)-MAIN} backup slides in a separate supplementary presentation.','']
for i,sp in enumerate(spec):notes += [f'## {i+1 if i<MAIN else "B"+str(i-MAIN+1)}. {sp["title"]}','',sp['notes'],'','Sources: '+sp['sources'],'']
(OUT/'speaker-notes-v4.md').write_text('\n'.join(notes))
with (OUT/'slide-sources-v4.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['logical_slide','title','sources','contribution'],lineterminator='\n');writer.writeheader()
 for i,sp in enumerate(spec):writer.writerow(dict(logical_slide=str(i+1) if i<MAIN else 'B'+str(i-MAIN+1),title=sp['title'],sources=sp['sources'],contribution=sp['notes']))
manifest={'revision':4,'counts':counts,'source_priority':'Frozen primary requests, structured objects, responses, retained execution and original decisions; statistical exports are derived; earlier slides are not evidence.',
 'grading_changes':0,'new_generation':False,'submitted_code_executed':False,'input_sha256':{str(p.relative_to(E)):hashlib.sha256(p.read_bytes()).hexdigest() for p in E.rglob('*') if p.is_file()}}
(OUT/'build-manifest-v4.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(counts))
