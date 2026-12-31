#!/usr/bin/env python3
"""Refresh the CC BY 4.0 Epoch AI ECI snapshot from the official CSV."""
import csv,datetime,io,json,pathlib,urllib.request,math,re,sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
file=ROOT/'data.json'; old=json.loads(file.read_text());now=datetime.datetime.now(datetime.timezone.utc).date().isoformat();url='https://epoch.ai/data/benchmarked_models.csv'
if len(sys.argv)>1:raw=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8-sig')
else:
 with urllib.request.urlopen(url,timeout=60) as res:raw=res.read().decode('utf-8-sig')
rows=list(csv.DictReader(io.StringIO(raw)));points={}
for m in rows:
 try: score=float(m['eci']);date=datetime.date.fromisoformat(m['Version release date']).isoformat();name=m['Display name'];group='open' if m['Model accessibility'].startswith('Open weights') else 'closed' if m['Model accessibility'] in ('API access','Hosted access (no API)') else None
 except (ValueError,KeyError):continue
 if not name or not group or not math.isfinite(score):continue
 def n(x):
  try:
   v=float(x);return v if math.isfinite(v) else None
  except (ValueError,TypeError):return None
 params=n(m['Parameters']);p={'id':m['id_model_version'],'model':name,'base':m['Model'],'org':m['Organization'],'date':date,'score':score,'access':group,'params':round(params/1e9,4) if params and params>0 else None,'effort':re.search(r'\(([^)]+)\)$',name)[1] if re.search(r'\(([^)]+)\)$',name) else 'unspecified','source':'https://epoch.ai/eci','lo':n(m['eci_ci_low']),'hi':n(m['eci_ci_high']),'observed':now,'meta':m['Link'].split()[0] if m['Link'] else ''}
 if p['id'] not in points or p['score']>points[p['id']]['score']:points[p['id']]=p
s=next(x for x in old['sources'] if x['id']=='eci');new=sorted(points.values(),key=lambda p:(p['date'],p['model']))
if len(new)<max(10,len(s['points'])*0.85):raise SystemExit('Unexpectedly incomplete ECI response; retain previous snapshot')
strip=lambda arr:[{k:v for k,v in p.items() if k!='observed'} for p in arr]
if strip(new)==strip(s['points']):print('No ECI data changes');exit(0)
s['points']=new;s['asof']=now;s['version']=now+' snapshot';old['generated']=now;file.write_text(json.dumps(old,ensure_ascii=False,separators=(',',':'))+'\n');print('Updated ECI',len(new),'points')
