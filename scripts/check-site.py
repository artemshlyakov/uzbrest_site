#!/usr/bin/env python3
"""Browser regression checks. Usage: python3 scripts/check-site.py [site-root-URL]"""
import json,sys
from urllib.request import urlopen
from playwright.sync_api import sync_playwright
BASE=(sys.argv[1] if len(sys.argv)>1 else 'http://localhost:4190/uzbrest_site/').rstrip('/')+'/'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w in [320,390,768,1440]:
  c=b.new_context(viewport={'width':w,'height':844},ignore_https_errors=True,reduced_motion='reduce')
  c.add_init_script("localStorage.setItem('basilik-cookie-notice','accepted')")
  page=c.new_page();errors=[];failed=[]
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.on('response',lambda r:failed.append((r.status,r.url)) if r.status>=400 else None)
  page.goto(BASE,wait_until='networkidle');page.evaluate('document.fonts.ready')
  assert page.locator('meta[name=robots]').get_attribute('content').startswith('index,follow')
  assert page.locator('.brand-round,.footer-round').count()==0
  page.locator('[data-open-menu]').first.click();page.wait_for_load_state('networkidle')
  assert page.url.rstrip('/').endswith('/menu')
  assert page.locator('.catalog-dish').count()==63
  assert page.locator('.catalog-dish-photo svg image').count()==0
  assert page.locator('.catalog-dish img[loading=lazy]').count()==63
  page.locator('#menu-search').fill('шаурма');page.wait_for_timeout(200)
  assert page.locator('.catalog-dish').count()>0
  page.locator('#menu-search').fill('неттакогоблюда');page.wait_for_timeout(200);assert page.locator('#catalog-empty').is_visible()
  page.locator('#reset-menu-search').click();assert page.locator('.catalog-dish').count()==63
  page.locator('.catalog-dish-photo').first.click();assert page.locator('#dish-dialog').is_visible();page.keyboard.press('Escape')
  page.locator('[data-menu-kind=bar]').click();assert page.locator('.bar-menu-row').count()==11
  page.locator('[data-full-mode=drawings]').click();assert page.locator('#catalog-art-view .atlas-page').count()==16
  page.locator('#catalog-art-view .atlas-page').first.click();assert page.locator('#gallery-dialog').is_visible();page.keyboard.press('Escape')
  page.locator('.catalog-bottom [data-booking]').click();assert page.locator('#booking-dialog').is_visible();page.keyboard.press('Escape')
  page.locator('[data-menu-back]:visible').first.click();assert page.locator('#landing-site').is_visible()
  assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
  if w<=620:
   page.locator('.nav-toggle').click();page.wait_for_timeout(350);assert page.locator('#mobile-nav').is_visible()
   page.keyboard.press('Escape');page.wait_for_timeout(350);assert page.locator('#mobile-nav').is_hidden()
  # Reload the real menu URL: server-rendered route and relative assets must work.
  page.goto(BASE+'menu/',wait_until='networkidle');assert page.locator('.catalog-dish').count()==63
  assert page.locator('#full-menu-page').is_visible();assert page.locator('#landing-site').is_hidden()
  page.reload(wait_until='networkidle');assert page.locator('.catalog-dish').count()==63
  assert not errors,errors
  assert not failed,failed
  print(w,'OK: routes, search, dishes, drinks, 16 drawings, dialogs, mobile navigation, resources',flush=True)
  c.close()
 # Search engines and visitors without JS receive readable dishes and prices.
 c=b.new_context(java_script_enabled=False,ignore_https_errors=True)
 page=c.new_page();page.goto(BASE+'menu/')
 assert page.locator('.catalog-dish').count()==63
 assert page.locator('#catalog-results').is_visible()
 assert page.locator('noscript .bar-menu-row').count()==11
 assert page.locator('link[rel=canonical]').get_attribute('href').endswith('/menu/')
 schema=json.loads(page.locator('script[type="application/ld+json"]').text_content())
 assert any(n['@type']=='Menu' for n in schema['@graph'])
 assert all(i['name'] for n in schema['@graph'] if n['@type']=='Menu' for s in n['hasMenuSection'] for i in s['hasMenuItem'])
 print('No-JS menu, canonical and Restaurant/Menu JSON-LD OK',flush=True)
 b.close()
