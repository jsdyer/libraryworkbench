import os
"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or os.getenv("CHROME_BIN"))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.wait_for_function("document.querySelector('#metadata').textContent.includes('retrieved')")
                assert page.locator('#services article').count() == 2
                assert page.locator('.mast img').evaluate('e => e.naturalWidth > 0')
                page.locator('.shelf a[href="#tape-planner"]').focus()
                page.keyboard.press('Enter')
                assert page.url.endswith('#tape-planner')
                page.locator('.shelf a[href="#directory"]').click()
                page.set_viewport_size({"width": 320, "height": 780})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.set_viewport_size({"width": 1280, "height": 1000})
                page.locator('#task').select_option('Camcorder tape')
                page.locator('#city').select_option('Halifax')
                assert 'no verified' in page.locator('#services').inner_text()
                page.locator('#reset-city').click()
                assert page.locator('#task').input_value() == 'Camcorder tape'
                assert page.locator('#matches').inner_text() == 'Camcorder tape · 1 listing'
                assert page.locator('#reset-city').is_hidden()
                assert page.locator('#services a[href="#tape-planner"]').is_visible()
                page.locator('#city').select_option('Vancouver')
                assert 'MiniDV' in page.locator('#services').inner_text()
                price = page.locator('#richmond-price')
                assert '$7.00' in price.inner_text() and '2 hours × $1' in price.inner_text()
                band = page.locator('#richmond-band')
                assert '61 to 120 minutes' in band.inner_text() and 'Cut 30 minutes' in band.inner_text()
                page.set_viewport_size({"width": 320, "height": 780})
                for minutes in ['961', '']:
                    page.locator('#print-minutes').fill(minutes)
                    assert band.is_hidden() and not band.text_content()
                page.locator('#print-minutes').fill('61')
                assert 'Cut 1 minute to save $1' in band.inner_text()
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.locator('#print-minutes').fill('60')
                assert 'minimum time charge' in band.inner_text()
                page.set_viewport_size({"width": 1280, "height": 1000})
                assert '$6.00' in price.inner_text() and '1 hour × $1' in price.inner_text()
                page.locator('#print-minutes').fill('120')
                assert '$7.00' in price.inner_text()
                assert 'Exceeds' in page.locator('#halifax-fit').inner_text()
                assert '$3.00 before HST' in page.locator('#oakville-price').inner_text()
                assert '$4.50' in page.locator('#toronto-price').inner_text()
                assert 'longer-print' in page.locator('#toronto-fit').inner_text()
                page.locator('#print-minutes').fill('181')
                assert 'longer appointment' in page.locator('#oakville-fit').inner_text()
                assert 'verified' in page.locator('#oakville-status').inner_text()
                page.locator('#task').select_option('3D print')
                page.locator('#city').select_option('Toronto')
                assert 'Digital Innovation Hubs' in page.locator('#services').inner_text()
                page.locator('#city').select_option('Oakville')
                assert 'Ultimaker' in page.locator('#services').inner_text()
                page.locator('#task').select_option('Mend or sew')
                page.locator('#city').select_option('Halifax')
                assert 'Lou Duggan' in page.locator('#services').inner_text()
                assert '3 h 15 min' in page.locator('#capture-time').inner_text()
                assert '13 GB' in page.locator('#capture-storage').inner_text()
                page.locator('#video-standard').select_option('PAL')
                assert 'alternative player' in page.locator('#station-name').inner_text()
                page.locator('#tape-format').select_option('Video8 / Hi8 / Digital8')
                assert '8 mm camcorder' in page.locator('#station-name').inner_text()
                page.locator('#durations').fill('1:90')
                assert page.locator('#durations').get_attribute('aria-invalid') == 'true'
                page.locator('#durations').fill('1:30')
                assert '1 h 30 min' in page.locator('#capture-time').inner_text()
                page.locator('#measure').select_option('Minutes per session')
                assert '140.5' in page.locator('#labtable').inner_text()
                page.locator('#measure').select_option('Hours of use')
                assert '229,035' in page.locator('#nstable').inner_text()
                page.locator('#lab').select_option('Bud Osborn')
                assert '633' in page.locator('#labtable').inner_text()
                page.locator('#year').select_option('2023-2024')
                assert '229,035' not in page.locator('#nstable').inner_text()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/provincial-library-statistics/")
                page.wait_for_function("document.getElementById('cmp-b').options.length > 1")
                page.locator("#cmp-region").select_option("Ontario")
                assert "Ontario" in page.locator("#cmp-caption").inner_text()
                assert page.locator("#cmp-rows tr").count() >= 1
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.set_viewport_size({"width":1280,"height":960})
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.locator('.branch-card a').click()
                page.wait_for_selector('#ready',timeout=6000)
                page.select_option('#branch','CL')
                page.select_option('#year','2025')
                assert 'Visits fell while borrowing rose.' in page.locator('#finding').inner_text()
                assert '1,128,794' in page.locator('#stats').inner_text()
                assert '667,667' in page.locator('#stats').inner_text()
                assert '17,888,424' not in page.locator('#stats').inner_text()
                assert '17,888,424' in page.locator('#digital').text_content()
                page.screenshot(path=screenshots/'toronto-desktop.png')
                page.get_by_role('link',name='Plan a Toronto 3D print').click()
                page.wait_for_function("document.querySelector('#city').value==='Toronto'")
                assert page.locator('#task').input_value()=='3D print'
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/toronto-branches/?branch=WY&year=2019")
                page.wait_for_selector('#ready',timeout=6000)
                assert 'Unreported' in page.locator('#stats').inner_text()
                assert '14,190' in page.locator('#stats').inner_text()
                assert 'Closed for renovations' in page.locator('#events').inner_text()
                for width in (810,620,390,320):
                    page.set_viewport_size({'width':width,'height':900})
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),width
                page.screenshot(path=screenshots/'toronto-mobile.png')
                page.locator('button[data-year="2022"]').click()
                assert 'Reopened October 3' in page.locator('#events').inner_text()
                page.reload()
                page.wait_for_selector('#ready')
                assert page.locator('#year').input_value()=='2022'
                page.select_option('#branch','HP')
                page.select_option('#year','2024')
                assert '151483.5271' in page.locator('#events').inner_text()
                with page.expect_download() as saved:
                    page.click('#download')
                assert '151483.5271' in saved.value.path().read_text()
                page.select_option('#branch','JT')
                assert page.locator('#year').input_value()=='2025'
                assert 'No previous year' in page.locator('#finding').inner_text()
                page.locator('#related a[href="?branch=PE"]').click()
                page.wait_for_selector('#ready')
                assert page.locator('#branch').input_value()=='PE'
                assert page.locator('#year').input_value()=='2024'
                assert page.locator('#histories a').count() == 4
                for code, slug in [('CL', 'north-york-central'), ('SC', 'scarborough-civic-centre'),
                                   ('PK', 'parkdale'), ('AB', 'albion')]:
                    page.locator(f'#histories a[href="./{slug}/"]').click()
                    assert page.locator('.tag').inner_text() == code
                    assert page.locator('tbody tr').count() >= 10
                    for width in (1280, 720, 390, 320):
                        page.set_viewport_size({'width': width, 'height': 900})
                        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (code, width)
                        if code == 'CL' and width in (320, 1280):
                            page.screenshot(path=screenshots / f'branch-{width}.png', full_page=True)
                    page.locator('tbody a', has_text='2019').click()
                    page.wait_for_selector('#ready')
                    assert page.locator('#branch').input_value() == code
                    assert page.locator('#year').input_value() == '2019'
                assert not errors, errors
                browser.close()
            print("Browser checks passed: project subpath, filters, records and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
    subprocess.run([sys.executable, "merged/libraryperks/tests/browser_smoke.py"],
                   cwd=ROOT, check=True)
