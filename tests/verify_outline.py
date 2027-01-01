"""Check the outline, existing deep links and return from the video in a real browser."""
import os
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


PAGE = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()


def check_outline(page):
    rows = page.locator('[data-paper]').evaluate_all("""nodes => nodes.map(n => [
        n.querySelector('.secNo').textContent, Number(n.dataset.paper),
        n.dataset.target || n.id || n.closest('[id]')?.id, parseFloat(getComputedStyle(n).fontSize)
    ])""")
    seen, counts, sizes = set(), {}, {}
    for number, depth, target, pixels in rows:
        assert re.fullmatch(r'\d{2}(?:\.[1-9]\d*){0,2}', number), number
        parent, _, part = number.rpartition('.')
        assert number not in seen and (not parent or parent in seen), number
        assert depth == number.count('.') + 1 and target, (number, target)
        assert int(part) == counts.get(parent, 0) + 1, number
        counts[parent] = int(part)
        seen.add(number)
        sizes.setdefault(depth, set()).add(pixels)
    assert counts[''] == 13
    assert min(sizes[1]) > max(sizes[2]) and min(sizes[2]) > max(sizes[3]), sizes
    assert page.locator('#list79 .items79 a[data-level]').count() == len(rows) - counts['']
    assert not page.evaluate("""() => [...document.querySelectorAll('[id]')].some(n =>
        document.getElementById(n.id) !== n) || [...document.querySelectorAll('a[href^="#"]')]
        .some(a => a.hash && !document.getElementById(a.hash.slice(1)))""")
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    print('Viewport', page.viewport_size['width'], 'headings', len(rows), 'sizes', sizes)


def check_link(page, query, expected, target):
    actual = page.evaluate("""async q => {
        if (toc79.hidden) toggle79.click()
        const input = toc79.querySelector('input')
        input.value = q
        input.dispatchEvent(new Event('input'))
        const a = list79.querySelector('.items79 a[data-level]:not([hidden])')
        if (!a) return null
        a.click()
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))
        const node = document.getElementById(a.hash.slice(1))
        const rect = node.getBoundingClientRect()
        return [a.querySelector('.tocNo').textContent, node.id, rect.height > 0 &&
            rect.top >= guide.offsetHeight - 3 && rect.top < innerHeight * 0.7]
    }""", query)
    assert actual == [expected, target, True], (query, actual)


def main():
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL', 'msedge'))
        page = browser.new_page()
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.goto(sys.argv[1] if len(sys.argv) > 1 else PAGE, wait_until='domcontentloaded', timeout=90000)
        page.wait_for_selector('#list79 a[data-level]', state='attached')
        for width in (1440, 390):
            page.set_viewport_size({'width': width, 'height': 900})
            page.wait_for_timeout(150)
            check_outline(page)
            for query, number, target in [
                ('01.2', '01.2', 'pupil'), ('01.3', '01.3', 'tele'),
                ('05B', '05.2', 'scan16'), ('12.2B', '12.2.3', 'orders190'),
                ('13 C', '13.3', 'scan90'), ('13.1.3', '13.1.3', 'orderBox69'),
                ('13.1.5', '13.1.5', 'part79-12-32'), ('13.6', '13.6', 'refs76'),
            ]:
                check_link(page, query, number, target)
            page.evaluate("() => {match34.href = '#out68'; match34.click()}")
            page.wait_for_function("""() => {
                const y = document.querySelector('.results80>[data-paper]').getBoundingClientRect().top
                return y >= guide.offsetHeight - 3 && y < innerHeight / 2
            }""", timeout=5000)
        browser.close()
    assert not errors, errors
    print('Outline and navigation OK')


if __name__ == '__main__':
    main()
