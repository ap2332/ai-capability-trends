import json, pathlib, datetime, math
p=pathlib.Path(__file__).resolve().parent.parent/'data.json';s=json.loads(p.read_text());assert len(s['sources'])>=5
names=set();counts={}
for d in s['sources']:
 assert d['points'];assert (d['id'],d['version']) not in names;names.add((d['id'],d['version']));ids=set()
 for x in d['points']:
  assert x['id'] not in ids;ids.add(x['id']);assert math.isfinite(x['score']);assert x['access'] in ('open','closed');assert x['params'] is None or (math.isfinite(x['params']) and x['params']>0);datetime.date.fromisoformat(x['date']);datetime.date.fromisoformat(x['observed']);assert x['source'].startswith('https://');assert d['license']
  if d['id'] in ('aa-intelligence','livebench','livebench1','helm','helm-lite'):assert 0<=x['score']<=100
 if 'source_count' in d:
  assert len(d['points'])<=d['source_count'];assert all(x['date']<=x['observed'] and x['metadata_origin'] for x in d['points'])
 counts[d['id']+' '+d['version']]=len(d['points'])
print('Validated',counts)
