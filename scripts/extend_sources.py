#!/usr/bin/env python3
"""Import explicitly licensed benchmark result files. Do not fetch AA or merge scores across versions.
Download metadata from https://epoch.ai/data/benchmarked_models.csv (eci.csv)
and https://epoch.ai/data/notable_ai_models.csv (notable.csv).
Obtain llmrun.csv and llmrun-snapshot.json from the dataset's
data/latest/scores.csv and snapshot.json at the pinned snapshot/tag.
HELM files: public crfm-helm-public GCS bucket, project capabilities or lite,
benchmark_output/releases/<version>/groups/json/core_scenarios_accuracy.json and summary.json.
LiveBench v1: https://livebench.ai/v1/table_<YYYY_MM_DD>.csv and categories_<YYYY_MM_DD>.json.
Use the filename mappings below; retain the original provider data and dates locally.
"""
import csv,json,re,datetime,sys,pathlib,math
from collections import defaultdict,Counter
from statistics import fmean
ROOT=pathlib.Path(__file__).resolve().parent.parent
D=pathlib.Path(sys.argv[1])
ASOF='2026-12-28'
def rows(file):return list(csv.DictReader((D/file).open(encoding='utf-8-sig')))
def data(file):return json.loads((D/file).read_text())
def norm(v):return re.sub('[^a-z0-9]','',v.lower())
def num(v):
 try:
  f=float(v);return f if math.isfinite(f) else None
 except (ValueError,TypeError):return None
def date(v):
 try:return datetime.date.fromisoformat(v).isoformat()
 except (ValueError,TypeError):return None
def access(v):
 if v.startswith('Open weights'):return 'open'
 if v in ('API access','Hosted access (no API)'):return 'closed'
 return None
def params(v):
 n=num(v);return round(n/1e9,4) if n and n>0 else None
def first_url(v):return next((x for x in v.split() if x.startswith('https://')),'')
meta=defaultdict(list)
for r in rows('eci.csv'):
 d=date(r['Version release date']);g=access(r['Model accessibility'])
 if not d or not g:continue
 m={'date':d,'access':g,'params':params(r['Parameters']),'org':r['Organization'],'base':r['Model'],'meta':first_url(r['Link']),'origin':'Epoch benchmarking metadata'}
 for k in {r['Display name'],r['Unique display name'],r['Model'],r['model_group'],r['slug'],r['id_model_version']}:
  if k:meta[norm(k)].append(m)
notable=defaultdict(list)
for r in rows('notable.csv'):
 d=date(r['Publication date']);g=access(r['Model accessibility'])
 if not d or not g:continue
 m={'date':d,'access':g,'params':params(r['Parameters']),'org':r['Organization'],'base':r['Model'],'meta':first_url(r['Link']),'origin':'Epoch notable model metadata'}
 notable[norm(r['Model'])].append(m)

# Only strip explicit reasoning configurations and dates listed as model variants.
def strip_setting(n):
 return re.sub(r'\s*\((?:max|xhigh|high|medium|low|minimal|none|reasoning|thinking|extended thinking|[\d]+k thinking|no thinking|unknown)(?:,\s*default fallback)?\)$','',n,flags=re.I)
def candidate(names,group=None,before=ASOF,exact_date=None):
 for n in names:
  if not n:continue
  for index in (meta,notable):
   ms=[x for x in index.get(norm(n),[]) if x['date']<=before and (group is None or x['access']==group) and (exact_date is None or x['date']==exact_date)]
   if not ms:continue
   if len({(x['date'],x['access']) for x in ms})!=1:continue
   ps={x['params'] for x in ms if x['params'] is not None}
   m=dict(ms[0]);m['params']=next(iter(ps)) if len(ps)==1 else None
   return m
 return None
