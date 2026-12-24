"""Run local Chromium checks on the feature under its published slug."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check():
    slug = 'libraryworkbench'
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        (Path(tmp)/slug).symlink_to(ROOT/'dist', target_is_directory=True)
        browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
        with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=tmp)) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            for width in (320, 800, 1360):
                p = browser.new_page(viewport={'width': width, 'height': 900})
                p.set_default_timeout(6000)
                p.route('**/assets/tool-metrics.js', lambda r: r.fulfill(body='', content_type='text/javascript'))
                errors = []
                p.on('pageerror', lambda exc: errors.append(str(exc)))
                p.goto(f'http://127.0.0.1:{server.server_port}/{slug}/')
                p.locator('a[href="./edmonton-holds/"]').first.click()
                exercise(p)
                assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert not errors, errors
                if os.getenv('CAPTURE'):
                    p.screenshot(path=os.path.join(os.environ['CAPTURE'], f'{slug}-{width}.png'))
                if width == 320:
                    p.route('**/index.json', lambda route: route.abort())
                    p.reload()
                    expect(p.locator('#error')).to_contain_text('did not load')
                    expect(p.locator('#search')).to_be_disabled()
                    expect(p.locator('#download')).to_be_visible()
                p.close()
            server.shutdown()
        browser.close()


def exercise(p):
    expect(p.locator('#amount')).to_contain_text('727 holds')
    expect(p.locator('#gaps')).to_contain_text('304 days')
    expect(p.locator('#evidence')).to_contain_text('35377')
    p.locator('#shelf button').first.click()
    p.click('#forward')
    expect(p.locator('#amount')).to_contain_text('Outside this list')
    p.fill('#search','Girl on the train')
    p.locator('#hits button').first.click()
    expect(p.locator('#detail')).to_contain_text('74 of 235')
    p.click('#last')
    p.reload()
    expect(p.locator('#book')).to_contain_text('Paula Hawkins')
    p.click('#play')
    p.wait_for_function("document.querySelector('#amount').textContent === 'Outside this list'")
    p.click('#play')
    p.select_option('#branch','EPLGMU')
    expect(p.locator('#gaps')).to_contain_text('of 106')
    link=p.url
    p.click('#jump')
    assert p.url == link
    p.locator('#options button').first.click()
    expect(p.locator('#answer')).to_contain_text('appeared more often')
    p.click('#inspect')
    p.select_option('#branch','EPLRIV')
    p.select_option('#stamp',label='Apr 5, 2019')
    expect(p.locator('#amount')).to_contain_text('727 holds')
    p.evaluate("scrollTo(0,0)")


if __name__ == '__main__':
    check()
