"""Publish the same-year BC board comparison alongside its source survey."""
from html import escape
import json
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

from branch_reports import render as render_branch_reports

ROOT_URL='https://coolcode.ca/libraryworkbench/'
ROUTE='provincial-library-statistics/burnaby-vancouver-2025/'
TITLE='Burnaby and Vancouver public library circulation in 2025'


def render(stage):
    data=json.loads((stage/'provincial-library-statistics/records.json').read_text())
    boards=['Burnaby Public Library','Vancouver Public Library']
    surveys={r[0]:r for r in data['rows'] if r[0] in boards and r[1:4]==['British Columbia','2025','Physical circulation'] and r[5]=='Annual'}
    if set(surveys)!=set(boards):
        raise ValueError('Missing a library board for the 2025 comparison')
    rows=''
    for board in boards:
        record=surveys[board]
        count=int(str(record[4]).replace(',',''))
        population,rate=record[6:]
        if not population or rate=='':
            raise ValueError('Missing board service population')
        rows+=f'<tr><th scope="row">{escape(board)}</th><td>{count:,}</td><td>{population:,}</td><td>{rate:.3f}</td></tr>'
    a,b=(surveys[board] for board in boards)
    text=(f'Burnaby recorded {a[7]:.3f} physical loans per person served in 2025. Vancouver recorded {b[7]:.3f}. '
          f'The provincial survey reports an estimated service population of {a[6]:,} for Burnaby and {b[6]:,} for Vancouver.')
    url='../?'+escape(urlencode({'cmp-region':'British Columbia','cmp-period':'2025','cmp-a':boards[0],'cmp-b':boards[1]}))+'#compare'
    html=f'''<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{TITLE} · Library Workbench</title><meta name="description" content="{escape(text,quote=True)}"><link rel="canonical" href="{ROOT_URL+ROUTE}"><link rel="stylesheet" href="../style.css"><link rel="icon" href="../../shelf.svg"></head><body>
<header><a href="/">CoolCode</a><a href="../../">Library Workbench</a></header><main><h1>{TITLE}</h1><p class="intro">{escape(text)}</p><p><small>No CoolCode account · No ads · <a href="/about/#our-commitments">How CoolCode works</a></small></p>
<div class="scroll"><table><caption>Annual physical circulation in BC’s 2025 public library survey</caption><thead><tr><th>Library system</th><th>Print and other physical loans</th><th>Estimated service population</th><th>Loans per person served</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>Each rate divides the board’s reported print and other physical circulation by its estimated service population. One person can borrow many items. The measure describes circulation across the service area and does not identify individual borrowers.</p>
<p><a href="{url}">Open these boards and compare other indicators or survey years</a>.</p><p>Source checked {escape(data['checked'])}. <a href="https://catalogue.data.gov.bc.ca/dataset/bc-public-libraries-statistics">British Columbia public libraries statistics</a>.</p></main>
<footer><a href="/report/?tool=libraryworkbench">Report an issue</a></footer><script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script></body></html>'''
    dest=stage/ROUTE
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'index.html').write_text(html,encoding='utf-8')
    reports=render_branch_reports(stage, ROOT_URL)
    sitemap=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for url in (ROOT_URL,ROOT_URL+'provincial-library-statistics/',ROOT_URL+ROUTE,ROOT_URL+'toronto-branches/',ROOT_URL+'edmonton-holds/',ROOT_URL+'libraryperks/',*reports):
        ET.SubElement(ET.SubElement(sitemap,'url'),'loc').text=url
    ET.ElementTree(sitemap).write(stage/'sitemap.xml',encoding='utf-8',xml_declaration=True)
