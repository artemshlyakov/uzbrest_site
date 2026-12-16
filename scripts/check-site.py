#!/usr/bin/env python3
"""Exercise either the staging preview or the published photo menu."""
import json
import sys
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/').rstrip('/') + '/'
widths = [int(w) for w in sys.argv[2:]] or [320, 390, 620, 768, 1024, 1440]


def check_layout(page):
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
    assert page.locator('h1').count() == 1
    assert page.evaluate('''() => {
        const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
        return new Set(ids).size === ids.length;
    }''')
    assert not page.locator('form, input, .catalog-dish, [data-full-mode]').count()
    assert '₽' not in page.locator('body').inner_text()


def viewer(page, count, start=0):
    page.locator('#gallery-dialog').wait_for()
    assert page.locator('.viewport img').count() == count
    for i in range(count):
        index = (start + i) % count
        if count > 1:
            page.wait_for_function("label => document.querySelector('#gallery-count').textContent === label",
                                   arg=f'{index+1} / {count}')
        img = page.locator('.viewport img').nth(index)
        img.evaluate('image => image.decode()')
        assert img.evaluate('''image => {
            const viewport = image.closest('.viewport');
            return Math.abs(image.getBoundingClientRect().left - viewport.getBoundingClientRect().left) < 2;
        }''')
        if i < count - 1:
            page.keyboard.press('ArrowRight')
    page.locator('.viewer-zoom').click()
    assert page.locator('.viewport .zoomed').is_visible()
    page.locator('.zoomed img').evaluate('image => image.decode()')
    page.keyboard.press('Escape')
    page.locator('#gallery-dialog').wait_for(state='hidden')


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width in widths:
        page = browser.new_page(viewport={'width': width, 'height': 844},
                                ignore_https_errors=True, reduced_motion='reduce')
        page.set_default_timeout(9000)
        errors, third_party = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('response', lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)
        page.on('request', lambda r: third_party.append(r.url)
                if urlparse(r.url).netloc not in ('', urlparse(BASE).netloc) else None)
        page.route('https://yandex.ru/map-widget/**', lambda route: route.fulfill(body='map',content_type='text/html'))
        page.goto(BASE)
        check_layout(page)
        assert page.locator('#cookie-notice').is_visible()
        assert not third_party and not page.locator('iframe').count()
        page.locator('#cookie-notice [data-consent=no]').click()
        page.reload()
        assert page.locator('#cookie-notice').is_hidden()
        page.locator('.map-gate button').click()
        assert not third_party, third_party
        page.locator('#privacy [data-consent=yes]').click()
        page.frame_locator('iframe').get_by_text('map').wait_for()
        assert len(third_party) == 1 and third_party[0].startswith('https://yandex.ru/map-widget/')
        page.reload()
        assert page.locator('iframe').count() == 1
        page.locator('footer [data-settings]').click()
        page.locator('#privacy [data-consent=no]').click()
        assert not page.locator('iframe').count()
        photos = json.loads(page.locator('#photos').text_content())
        assert len(photos) == page.locator('.album-cover').count()
        if width <= 620:
            assert page.locator('.album-bar [data-move="1"]').is_hidden()
            page.locator('.album-track').evaluate('el => el.scrollTo(el.clientWidth,0)')
        else:
            page.locator('.album-bar [data-move="1"]').click()
        page.get_by_text(f'2 / {len(photos)}',exact=True).wait_for()
        page.locator('.album-cover').nth(1).click()
        viewer(page, len(photos), 1)
        page.locator('.courtyard-photo').click()
        viewer(page, 1)
        if width <= 620:
            page.locator('.nav-toggle').click()
            page.locator('.mobile-nav.is-open').wait_for()
            page.keyboard.press('Escape')
            page.locator('.mobile-nav').wait_for(state='hidden')
        page.locator('[data-booking]:visible').first.click()
        page.locator('#booking-dialog').wait_for()
        page.keyboard.press('Escape')
        page.locator('.menu-portal').click()
        page.wait_for_url(BASE+'menu/')
        check_layout(page)
        pages = json.loads(page.locator('#menu-pages').text_content())
        if pages:
            assert page.locator('[data-sheet]').count() == len(pages)
            page.locator('[data-sheet]').first.click()
            viewer(page, len(pages))
        else:
            assert page.locator('.special').count() == 4
        page.locator('[data-booking]:visible').first.click()
        link = page.locator('#booking-dialog a[href^="https://yandex.ru/maps/"]')
        assert link.get_attribute('target') == '_blank'
        assert link.get_attribute('href').endswith('/192/vladimir/')
        page.keyboard.press('Escape')
        page.locator('.catalog-bottom a[href="privacy/"]').click()
        page.wait_for_url(BASE+'privacy/')
        check_layout(page)
        assert not errors, errors
        print(width, 'OK: consent, gallery, booking, menu, privacy', flush=True)
        page.close()

    page = browser.new_page(java_script_enabled=False, ignore_https_errors=True)
    for path in ['', 'menu/']:
        page.goto(BASE+path)
        assert page.locator('link[rel=canonical]').get_attribute('href').endswith('/'+path)
        graph = json.loads(page.locator('script[type="application/ld+json"]').text_content())['@graph']
        assert {'Restaurant', 'WebSite', 'WebPage', 'Menu' if path else 'ImageGallery'} <= {n['@type'] for n in graph}
        assert 'price' not in json.dumps(graph)
        assert page.locator('.sheets').is_visible()
        assert not page.locator('iframe').count()
    print('No-JS pages and structured data OK')
    browser.close()