def modelmeta(n,group=None,before=ASOF):
 # A date written in the benchmark identity is a disambiguator, not an inferred release date.
 exact=None
 datepattern=r'\s*\((\d{4}-\d{2}-\d{2}|\d{8}|[A-Za-z]{3} \d{2}, \d{4})(?:, extended thinking)?\)$'
 match=re.search(datepattern,n)
 base=strip_setting(n)
 if match:
  v=match.group(1)
  for fmt in ('%Y-%m-%d','%Y%m%d','%b %d, %Y'):
   try:exact=datetime.datetime.strptime(v,fmt).date().isoformat();break
   except ValueError:pass
  base=n[:match.start()]
 names=[n,strip_setting(n)]
 m=candidate(names,group,before)
 if m:return m
 if exact:
  # Require a match with the exact published date before dropping a dated variant.
  m=candidate([base],group,before,exact)
  if m:return m
 return None
def point(id,name,m,score,effort,source,obs,lo=None,hi=None):
 return dict(id=id,model=name,base=m['base'],org=m['org'],date=m['date'],score=score,access=m['access'],params=m['params'],effort=effort or 'as benchmarked',source=source,lo=lo,hi=hi,observed=obs,meta=m['meta'],metadata_origin=m['origin'])
def addsource(id,name,version,publisher,url,license,description,asof,points,total,forecast=True,bounded=False):
 out=dict(id=id,label=name,version=version,publisher=publisher,url=url,license=license,description=description,asof=asof,curated=False,points=sorted(points,key=lambda p:(p['date'],p['model'])),source_count=total,forecast=forecast,bounded=bounded)
 assert points,id
 print(id,'rows',len(points),'of',total,'dates',out['points'][0]['date'],out['points'][-1]['date'],'access',Counter(p['access'] for p in points),'small',sum(p['access']=='open' and p['params'] is not None and p['params']<=40 for p in points))
 return out
new=[]
# LLmrun's published model-level composite, which uses the highest reported setting by benchmark.
# Dated API snapshot identifiers and publisher aliases verified against Epoch
# model/version metadata; release dates come from the matched record, not the name.
llmrun_alias={
 'Muse Wonder 1.0':'muse-wonder',
 'Qwen3.8 Max (Sep 02)':'qwen3-8-max-0902',
 'Claude Opus 4.5 (Nov 01, 2025)':'claude-opus-4-5',
 'GPT 5 Pro (Oct 06, 2025)':'gpt-5-pro',
 'Grok 4 (Jul 09)':'grok-4',
 'Gemini 2.5 Pro Preview (Jun 05)':'gemini-2-5-pro-jun-2025',
 'Gemini 2.5 Pro Exp (Mar 25)':'Gemini 2.5 Pro Exp (Mar 2025)',
 'Gemini 2.5 Pro Preview (May 06)':'gemini-2-5-pro-may-2025',
 'Claude Opus 4 (May 14, 2025)':'claude-opus-4',
 'Claude Haiku 4.5 (Oct 01, 2025)':'claude-haiku-4-5',
 'GPT 5.4 2026 03.05':'gpt-5-4',
 'Claude 3.7 Sonnet (Feb 19, 2025)':'claude-3-7-sonnet',
 'Claude Sonnet 4 (May 14, 2025)':'claude-sonnet-4',
 'GPT 5.2 2025 12.11':'gpt-5-2',
 'Gemini 2.5 Flash Preview (Apr 17)':'gemini-2-5-flash-apr-2025',
 'GPT 4.5 Preview (Feb 27, 2025)':'gpt-4-5',
 'GPT 5.4 Nano 2026 03.17':'gpt-5-4-nano',
 'GPT 5.1 2025 11.13':'gpt-5-1',
 'GPT 5.4 Mini 2026 03.17':'gpt-5-4-mini',
 'Claude 3.5 Sonnet (Oct 22, 2024)':'Claude 3.5 Sonnet (October 2024)',
 'GPT 4 (Jun 13)':'gpt-4-jun-2023',
 'GPT 3.5 Turbo (Jan 25)':'gpt-3-5-turbo-jan-2024',
}
snapshot=data('llmrun-snapshot.json');obs=snapshot['snapshot_date'];ll=[];missing=[]
for r in rows('llmrun.csv'):
 n=r['model'];g='open' if r['open_weights']=='true' else 'closed' if r['open_weights']=='false' else None
 if not g:continue
 m=modelmeta(n,g,obs)
 if not m and n in llmrun_alias:m=candidate([llmrun_alias[n]],g,obs)
 if not m and g=='open' and date(r['release_date']) and r['release_date']<=obs and r['publisher'] and r['hf_repo']:
  # Publisher explicitly supplies open-model release dates and total parameters; no guesses.
  m={'date':r['release_date'],'access':g,'params':num(r['params_total_b']),'org':r['publisher'],'base':n,'meta':'https://huggingface.co/'+r['hf_repo'],'origin':'llmrun published metadata'}
 if not m:missing.append(n);continue
 score=num(r['score'])
 if score is None:continue
 ll.append(point('llmrun-'+r['rank'],n,m,score,'as benchmarked','https://huggingface.co/datasets/llmrun/llmrun-composite-score',obs,num(r['score_low_90']),num(r['score_high_90'])))
