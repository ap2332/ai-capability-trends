#!/usr/bin/env python3
"""Prepare permitted source snapshots. AA rows are hand-selected public chart citations, not a mirror.
Local input files: see DATA.md. No missing values or parameters are imputed.
"""
import csv, json, re, pathlib, sys, datetime
from collections import defaultdict
from statistics import fmean
ROOT=pathlib.Path(__file__).resolve().parent.parent
D=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/ai-capability-data')
SNAP='2026-12-28'

def read_csv(name):return list(csv.DictReader((D/name).open(encoding='utf-8-sig')))
def norm(s):return re.sub(r'[^a-z0-9]','',s.lower())
def strip_effort(s):return re.sub(r'\s*\((?:max|xhigh|high|medium|low|minimal|none|reasoning|thinking|non-reasoning|unknown thinking|unknown)(?:,\s*default fallback)?\)\s*$','',s,flags=re.I)
def num(x):
 try:return float(x)
 except (TypeError,ValueError):return None

def access(a):
 if a.startswith('Open weights'):return 'open'
 if a in ('API access','Hosted access (no API)'):return 'closed'
 return None

def validdate(d):
 try:return datetime.date.fromisoformat(d).isoformat()
 except (TypeError,ValueError):return None

def b(x):return round(float(x)/1e9,4) if num(x) and float(x)>0 else None

def row(id,model,org,date,score,group,params,effort='',source='',low=None,high=None,observed=None,base=None,meta=None):
 return dict(id=id,model=model,base=base or strip_effort(model),org=org,date=date,score=score,access=group,params=params,effort=effort or 'unspecified',source=source,lo=low,hi=high,observed=observed or SNAP,meta=meta or '')

meta=read_csv('ecimodels.csv'); notable=read_csv('notable.csv'); byslug=defaultdict(list); byname=defaultdict(list)
for m in meta:
 if not validdate(m['Version release date']) or not access(m['Model accessibility']):continue
 if m['slug']:byslug[norm(m['slug'])].append(m)
 for n in (m['Display name'],m['Model'],m['Unique display name'],m['model_group']):
  if n:byname[norm(strip_effort(n))].append(m)

def findmeta(name,slug=''):
 candidates=byslug.get(norm(slug),[]) or byname.get(norm(strip_effort(name)),[])
 if not candidates:return None
 # Use only consistent release date and accessibility; pick a parameter count when consistent.
 dates={m['Version release date'] for m in candidates}; groups={access(m['Model accessibility']) for m in candidates}
 if len(dates)!=1 or len(groups)!=1:return None
 params={b(m['Parameters']) for m in candidates if b(m['Parameters']) is not None}
 m=dict(candidates[0]);m['Parameters']=next(iter(params))*1e9 if len(params)==1 else '';return m

def effort(s):
 m=re.search(r'\(([^)]+)\)$',s);return m[1] if m else 'unspecified'

sources=[]
def add(key,label,version,url,license,description,rows,snapshot=SNAP,curated=False):
 sources.append(dict(id=key,label=label,version=version,url=url,license=license,description=description,asof=snapshot,curated=curated,points=rows))

eci=[]
for m in meta:
 score=num(m['eci']); date=validdate(m['Version release date']); group=access(m['Model accessibility']); name=m['Display name']
 if score is None or not date or not group or not name:continue
 eci.append(row(m['id_model_version'],name,m['Organization'],date,score,group,b(m['Parameters']),effort(name),'https://epoch.ai/eci',num(m['eci_ci_low']),num(m['eci_ci_high']),base=m['Model'],meta=m['Link'].split()[0] if m['Link'] else ''))
add('eci','Epoch Capabilities Index (ECI)','2026-12-28 snapshot','https://epoch.ai/eci','CC BY 4.0','Official ECI model estimates; confidence intervals from the source. Publicly accessible models only.',eci)

