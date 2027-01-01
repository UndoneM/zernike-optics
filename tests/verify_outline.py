"""Check the three-level outline and navigation in Edge, locally or at a supplied URL."""
import os
import re
import sys
from pathlib import Path
from urllib.parse import urldefrag

from playwright.sync_api import sync_playwright


PAGE = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()


def check_outline(page):
    # Some chapter links point to a containing block such as #fly188.
    rows = page.locator('[data-paper]').evaluate_all("""nodes => {
        const guide = document.querySelectorAll('#guide a')
        return nodes.map(n => {
            const number = n.querySelector('.secNo').textContent.trim(), depth = +n.dataset.paper
            let target = n.dataset.target || n.id
            if (depth === 1) {
                const id = guide[+number - 1]?.hash.slice(1)
                target = document.getElementById(id)?.contains(n) && id
            }
            return [number, depth, target, parseFloat(getComputedStyle(n).fontSize)]
        })
    }""")
    numbers, counts, sizes = [], {}, {}
    previous = ''
    for number, depth, target, pixels in rows:
        assert re.fullmatch(r'\d{2}(?:\.[1-9]\d*){0,2}', number), number
        parent, _, part = number.rpartition('.')
        assert not parent or previous == parent or previous.startswith(parent + '.'), number
        previous = number
        assert depth == number.count('.') + 1 and target, (number, target)
        assert int(part) == counts.get(parent, 0) + 1, number
        counts[parent] = int(part)
        numbers.append(number)
        sizes.setdefault(depth, set()).add(pixels)
    assert counts[''] == page.locator('#guide a').count() == 13
    assert min(sizes[1]) > max(sizes[2]) and min(sizes[2]) > max(sizes[3]), sizes
    broken = page.evaluate("""() => [
        ...[...document.querySelectorAll('[id]')].filter(n => document.getElementById(n.id) !== n).map(n => n.id),
        ...[...document.querySelectorAll('a[href^="#"]')].map(a => a.hash)
            .filter(hash => hash && !document.getElementById(hash.slice(1)))
    ]""")
    assert not broken, ('duplicate IDs or broken fragments', broken)

    # Compare in document order, including links inside both levels of collapsed groups.
    links = page.locator('#list79 .chapter79 a, #list79 a[data-level]').evaluate_all(r"""links => links.map(a => {
        const chapter = a.closest('.chapter79')
        const code = chapter ? a.textContent.trim().split(/\s+/)[0] : a.querySelector('.tocNo')?.textContent.trim()
        const parent = a.closest('.items79, .subitems79')
        const row = a.dataset.level === '2' ? a.closest('.section79') : chapter
        const button = row?.querySelector('button[aria-controls]')
        const box = button && document.getElementById(button.getAttribute('aria-controls'))
        const valid = box?.matches(chapter ? '#list79 .items79' : '#list79 .subitems79')
        return [code, chapter ? 1 : +a.dataset.level, a.getAttribute('href'), parent?.id || '',
                button ? (valid ? box.id : null) : '']
    })""")
    assert page.locator('#list79 .chapter79').count() == counts['']
    assert len(links) == len(rows), (len(links), len(rows))
    groups = {}
    for (number, depth, target, _), link in zip(rows, links):
        parent = number.rpartition('.')[0]
        assert link[:4] == [number, depth, '#' + target, groups[parent] if parent else ''], (number, link)
        group = link[4]
        if number in counts:
            assert group and group not in groups.values(), ('invalid aria-controls', number, group)
            groups[number] = group
        else:
            assert group == '', ('unexpected disclosure', number)
    assert page.locator('#list79 .items79, #list79 .subitems79').count() == len(groups)
    assert page.locator('#list79 button').count() == len(groups)
    print('Viewport', page.viewport_size['width'], 'headings', len(rows), 'groups', len(groups), 'sizes', sizes)
    return numbers, groups


def visible_numbers(page):
    # A search can hide an ancestor while leaving the link's own hidden flag unset.
    return page.locator('#list79 .chapter79 a:visible, #list79 a[data-level]:visible .tocNo:visible').evaluate_all(
        r"""nodes => nodes.map(n => n.textContent.trim().split(/\s+/)[0])""")


def check_tree(page, numbers, groups):
    def check_open(*opened):
        # Also check the nested controls while their chapter is collapsed.
        states = page.locator('#list79 button').evaluate_all("""buttons => Object.fromEntries(buttons.map(b => {
            const id = b.getAttribute('aria-controls')
            return [id, [b.getAttribute('aria-expanded'), document.getElementById(id).hidden]]
        }))""")
        for number, group in groups.items():
            expected = ['true', False] if number in opened else ['false', True]
            assert states[group] == expected, (number, states[group], expected)
        expected = [n for n in numbers if '.' not in n or n.rpartition('.')[0] in opened]
        actual = visible_numbers(page)
        assert actual == expected, (opened, actual, expected)

    def disclosure(number):
        return page.locator(f'#list79 button[aria-controls="{groups[number]}"]')

    check_open()
    chapter, section = disclosure('13'), disclosure('13.1')
    for _ in range(2):
        chapter.click()
        check_open('13')
        section.click()
        check_open('13', '13.1')
        section.click()
        check_open('13')
        chapter.click()
        check_open()

    # Restore a partially open tree and its scroll position after changing the query.
    chapter.click()
    section.click()
    listing = page.locator('#list79')
    scroll = listing.evaluate('el => { el.scrollTop = el.scrollHeight; return el.scrollTop }')
    search = page.locator('#toc79 input')
    for query, path in [('13.5.1', ['13', '13.5', '13.5.1']), ('零级带', ['12', '12.2', '12.2.3'])]:
        search.fill(query)
        actual = visible_numbers(page)
        assert actual == path, (query, actual)
    search.fill('')
    check_open('13', '13.1')
    assert abs(listing.evaluate('el => el.scrollTop') - scroll) <= 1, scroll

    toc = page.locator('#toc79')
    toc.get_by_role('button', name='全部展开', exact=True).click()
    check_open(*groups)
    assert listing.evaluate('el => el.scrollWidth <= el.clientWidth')
    toc.get_by_role('button', name='全收起', exact=True).click()
    check_open()
    chapter.click()
    check_open('13')
    assert not page.evaluate('location.hash'), 'Disclosure buttons must not navigate'