print('llmrun unmatched:',missing)
new.append(addsource('llmrun','llmrun Composite Score',snapshot['methodology_version']+' · '+obs,'llmrun','https://llmrun.dev/benchmark/llmrun-score','CC BY 4.0','Model-level IRT composite of independent results. Closed model scores combine highest reported setting per benchmark; 90% intervals. Snapshot is not current.',obs,ll,snapshot['models']))
# Use the exact open-model metadata from the published llmrun snapshot for
# named weight variants shared with HELM; retain the original provenance.
for p in ll:
 if p['access']=='open':
  meta[norm(p['model'])].append({k:p[k] for k in ('date','access','params','org','base','meta')}|{'origin':p['metadata_origin']})
# HELM official aggregate tables. Keep Capabilities and Lite separate; win rates depend on the evaluated set.
# Explicit aliases refer only to the same model/version with confirmed Epoch metadata.
alias={
 'Claude 4 Sonnet (20250514)':'Claude Sonnet 4','Claude 4 Sonnet (20250514, extended thinking)':'Claude Sonnet 4',
 'Claude 4 Opus (20250514)':'Claude Opus 4','Claude 4 Opus (20250514, extended thinking)':'Claude Opus 4',
 'Claude 4.5 Sonnet (20250929)':'Claude Sonnet 4.5','Claude 4.5 Haiku (20251001)':'Claude Haiku 4.5',
 'Claude 3.5 Sonnet (20241022)':'Claude 3.5 Sonnet (October 2024)',
 'Claude 2.0':'Claude 2','GPT-4 Turbo (1106 preview)':'GPT-4 Turbo (Nov 2023)','GPT-4 (0613)':'GPT-4 (Jun 2023)',
 'GPT-3.5 Turbo (0613)':'gpt-3-5-turbo-jun-2023','Llama 3.1 Instruct Turbo (405B)':'Llama 3.1-405B',
 'Llama 3.3 Instruct Turbo (70B)':'Llama 3.3 70B','Llama 3.2 Vision Instruct Turbo (11B)':'Llama 3.2 11B',
 'Qwen2.5 Instruct Turbo (72B)':'Qwen2.5 Instruct (72B)',
 'Mixtral (8x7B 32K seqlen)':'Mixtral 8x7B','Mixtral Instruct (8x7B)':'Mixtral 8x7B',
 'Gemma 2 Instruct (27B)':'Gemma 2 27B IT','Gemma 2 Instruct (9B)':'Gemma 2 9B IT',
 'Llama 3.1 Instruct Turbo (70B)':'Llama 3.1 70B Instruct',
 'Llama 3.1 Instruct Turbo (8B)':'Llama 3.1 8B Instruct',
 'Llama 4 Maverick (17Bx128E) Instruct FP8':'Llama 4 Maverick 17B 128E Instruct',
 'Llama 4 Scout (17Bx16E) Instruct':'Llama 4 Scout 17B 16E Instruct',
 'Qwen2.5 Instruct Turbo (7B)':'Qwen2.5 7B Instruct',
 'Qwen2 Instruct (72B)':'Qwen2 72B Instruct',
 'Qwen3 235B A22B FP8 Throughput':'Qwen3 235B A22B',
 'Qwen3 235B A22B Instruct 2507 FP8':'Qwen3 235B A22B Instruct 2507',
 'GLM-4.5-Air-FP8':'GLM 4.5 Air',
 'GPT-3.5 (text-davinci-002)':'GPT-3.5 (davinci-002)',
 'Mistral Large 2 (2407)':'Mistral Large 2',
 'Mistral Small 3.1 (2503)':'Mistral Small 3.1 24B Instruct 2503',

}
for key,file,summary,label,url,metric in [
 ('helm','helm-accuracy.json','helm-summary.json','HELM Capabilities: Mean score (%)','https://crfm.stanford.edu/helm/capabilities/v1.15.0/','Mean score'),
 ('helm-lite','helm-lite-accuracy.json','helm-lite-summary.json','HELM Lite: Mean win rate (%)','https://crfm.stanford.edu/helm/lite/v1.13.0/','Mean win rate')]:
 table=data(file);info=data(summary);obs=info['date'];assert table['header'][1]['value']==metric;matched=[];missing=[]
 for i,r in enumerate(table['rows']):
  n=r[0]['value'];score=num(r[1]['value']);m=modelmeta(n,before=obs)
  if not m and n in alias:m=candidate([alias[n]],before=obs)
  if not m:missing.append(n);continue
  if score is None or not 0<=score<=1:continue
  effort='thinking' if 'extended thinking' in n else 'as benchmarked'
  matched.append(point(key+'-'+str(i),n,m,score*100,effort,url,obs))
 print(key,'unmatched:',missing)
 new.append(addsource(key,label,info['release'],'Stanford CRFM HELM',url,'HELM open research results; Apache-2.0 attribution','Official aggregate from a frozen HELM release, converted from fraction to percent. Only matched model identities; no cross-release comparison.',obs,matched,len(table['rows']),forecast=False,bounded=True))
