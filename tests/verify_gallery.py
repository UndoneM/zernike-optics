"""Exercise desktop release cards and the example gallery with mouse, keyboard and touch in Edge."""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


PAGE = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()


def check_releases(page):
    repo = 'https://github.com/UndoneM/litho-desktop'
    notes = page.locator('#releases226').evaluate('el => JSON.parse(el.textContent)')
    versions = [v for v, _ in notes]
    latest = versions[0]
    assert len(set(versions)) == len(notes) and versions[-3:] == ['1.2', '1.1', '1.0']
    assert page.locator('.ver184').all_text_contents() == [f'桌面版 V{latest}'] * 2
    panels = page.locator('.lithoDesktop .release226')
    assert panels.count() == 2
    for panel in panels.all():
        picker = panel.locator('select')
        assert picker.input_value() == latest
        assert picker.locator('option').all_text_contents() == ['V' + v for v in versions]
        assert panel.locator('.pages226 > div').all_text_contents() == [text for _, text in notes]
        assert panel.evaluate('el => el.scrollWidth <= el.clientWidth + 1')
        panel.locator('[data-turn="-1"]').click()
        assert picker.input_value() == '1.0'
        panel.locator('[data-turn="1"]').click()
        assert picker.input_value() == latest
        panel.press('End')
        assert picker.input_value() == '1.0'
        panel.press('Home')
        assert picker.input_value() == latest
        for i, (version, text) in enumerate(notes):
            picker.select_option(version)
            assert panel.locator('.pages226 > div:visible').all_text_contents() == [text]
            assert panel.locator('.num226').text_content() == f'{i + 1} / {len(notes)}'
            path = f'/releases/tag/v{version}'
            if version in ('1.1', '1.2'):
                path = f'/tree/v{version}'
            elif version == '1.0':
                path = '/blob/v2.26/docs/AUDIT.md#同一张版图的三轮实算'
            assert panel.locator('a').get_attribute('href') == repo + path
        # Reading an early entry must leave the current downloads and manual intact.
        base = f'{repo}/releases/download/v{latest}/LithoDesktop-'
        assert page.locator(f'a[download][href="{base}Setup-x64.exe"]').count() == 3
        assert page.locator(f'a[download][href="{base}Windows-x64.zip"]').count() == 2
        assert page.locator(f'a[href="{repo}/blob/v{latest}/docs/RESEARCH_22.md"]').count() == 2
        panel.press('Home')
    print(f'{len(notes)} releases, both selectors, history links and V{latest} downloads OK')


def check(page, width):
    card = page.locator('#desktop184')
    box = page.locator('#preview184')
    slide = card.locator('.shot184')
    page.set_default_timeout(10000)
    data = page.evaluate('''async () => {
        const rows = JSON.parse(document.getElementById('cases184').textContent)
        const unique = new Set(rows.map(row => row.src))
        const valid = await Promise.all(rows.map(async row => {
            const pic = new Image()
            pic.src = row.src
            await pic.decode()
            return pic.naturalWidth >= 1400 && row.src.startsWith('data:image/webp;base64,') &&
                   !!(row.title && row.note && row.alt && row.example && row.name)
        }))
        return [unique.size, valid.every(Boolean), rows.map(row => row.group)]
    }''')
    count, valid, groups = data
    assert valid and count == len(groups) and groups == sorted(groups)
    assert all(groups.count(i) >= 2 for i in range(3))
    assert slide.is_visible() and not box.is_visible()
    assert page.locator('#block68 .caseLink184').is_visible()
    assert page.locator('a.setup184[download]').count() == 3
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')

    check_releases(page)

    def same(i):
        page.wait_for_function('''i => [...document.querySelectorAll('.cases184 img')].every(img =>
            img.complete && img.naturalWidth > 0 && +img.dataset.slide === i)''', arg=i)
        assert card.locator('[aria-pressed=true]').get_attribute('data-group') == str(groups[i])
        assert card.locator('.caseTitle184').text_content() == box.locator('.caseTitle184').text_content()
        assert box.locator('.caseIndex184').text_content() == f'{i + 1} / {count}'
        assert card.evaluate('el => el.scrollWidth <= el.clientWidth + 1')
        if box.is_visible():
            extra = box.evaluate('el => [el.scrollWidth-el.clientWidth, el.scrollHeight-el.clientHeight]')
            assert max(extra) <= 1, (width, i, extra)

    same(0)
    for index in [1, 2, 0]:
        card.locator(f'[data-group="{index}"]').click()
        same(groups.index(index))
    card.locator('[data-step="-1"]').click()
    same(count - 1)
    card.locator('[data-step="1"]').click()
    same(0)
    slide.click()
    box.wait_for(state='visible')
    same(0)
    for i in range(count):
        box.locator('[data-step="1"]').click()
        same((i + 1) % count)
    box.locator('[data-step="-1"]').click()
    same(count - 1)
    page.keyboard.press('ArrowRight')
    same(0)
    box.locator('[data-zoom]').click()
    same(0)
    assert box.locator('.actual184').count() == 1
    page.keyboard.press('End')
    same(count - 1)
    assert box.locator('.actual184').count() == 0
    page.keyboard.press('Home')
    same(0)
    page.keyboard.press('Escape')
    box.wait_for(state='hidden')
    assert slide.evaluate('el => el === document.activeElement')

    if width < 600:
        session = page.context.new_cdp_session(page)

        def swipe(locator):
            locator.evaluate('el => el.scrollIntoView({block:"center",behavior:"instant"})')
            rect = locator.bounding_box()
            for i in range(7):
                pt = dict(x=rect['x'] + rect['width'] * (.8 - i / 10), y=rect['y'] + rect['height'] / 2)
                session.send('Input.dispatchTouchEvent', {'type': 'touchMove' if i else 'touchStart',
                                                          'touchPoints': [pt]})
                page.wait_for_timeout(32)
            # Stop moving before lifting the finger. Edge may suppress the next tap after a fling.
            page.wait_for_timeout(180)
            session.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
            page.wait_for_timeout(400)

        for panel in page.locator('.lithoDesktop .release226').all():
            swipe(panel.locator('.pages226'))
            assert panel.locator('select').evaluate('el => el.selectedIndex') == 1
            panel.press('Home')

        swipe(slide)
        same(1)
        assert not box.is_visible()
        slide.tap()
        box.wait_for(state='visible')
        swipe(box.locator('.caseStage184'))
        same(2)
        assert box.locator('.actual184').count() == 0
        box.locator('[data-close]').tap()
        box.wait_for(state='hidden')

    link = page.locator('#block68 .caseLink184')
    link.evaluate('el => el.scrollIntoView({block:"center", behavior:"instant"})')
    link.click()
    box.wait_for(state='visible')
    page.keyboard.press('ArrowLeft')
    same(1 if width < 600 else count - 1)
    box.locator('[data-close]').click()
    box.wait_for(state='hidden')
    assert link.evaluate('el => el === document.activeElement')
    print(f'{width}px, {count} images, filters, loop, original size, focus and both entry points OK')


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL', 'msedge'))
        for width, height in [(1440, 900), (390, 844), (320, 700), (844, 390)]:
            touch = width < 900
            page = browser.new_page(viewport={'width': width, 'height': height}, is_mobile=touch, has_touch=touch)
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            page.goto(sys.argv[1] if len(sys.argv) > 1 else PAGE, wait_until='domcontentloaded', timeout=90000)
            check(page, width)
            assert not errors, errors
            page.close()
        browser.close()


if __name__ == '__main__':
    main()
