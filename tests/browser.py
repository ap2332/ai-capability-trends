import os, pathlib, json, re
from playwright.sync_api import sync_playwright
url=os.environ.get('SITE_URL','http://127.0.0.1:8765'); binary=os.environ.get('CHROMIUM_PATH')
def verify_join(page,linear):
 lines=page.locator('#chart polyline[stroke-dasharray="7 5"]').evaluate_all('(els)=>els.map(e=>({stroke:e.getAttribute("stroke"),points:e.getAttribute("points")}))')
 assert len(lines)>0
 for pred in lines:
  solid=page.locator(f'#chart [data-frontier="linear"][stroke="{pred["stroke"]}"]' if linear else f'#chart polyline[stroke-dasharray=""][stroke="{pred["stroke"]}"]')
  assert solid.count()==1
  if linear:
   vals=re.findall(r'-?\d+(?:\.\d+)?(?:e[+-]?\d+)?',solid.get_attribute('d'),re.I);last=tuple(map(float,vals[-2:]))
  else:
   last=tuple(map(float,solid.get_attribute('points').split()[-1].split(',')))
  first=tuple(map(float,pred['points'].split()[0].split(',')))
  assert all(abs(x-y)<1e-7 for x,y in zip(first,last)),(first,last)
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path=binary,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);ctx=b.new_context(viewport={'width':1440,'height':1050},locale='zh-TW',accept_downloads=True);page=ctx.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.goto(url);page.wait_for_selector('#chart g[role=button]',timeout=20000);assert 'Progress Index' in page.locator('#metric').inner_text();assert page.locator('#forecast').is_checked();assert not page.locator('#scatter').is_checked();assert page.locator('main > figure').first.bounding_box()['y']<page.locator('#summary').bounding_box()['y'];assert page.locator('#chart g[data-record="false"]').count()==0;assert page.locator('[data-point-mark][opacity="0"]').count()>0;print('Default',page.locator('#coverage').inner_text());verify_join(page,False);page.check('#linear');verify_join(page,True);page.uncheck('#linear');page.screenshot(path='/tmp/ai-capability-desktop.png',full_page=True)
 for option in ['aa-progress','eci','arena','llmrun','helm','helm-lite','livebench1','livebench','aa-intelligence']:
  page.select_option('#source',option);assert page.locator('#chart g[role=button]').count()>0;print(option,page.locator('#coverage').inner_text());assert page.locator('#forecast').is_disabled()==(option in ['livebench','aa-intelligence','helm','helm-lite','livebench1']);assert page.locator('#forecast').is_checked()==(option not in ['livebench','aa-intelligence','helm','helm-lite','livebench1']);assert option not in ['livebench','aa-intelligence','helm','helm-lite','livebench1'] or page.locator('#chart polyline[stroke-dasharray="7 5"]').count()==0
 page.select_option('#source','llmrun');assert 'llmrun' in page.locator('#credit').inner_text();assert page.locator('#source-note').is_visible();assert '223/243' in page.locator('#coverage').inner_text();page.select_option('#source','livebench1');page.select_option('#version','2024-06-24');assert page.locator('#chart g[role=button]').count()>0;page.select_option('#source','aa-progress');assert page.locator('#forecast').is_checked();page.uncheck('#forecast');page.check('#linear');assert page.locator('[data-frontier="linear"]').count()>0;page.uncheck('#linear');assert page.locator('[data-frontier="linear"]').count()==0
 point=page.locator('#chart g[role=button] circle[fill="transparent"]').first;point.scroll_into_view_if_needed();box=point.bounding_box();page.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);page.wait_for_timeout(150);assert page.locator('[data-point-mark][opacity="1"]').count()>0;assert page.locator('#tooltip').is_visible();page.mouse.move(1,1);assert not page.locator('#tooltip').is_visible();page.check('#scatter');assert page.locator('[data-point-mark][opacity=".75"]').count()>0;assert page.locator('#chart g[data-record="false"]').count()>0;page.uncheck('#scatter');assert page.locator('#chart g[data-record="false"]').count()==0;page.check('#forecast');page.select_option('#source','aa-intelligence')
 page.select_option('#version','5.1');assert '5.1' in page.locator('#coverage').inner_text();page.select_option('#version','5.1.1');
 page.locator('#chart g[role=button]').first.focus();page.keyboard.press('Enter');assert 'Source' in page.locator('#detail').inner_text() or '來源' in page.locator('#detail').inner_text()
 page.select_option('#language','en');page.fill('#search','Glimmer');assert page.locator('#rows tr').count()==1;page.fill('#search','does-not-exist');assert 'Insufficient data' in page.locator('#rows').inner_text();page.fill('#search','');page.locator('#series button').first.click();assert page.locator('#series button').first.get_attribute('aria-pressed')=='false';page.locator('#series button').first.click();
 page.locator('#theme').click();assert page.locator('html').get_attribute('data-theme')=='dark';page.locator('#theme').click();
 with page.expect_download() as d:page.click('#export')
 file=d.value.path();assert pathlib.Path(file).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n';print('PNG verified')
 langs=page.locator('#language option').evaluate_all('(els)=>els.map(e=>e.value)');page.set_viewport_size({'width':390,'height':844});
 for lang in langs:
  page.select_option('#language',lang);page.wait_for_timeout(130);assert page.locator('html').get_attribute('lang')==lang,lang;assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),f'overflow: {lang}';assert page.locator('#metric').inner_text();assert page.locator('#chart-title').text_content();
 page.select_option('#language','zh-TW');page.screenshot(path='/tmp/ai-capability-mobile.png',full_page=True);print('Mobile tested',len(langs),'languages, errors',errors);assert not errors;b.close()