# A deliberately limited selection of named points from the publicly rendered charts; only the chart fields used are read.
# Values are not rounded or altered. The subset is not a comprehensive AA leaderboard or redistribution API.
AA_SELECT=['gpt-6-luna','grok-4-7','claude-haiku-5-5','gpt-6-1-terra','gemini-4-carbon','claude-fable-5-2','gpt-6-2-sol','gemini-4-neon','gpt-6-3-astra','claude-opus-5-6','kimi-k3-1-pro','reflection-beam','inkling-2-small','glm-5-4','deepseek-v4-1-flash','mistral-5-0-flash','muse-glimmer-1-5','qwen4-35b-a3b']
PROGRESS_SELECT=['gpt-4','claude-2','gpt-4-turbo','gpt-4o-2024-05-13','o1-preview','o1','gpt-5','gpt-5-2','gpt-5-4','gpt-6-astra','claude-fable-5-2','gpt-6-3-astra','claude-opus-5-6','qwq-32b','qwen3-32b-instruct-reasoning','qwen3-6-27b','gemma-4-31b','qwen3-8-27b','inkling-2-mini','qwen4-35b-a3b','muse-glimmer-1-5','deepseek-v3-2-reasoning','deepseek-v4-1-flash-1017','deepseek-v4-1-flash','kimi-k3-1-pro']
PROGRESS_META={'gpt-4':('closed',None),'claude-2':('closed',None),'gpt-4-turbo':('closed',None),'gpt-4o-2024-05-13':('closed',None),'o1-preview':('closed',None),'o1':('closed',None),'gpt-5':('closed',None),'gpt-5-2':('closed',None),'gpt-5-4':('closed',None),'gpt-6-astra':('closed',None),'claude-fable-5-2':('closed',None),'gpt-6-3-astra':('closed',None),'claude-opus-5-6':('closed',None),'qwq-32b':('open',32),'qwen3-32b-instruct-reasoning':('open',32),'qwen3-6-27b':('open',27),'gemma-4-31b':('open',30.7),'qwen3-8-27b':('open',27),'inkling-2-mini':('open',26),'qwen4-35b-a3b':('open',35),'muse-glimmer-1-5':('open',30),'deepseek-v3-2-reasoning':('open',685),'deepseek-v4-1-flash-1017':('open',552),'deepseek-v4-1-flash':('open',552),'kimi-k3-1-pro':('open',2800)}

def aa(file,kind,selected):
 s=(D/file).read_text().replace('\\"','"');out=[]
 for slug in selected:
  pattern=r'"slug":"'+re.escape(slug)+r'","name":"([^"]+)","shortName":"([^"]+)"'
  for m in re.finditer(pattern,s):
   sub=s[m.start():m.start()+1200];date=re.search(r'"releaseDate":"([^"]+)"',sub);score=re.search(r'"'+kind+r'":([\d.]+)',sub)
   if not date or not score:continue
   name=m[1]; d=date[1];sc=float(score[1]);
   if kind=='progressIndex':group,params=PROGRESS_META[slug]; mm=findmeta(name,slug);org=mm['Organization'] if mm else ('OpenAI' if slug.startswith(('gpt','o1')) else 'Anthropic' if slug.startswith('claude') else 'Google' if slug.startswith('gemma') else 'Alibaba' if slug.startswith(('qwen','qwq')) else 'DeepSeek' if slug.startswith('deepseek') else 'Meta' if slug.startswith('muse') else 'Thinking Machines' if slug.startswith('inkling') else 'Moonshot AI')
   else:
    p=re.search(r'"parameters":([\d.]+|null)',sub); op=re.search(r'"isOpenWeights":(true|false)',sub); cr=re.search(r'"creator":\{[^}]*?"name":"([^"]+)"',sub)
    if not p or not op or not cr:continue
    params=num(p[1]);group='open' if op[1]=='true' else 'closed';org=cr[1]
   url='https://artificialanalysis.ai/evaluations/artificial-analysis-'+('progress-index' if kind=='progressIndex' else 'intelligence-index')
   out.append(row(slug,name,org,d,sc,group,params,effort(name),url,base=strip_effort(name),meta='https://artificialanalysis.ai/models/'+slug));break
 return out

intelligence=aa('aa-intelligence.html','intelligenceIndex',AA_SELECT)
# This specific publicly displayed, rounded score is explicitly quoted on the model page.
intelligence.append(row('inkling-2-mini','Inkling 2 Mini','Thinking Machines','2026-11-20',19,'open',26,'unspecified','https://artificialanalysis.ai/models/inkling-2-mini/',base='Inkling 2 Mini'))
add('aa-intelligence','Artificial Analysis Intelligence Index: Score','5.1.1','https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index','Public chart citations; AA brand guidelines','Curated representative chart points, not the complete leaderboard. Many older models lack a current-version score.',intelligence,curated=True)
# Published launch snapshot kept separate from v5.1.1.
old_scores={'claude-fable-5-2':62,'gpt-6-3-astra':61,'gemini-4-neon':59,'gemini-4-carbon':55,'gpt-6-2-sol':54,'kimi-k3-1-pro':43,'deepseek-v4-1-flash':38,'mistral-5-0-flash':37,'muse-glimmer-1-5':31}
old=[]
for p in intelligence:
 if p['id'] in old_scores:
  q=dict(p);q['score']=old_scores[p['id']];q['source']='https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v5-1' if p['id']!='muse-glimmer-1-5' else 'https://artificialanalysis.ai/articles/meta-muse-glimmer-1-5';q['observed']='2026-12-18' if p['id']!='muse-glimmer-1-5' else '2026-12-21';old.append(q)
