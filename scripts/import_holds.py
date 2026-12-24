"""Rebuild a branch and title index from the pinned City of Edmonton capture."""
from collections import defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import io
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'archive/2026-12-24/qdgm-hex6.csv.gz'
SHA256 = '9ccd861478fb5c589b5803867f35b1c8b7fab64f68f0875a7b90eed06f6fb77e'
OUTPUT = ROOT/'web/edmonton-holds/index.json'


def extract(rows):
    branches = defaultdict(dict)
    titles = set()
    ids = set()
    count = 0
    for n, row in enumerate(rows, 2):
        code = row['Branch ID']
        day = datetime.strptime(row['As of Date'], '%b %d, %Y').date().isoformat()
        name = row['Branch Name']
        holds = int(row['Number of Holds'])
        title = row['Title']
        key = row['Row ID']
        if key in ids or not re.fullmatch('EPL[A-Z]{3}',code) or holds < 0:
            raise ValueError(f'Unexpected branch, duplicate ID or count at CSV row {n}')
        ids.add(key)
        titles.add(title)
        label, items = branches[code].setdefault(day, (name, {}))
        if title in items or name != label:
            raise ValueError(f'Ambiguous title or branch at CSV row {n}')
        items[title] = (holds, n)
        count += 1
    if count!=47764 or len(branches)!=22 or len({day for days in branches.values() for day in days})!=235:
        raise ValueError('Incomplete historical coverage')
    title_list = sorted(titles)
    index = {title:i for i,title in enumerate(title_list)}
    records = {}
    for code, days in sorted(branches.items()):
        snapshots = []
        for day, (name, items) in sorted(days.items()):
            ordered = sorted(items, key=lambda t:(-items[t][0],t))
            snapshots.append([day, name, [[index[t], *items[t]] for t in ordered]])
        records[code] = snapshots
    return {'branches':records,'titles':title_list,'count':count}


def build(raw):
    if hashlib.sha256(raw).hexdigest()!=SHA256:
        raise ValueError('Source changed. Review before making a separate release.')
    return extract(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


if __name__=='__main__':
    data = build(gzip.decompress(SOURCE.read_bytes()))
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',',':'))+'\n')
