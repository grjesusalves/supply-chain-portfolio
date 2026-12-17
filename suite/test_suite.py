"""Optional browser regression tests. Requires Playwright and Chromium."""
import os
import re
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / 'docs'
PAGES = [DOCS / 'index.html', *sorted(DOCS.glob('0*/index.html'))]
assert len(PAGES) == 6
expected = ['', '64.9%', '3.0%', '57.3%', '$7.26', '93.2%']


def test_suite():
    errors = []
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = p.chromium.launch(executable_path=os.getenv('CHROME'), args=['--disable-gpu'])
        page = b.new_page()
        page.set_default_timeout(5000)
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
        q = page.locator
        click = page.click
        content = page.inner_text

        def check():
            assert not errors, errors
            assert not re.search(r'NaN|undefined|Infinity', content('body'))
            assert page.evaluate('document.body.scrollWidth <= innerWidth'), page.url

        for i, path in enumerate(PAGES):
            page.goto(path.as_uri())
            for w in [375, 390, 768, 900, 1280, 1440]:
                page.set_viewport_size({'width': w, 'height': 900})
                check()
            assert q('nav a').count() == 6
            for href in q('a').evaluate_all('els => els.map(a=>a.getAttribute("href"))'):
                if href.startswith('#'):
                    assert q(href).count() == 1
                elif not href.startswith('https:'):
                    assert (path.parent / href).resolve().is_file()
            if not i:
                assert q('.entry').count() == 5
                continue
            assert expected[i] in content('#kpis')
            for metric in q('.metric').all():
                metric.click()
                assert q('#'+metric.get_attribute('data-to')).count() == 1
            for panel in q('.data-panel').all():
                panel.locator('th button').first.click()
                search = panel.locator('input')
                search.fill('zzz-no-match')
                assert panel.locator('.csv').is_disabled()
                search.fill('')
                if panel.locator('.next').is_enabled():
                    panel.locator('.next').click()
                    panel.locator('.prev').click()
                with page.expect_download() as ev:
                    panel.locator('.csv').click()
                assert ev.value.path().stat().st_size > 30
            for segment in q('.segment').all():
                for button in segment.locator('button').all():
                    button.click()
                    check()
            for bars in q('.bar').all():
                if bars.is_visible():
                    bars.click()
                    check()
            click('#reset')
            page.wait_for_selector('.metric')
            if i == 1:
                click('#days button:last-child')
                assert '10 days' in content('#kpis')
                click('#view button:last-child')
                click('.legend button:first-child')
                q('.lineplot svg').press('ArrowLeft')
                page.select_option('#dates select:first-child','27')
                assert 'May 22' in content('#day')
            if i == 2:
                page.fill('#sku','FOODS_3_090')
                assert '713' in content('#profile') and '4.98%' in content('#profile')
                page.select_option('#buffer','1')
                assert 'No matching' in content('#profile')
                page.fill('#sku','')
                assert '193 of' in content('#matches')
                click('#policy tbody tr:first-child button')
                assert '1 of' in content('#matches')
            if i == 3:
                click('#markets button:nth-child(2)')
                assert '7,562' in content('#kpis')
                click('#lens button:last-child')
                assert '11,304' in content('#detail')
            if i == 4:
                assert '$6.45M' in content('#gap')
                q('#share').press('End')
                assert '$25.80M' in content('#gap')
                click('#weights button:nth-child(2)')
                assert '$15.12' in content('#bench') and '$7.09' in content('#kpis')
                click('#bars button:first-child')
                assert '1,971' in content('#dist')
            if i == 5:
                assert q('#brazil path').count() == 27
                for code in q('#state option').evaluate_all('els=>els.map(x=>x.value)'):
                    page.select_option('#state',code)
                    assert q('#brazil #'+code.lower()).get_attribute('aria-pressed') == 'true'
                q('#brazil #al').press('Enter')
                assert 'No sellers' in content('#stateDetail')
                click('#preset button:last-child')
                assert '2018-01-01' in content('#rangeSummary')
                page.select_option('#dates select:first-child','111')
                assert 'No delivered orders' in content('#rangeSummary')
            check()
            click('#reset')
            page.wait_for_selector('.metric')
            assert expected[i] in content('#kpis')
            page.pdf(path=str(Path(tmp)/f'{i}.pdf'),prefer_css_page_size=True,print_background=True)
            check()
            print('PASS', path.parent.name)
        b.close()


if __name__ == '__main__':
    test_suite()