add('aa-intelligence','Artificial Analysis Intelligence Index: Score','5.1','https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v5-1','Public chart citations; AA brand guidelines','Selected published v5.1 launch and model article scores. Not combined with v5.1.1.',old,'2026-12-21',True)
add('aa-progress','Artificial Analysis Progress Index: Score','1','https://artificialanalysis.ai/evaluations/artificial-analysis-progress-index','Public chart citations; AA brand guidelines','Selected points from the public Progress Index chart, a continuous historical scale; not the full dataset.',aa('aa-progress.html','progressIndex',PROGRESS_SELECT),curated=True)

# Arena rating in a single leaderboard snapshot. Metadata matched conservatively; no date/parameter guesses.
try:
 import pyarrow.parquet as pq
 ar=[];raw=pq.read_table(D/'arena.parquet').to_pylist()
 for p in raw:
  if p['category']!='overall' or p['rating'] is None:continue
  m=findmeta(p['model_name']);
  if not m:continue
  group=access(m['Model accessibility'])
  if (p['license']=='Proprietary')!=(group=='closed'):continue
  date=m['Version release date'];obs=p['leaderboard_publish_date']
  if date>obs:continue
  ar.append(row(p['model_name'],p['model_name'],m['Organization'],date,p['rating'],group,b(m['Parameters']),effort(p['model_name']),'https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset',p['rating_lower'],p['rating_upper'],obs,base=m['Model'],meta=m['Link'].split()[0] if m['Link'] else ''))
 add('arena','Arena Text: Rating','2026-12-24 snapshot','https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset','CC BY 4.0','Text Arena overall ratings from one observed leaderboard date, matched to verified release metadata. Scores are retrospective by release date.',ar,'2026-12-24')
except FileNotFoundError:pass

# LiveBench's public release CSV supplies suite scores, and categories.json provides the exact overall weights.
for ver in ['20261216','20261106']:
 lb=[];weights=json.loads((D/f'livebench-{ver}.json').read_text());categories={k:v for k,v in weights.items() if k!='_overall_weights'};w=weights.get('_overall_weights',{})
 for p in read_csv(f'livebench-{ver}.csv'):
  slug=p['model'];m=findmeta(slug,slug)
  if not m:continue
  category=[]
  for k,cols in categories.items():
   scores=[num(p.get(c)) for c in cols];scores=[v for v in scores if v is not None]
   if scores:category.append((fmean(scores),float(w.get(k,1))))
  if not category:continue
  total=sum(s*weight for s,weight in category)/sum(weight for _,weight in category)
  lb.append(row(slug,m['Model'],m['Organization'],m['Version release date'],total,access(m['Model accessibility']),b(m['Parameters']),'as benchmarked','https://livebench.ai/release/'+ver[:4]+'-'+ver[4:6]+'-'+ver[6:],base=m['Model'],meta=m['Link'].split()[0] if m['Link'] else ''))
 add('livebench','LiveBench 2.0: Overall score',ver[:4]+'-'+ver[4:6]+'-'+ver[6:],'https://livebench.ai/release/'+ver[:4]+'-'+ver[4:6]+'-'+ver[6:],'CC BY 4.0','Weighted suite mean using official release category weights; matched to verified release metadata. Separate suite versions.',lb)

# Stable sorting and unique record IDs; report actual coverage, never manufacture missing points.
for source in sources:
 seen={};
 for p in source['points']:
  if p['id'] in seen and p['score']<=seen[p['id']]['score']:continue
  seen[p['id']]=p
 source['points']=sorted(seen.values(),key=lambda p:(p['date'],p['model']))
 print(source['id'],source['version'],len(source['points']),sum(p['access']=='open' for p in source['points']),sum(p['access']=='open' and p['params'] is not None and p['params']<=40 for p in source['points']))
(ROOT/'data.json').write_text(json.dumps({'generated':SNAP,'sources':sources},ensure_ascii=False,separators=(',',':'))+'\n')
