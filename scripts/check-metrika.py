"""Simulate production with local files. Never send test visits to Yandex."""
from pathlib import Path
import sys
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
origin = 'https://bazilik33.ru/'
tag = 'https://mc.yandex.ru/metrika/tag.js?id=115239542'
requests, errors = [], []

def serve(route):
    url = route.request.url
    if url.startswith(origin):
        path = urlparse(url).path.lstrip('/')
        if not path or path.endswith('/'):
            path += 'index.html'
        route.fulfill(path=root / path)
    else:
        requests.append(url)
        route.fulfill(body='', content_type='application/javascript')

def commands(page):
    return page.evaluate('() => (window.ym?.a || []).map(args => Array.from(args))')

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(reduced_motion='reduce', viewport={'width': 390, 'height': 850})
    page.set_default_timeout(12000)
    page.route('**/*', serve)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(origin)
    page.evaluate("""localStorage.setItem('basilik-map-v1', JSON.stringify({value:'yes',until:Date.now()+86400000}))""")
    page.reload()
    page.click('#cookie-notice [data-consent=no]')
    page.reload()
    assert not requests and not commands(page)
    page.click('footer [data-settings]')
    page.check('#allow-metrics')
    page.click('#privacy [data-consent=save]')
    page.click('[aria-controls=live-map]')
    assert not page.locator('iframe').count()
    assert requests == [tag], requests
    assert commands(page)[0][0:2] == [115239542, 'init']
    page.evaluate("""document.addEventListener('click', e => {
        if(e.target.closest('a[href^="tel:"], a[target="_blank"]')) e.preventDefault();
    })""")
    page.locator('[data-booking]:visible').first.click()
    page.click('#booking-dialog a[href^="tel:"]')
    page.click('.visit-address')
    page.keyboard.press('Escape')
    page.click('.map-route')
    page.click('.album-cover')
    page.keyboard.press('Escape')
    page.click('.menu-portal')
    page.keyboard.press('Escape')
    page.locator('.visit-address').scroll_into_view_if_needed()
    page.wait_for_function("() => ym.a.some(cmd => cmd[2] === 'view_contacts')")
    page.evaluate("document.querySelector('#film video').dispatchEvent(new Event('playing'))")
    goals = [cmd[2] for cmd in commands(page) if cmd[1]=='reachGoal']
    assert sorted(goals) == sorted(['open_booking','click_phone','open_yandex_maps','build_route',
                                   'open_gallery','open_menu_book','view_contacts','play_video']), goals
    page.goto(origin+'menu/')
    assert commands(page)[1] == [115239542, 'reachGoal', 'open_menu_list']
    page.click('.catalog-bottom [data-settings]')
    page.click('#privacy [data-consent=no]')
    page.locator('[data-booking]:visible').first.click()
    assert commands(page)[-1] == [115239542, 'destruct']
    page.reload()
    assert not commands(page)
    assert requests == [tag, tag] and not errors, (requests, errors)
    browser.close()
    print('OK: consent, 9 goals, opt-out, no external traffic')