# Compare the first and final v1 question suites independently. A suite date
# is not a model release date or the date of this retrieval.
for version,csvfile,catsfile in [
 ('2026-06-25','livebench1-v1.csv','livebench1-categories.json'),
 ('2024-06-24','livebench1-20240624.csv','livebench1-20240624-categories.json')]:
 cats=data(catsfile);lb=[];missing=[]
 for r in rows(csvfile):
  n=r['model'];m=candidate([n],before=ASOF)
  if not m:
   b=re.sub(r'-(?:thinking-auto-|thinking-\d+k-)?(?:xhigh|max|high|medium|low|minimal)(?:-effort)?$','',n)
   m=candidate([b],before=ASOF)
  if not m:missing.append(n);continue
  category=[]
  for k,columns in cats.items():
   vals=[num(r.get(c)) for c in columns];vals=[v for v in vals if v is not None]
   if vals:category.append(fmean(vals))
  if not category:continue
  effort='as benchmarked'
  match=re.search(r'-(xhigh|max|high|medium|low|minimal)(?:-effort)?$',n)
  if match:effort=match[1]
  name=m['base']+(f' ({effort})' if effort!='as benchmarked' else '')
  lb.append(point('livebench1-'+n,name,m,fmean(category),effort,'https://livebench.ai/v1/',ASOF))
 print('livebench1',version,'unmatched:',missing)
 new.append(addsource('livebench1','LiveBench 1.0: Overall score',version,'LiveBench','https://livebench.ai/v1/','CC BY 4.0','Frozen v1 question suite; benchmark release date differs from observation date. Equal average of measured category means. Archived; no projection.',ASOF,lb,len(rows(csvfile)),forecast=False,bounded=True))
old=json.loads((ROOT/'data.json').read_text());ids={s['id'] for s in new}
old['sources']=[s for s in old['sources'] if s['id'] not in ids]+new
(ROOT/'data.json').write_text(json.dumps(old,ensure_ascii=False,separators=(',',':'))+'\n')
