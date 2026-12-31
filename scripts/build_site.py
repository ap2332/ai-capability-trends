#!/usr/bin/env python3
"""Create immutable, content-addressed assets and a build-specific direct entry."""
import hashlib,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '_site')
out.mkdir(parents=True,exist_ok=True)
assets=['index.html','style.css','app.mjs','stats.mjs','i18n.mjs','data.json','icon.svg','GoogleSans.woff2','OFL-GoogleSans.txt','FONT-TRADEMARKS.md']
raw={n:(ROOT/n).read_bytes() for n in assets}
h=hashlib.sha256()
for name in assets:
 h.update(name.encode());h.update(b'\0');h.update(raw[name])
# Include this builder so a changed build transform also changes asset names.
h.update(pathlib.Path(__file__).read_bytes())
version=h.hexdigest()[:16]
versioned={name:f'{pathlib.Path(name).stem}.{version}{pathlib.Path(name).suffix}' for name in ('style.css','app.mjs','stats.mjs','i18n.mjs','data.json','icon.svg','GoogleSans.woff2')}
def transform(name):
 content=raw[name]
 if name=='index.html':
  text=content.decode().replace('Build local','Build '+version)
  for n in ('style.css','app.mjs','icon.svg'):text=text.replace('"'+n+'"','"'+versioned[n]+'"')
  return text.encode()
 if name=='app.mjs':
  text=content.decode()
  for n in ('stats.mjs','i18n.mjs','data.json'):text=text.replace('./'+n,'./'+versioned[n])
  return text.encode()
 if name=='style.css':return content.replace(b'./GoogleSans.woff2',('./'+versioned['GoogleSans.woff2']).encode())
 return content
for name in assets:
 content=transform(name)
 # Unversioned aliases allow users with an old HTML document to reload gracefully.
 (out/name).write_bytes(content)
 if name in versioned:(out/versioned[name]).write_bytes(content)
(out/f'view-{version}.html').write_bytes(transform('index.html'))
# Retain the prior user-facing entry URL as an alias to the current chart.
(out/'view-7e5764186d7a6ca6.html').write_bytes(transform('index.html'))
print(version)