def check_layout(page, opened, mobile):
    assert page.locator('#toc79').is_visible() == opened
    assert page.locator('#toggle79').get_attribute('aria-expanded') == str(opened).lower()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    edges = page.evaluate("""() => Object.fromEntries(
        ['guide', 'hero13', 'intro110', 'field', 'old', 'fly188', 'block68', 'guide69', 'toc79'].map(id => {
            const {left, right} = document.getElementById(id).getBoundingClientRect()
            return [id, [left, right]]
        }))""")
    sidebar = edges.pop('toc79')
    left, right = edges['guide']
    assert 0 <= left < right <= page.viewport_size['width'], edges
    if opened:
        assert 0 <= sidebar[0] < sidebar[1] <= (right if mobile else left), (sidebar, edges)
    for name, (x, y) in edges.items():
        assert abs(x - left) <= 1 and abs(y - right) <= 1, (opened, name, [x, y], edges['guide'])
    print('Sidebar', 'open' if opened else 'closed', 'guide and content edges', edges['guide'])


def check_landing(page, fragment, selector, mobile):
    # The page repositions the target after details and the mobile menu change height.
    page.evaluate('() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))')
    page.wait_for_function("""([hash, selector]) => {
        const node = document.querySelector(selector)
        const rect = node.getBoundingClientRect()
        return location.hash === hash && !node.closest('details:not([open])') && rect.height > 0 &&
            rect.top >= document.querySelector('#guide').offsetHeight - 3 &&
            rect.top < innerHeight * (hash === '#out68' ? .5 : .7)
    }""", arg=['#' + fragment, selector], timeout=5000)
    if mobile:
        assert page.locator('#toc79').is_hidden(), fragment
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), fragment


def check_navigation(page, numbers, mobile):
    for query, number, target in [
        ('01.2', '01.2', 'pupil'), ('01.3', '01.3', 'tele'), ('02A', '02.2', 'normal28'),
        ('02.1.2', '02.1.2', 'part79-2-3'), ('05B', '05.2', 'scan16'), ('12.2B', '12.2.3', 'orders190'),
        ('13 C', '13.3', 'scan90'), ('13.1.3', '13.1.3', 'orderBox69'),
        ('13.1.5', '13.1.5', 'part79-12-32'), ('13.6', '13.6', 'refs76'),
    ]:
        if page.locator('#toc79').is_hidden():
            page.locator('#toggle79').click()
        page.locator('#toc79 input').fill(query)
        expected = [n for n in numbers if n == number or number.startswith(n + '.') or n.startswith(number + '.')]
        actual = visible_numbers(page)
        assert actual == expected, (query, actual, expected)
        link = page.locator(f'#list79 a[data-level]:visible:has(.tocNo:text-is("{number}"))')
        assert link.get_attribute('href') == '#' + target, (query, number, target)
        link.click()
        check_landing(page, target, '#' + target, mobile)

    page.locator('#match34').evaluate("a => { a.href = '#out68'; a.click() }")
    check_landing(page, 'out68', '#out68 .results80 > [data-paper]', mobile)

    # Follow a historical bookmark without using a menu link, including a closed details panel.
    page.goto(urldefrag(page.url).url + '#part79-1-2', wait_until='domcontentloaded')
    check_landing(page, 'part79-1-2', '#part79-1-2', mobile)


def main():
    url = urldefrag(sys.argv[1] if len(sys.argv) > 1 else PAGE).url
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL', 'msedge'))
        for width, height in [(1920, 1080), (1440, 900), (390, 900)]:
            mobile = width == 390
            page = browser.new_page(viewport={'width': width, 'height': height}, is_mobile=mobile, has_touch=mobile)
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            response = page.goto(url, wait_until='domcontentloaded', timeout=90000)
            assert response is None or response.ok, (url, response.status)
            page.wait_for_selector('#list79 a[data-level]', state='attached')
            numbers, groups = check_outline(page)
            check_layout(page, not mobile, mobile)
            if mobile:
                page.locator('#toggle79').tap()
                check_layout(page, True, mobile)
            check_tree(page, numbers, groups)
            if not mobile:
                for opened in (False, True):
                    page.locator('#toggle79').click()
                    check_layout(page, opened, mobile)
            check_navigation(page, numbers, mobile)
            page.close()
            assert not errors, (width, errors)
        browser.close()
    print('Outline and navigation OK')


if __name__ == '__main__':
    main()
