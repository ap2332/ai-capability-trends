import os, pathlib, json
from playwright.sync_api import sync_playwright
url=os.environ.get('SITE_URL','http://127.0.0.1:8765'); binary=os.environ.get('CHROMIUM_PATH')
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path=binary,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);ctx=b.new_context(viewport={'width':1440,'height':1050},locale='zh-TW',accept_downloads=True);page=ctx.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.goto(url);page.wait_for_selector('#chart g[role=button]',timeout=20000);assert 'Intelligence Index' in page.locator('#metric').inner_text();assert page.locator('#forecast').is_checked();print('Default',page.locator('#coverage').inner_text());page.screenshot(path='/tmp/ai-capability-desktop.png',full_page=True)
 for option in ['aa-progress','eci','arena','livebench','aa-intelligence']:
  page.select_option('#source',option);assert page.locator('#chart g[role=button]').count()>0;print(option,page.locator('#coverage').inner_text())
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
