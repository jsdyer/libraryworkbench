"""Join Toronto Public Library sources by published code and year, never export order."""
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re

BASE = 'https://ckan0.cf.opendata.inter.prod-toronto.ca/'
TARGET = Path(__file__).resolve().parents[1]/'web/data/toronto.json'
SETS = {'loans': 'library-circulation', 'visits': 'library-visits', 'directory': 'library-branch-general-information'}
# Historical labels from TPL's branch histories. Never pool two branch codes.
OLD = {'JD': ('Jane/Dundas','DGH'), 'PE': ('Perth/Dupont','JT')}
UNKNOWN = {'TM'}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def records(raw, fields):
    rows=csv.DictReader(StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    header=rows.fieldnames or []
    require(set(fields+['BranchCode'])<=set(header) and len(header)==len(set(header)), 'Review Toronto CSV columns')
    for row in rows:
        require(None not in row and None not in row.values(), 'Bad Toronto row width')
        require(re.fullmatch('[A-Z0-9]{1,10}',row['BranchCode']), 'Unexpected Toronto code')
        yield row


def series(raw, field, current):
    values={}
    for row in records(raw,['Year',field]):
        code=row['BranchCode']
        require(re.fullmatch('[0-9]{4}',row['Year']) and 1900<int(row['Year'])<=current,'Invalid library year')
        key=(code,int(row['Year']))
        require(key not in values,'Repeated Toronto branch and year')
        # TPL's 2024 High Park export has one fractional observation. Preserve it verbatim.
        if key==('HP',2024) and field=='Visits' and row[field]=='151483.5271':
            values[key]=float(row[field])
            continue
        require(re.fullmatch('[0-9]{1,10}',row[field]),'Invalid Toronto count')
        values[key]=int(row[field])
    return values


def directory(raw):
    entries={}
    for row in records(raw,['BranchName','PhysicalBranch','DIH']):
        key=row['BranchCode']
        label=row['BranchName'].strip().replace(' (formely ', ' (formerly ')
        require(key not in entries and label and row['PhysicalBranch'] in ('0','1'), 'Invalid Toronto directory entry')
        entries[key]=dict(name=label, physical=row['PhysicalBranch']=='1', hub=row['DIH']=='1')
    return entries


def combine(raw, today, sources, previous=None):
    current=int(today[:4])
    lookup=directory(raw['directory'])
    loans=series(raw['loans'],'Circulation',current)
    visits=series(raw['visits'],'Visits',current)
    keys=set(visits)|set(loans)
    require(lookup['VIR']['physical'] is False and lookup['BKONE']['physical'] is False,'Review virtual and mobile services')
    require({code for code,_ in keys}<=lookup.keys()|OLD.keys()|UNKNOWN, 'Classify new Toronto codes')
    branches={k:v for k,v in lookup.items() if v['physical']}
    for key,(name,successor) in OLD.items():
        require(key not in lookup and successor in branches, 'Review changed Toronto codes')
        branches[key]=dict(name=name,physical=True,hub=False,successor=successor)
        branches[successor]['earlier']=key
    outside={}
    for code,year in sorted(keys):
        item=[year,visits.get((code,year)),loans.get((code,year))]
        if code in branches:
            branches[code].setdefault('rows',[]).append(item)
        else:
            outside.setdefault(code,[]).append(item)
    branches={k:v for k,v in branches.items() if v.get('rows')}
    result=dict(schema=1,retrieved=today,branches=branches,other=outside,sources=sources,
                count=sum(len(v['rows']) for v in branches.values()),
                totals={k:[len(data),sum(data.values())] for k,data in [('loans',loans),('visits',visits)]},
                physical=sum(1 for key in branches if key not in OLD))
    validate(result,previous)
    return result


def validate(data,previous=None):
    branches=data['branches']
    other=data['other']
    require(data['schema']==1 and len(branches)>=100 and data['count']>=1300 and
            'VIR' in other and 'BKONE' in other and not set(branches)&set(other), 'Missing Toronto records')
    require(data['physical']==len(set(branches)-OLD.keys()) and data['count']==sum(len(v['rows']) for v in branches.values()),
            'Toronto branch count mismatch')
    totals={'visits':[0,0],'loans':[0,0]}
    for code,rows in {**other,**{k:v['rows'] for k,v in branches.items()}}.items():
        require(rows and [r[0] for r in rows]==sorted(set(r[0] for r in rows)), 'Duplicate or out of order years')
        for year,visits,loans in rows:
            for label,n in [('visits',visits),('loans',loans)]:
                if n is None:
                    continue
                require(type(n) is int and n>=0 or (code,year,label,n)==('HP',2024,'visits',151483.5271),'Invalid Toronto count')
                totals[label][0]+=1
                totals[label][1]+=n
    require(data['totals']==totals, 'Toronto source totals disagree')
    years={r[0] for b in branches.values() for r in b['rows']}
    for y in years:
        for i in (1,2):
            n=sum(r[i] is not None for b in branches.values() for r in b['rows'] if r[0]==y)
            require(n>=90, 'Incomplete Toronto release. Check both annual sources.')
    if previous:
        require(previous['retrieved']<=data['retrieved'], 'Toronto retrieval went backwards')
        for key,old in previous['sources'].items():
            require(datetime.fromisoformat(data['sources'][key]['metadata'])>=datetime.fromisoformat(old['metadata']),
                    'Toronto catalogue date went backwards')
        for section in ('branches','other'):
            for key,item in previous[section].items():
                require(key in data[section],'A Toronto code disappeared or changed classification')
                prev=item['rows'] if section=='branches' else item
                fresh=data[section][key]
                by_year={r[0]:r for r in (fresh['rows'] if section=='branches' else fresh)}
                for row in prev:
                    require(row[0] in by_year and all(value is None or by_year[row[0]][i] is not None
                        for i,value in enumerate(row)), 'A reported Toronto value disappeared')


def resource(package, name):
    require(package['name']==name and package['license_id']=='open-government-licence-toronto','Review Toronto licence or package')
    matches=[r for r in package['resources'] if r.get('datastore_active') and r['format'].upper()=='CSV'
             and r['url']==BASE+'datastore/dump/'+r['id']]
    require(len(matches)==1,'Ambiguous Toronto export')
    return matches[0]['url']


def collect(get):
    raw={}
    sources={}
    for key,name in SETS.items():
        package=json.loads(get(BASE+'api/3/action/package_show?id='+name))['result']
        url=resource(package,name)
        raw[key]=get(url)
        sources[key]=dict(url=url,sha256=sha256(raw[key]).hexdigest(),metadata=package['metadata_modified'])
    previous=json.loads(TARGET.read_text()) if TARGET.exists() else None
    data=combine(raw,datetime.now(timezone.utc).date().isoformat(),sources,previous)
    temp=TARGET.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
    temp.replace(TARGET)
    print('Checked Toronto physical branch-years',data['count'])


if __name__=='__main__':
    from refresh import retrieve
    collect(retrieve)
