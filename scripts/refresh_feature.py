"""Keep survey definitions and their original service-population denominators."""
import csv
import openpyxl
from feature_io import refresh


def number(value):
    text = str(value or '').replace(',', '').strip()
    if isinstance(value, (int, float)):
        return value
    return int(text) if text.isdigit() else None


def with_population(row, population):
    count = number(row[4])
    rate = round(count / population, 3) if count is not None and population and population > 0 else ''
    return [*row, population if population is not None else '', rate]


def collect(get, cfg):
    rows = []
    measures = [('Physical circulation','556 Total circulation of print and other physical materials'),
                ('Electronic circulation or use','579 Total circulation and/or usage of all electronic materials'),
                ('In-person visits','775 In-person visits.'),('Program attendance','720 Total program attendance')]
    with get('bc-library.csv',cfg['inputs'][0]).open(encoding='utf-8-sig',newline='') as stream:
        for record in csv.DictReader(stream):
            system = record['1 Legal Name of Library System']
            population = number(record['4 Estimated Service Population'])
            for label, field in measures:
                value = record[field]
                if value.strip():
                    rows.append(with_population([system,'British Columbia',record['Period'],label,value,'Annual'],population))
    book = openpyxl.load_workbook(get('on-library.xlsx',cfg['inputs'][1]),read_only=True,data_only=True)
    try:
        source = iter(book.active.values)
        headers = next(source)
        def column(prefix):
            return next(i for i,name in enumerate(headers) if name and name.startswith(prefix))
        measures = [(label,column(prefix),period) for label,prefix,period in [
            ('Physical circulation','F1.0 ','Annual'),('E-book downloads or borrows','F1.1 ','Annual'),
            ('Program attendance','F2.2.A ','Annual'),('In-person visits','G1.5.1.W ','Typical week')]]
        resident, contracting = column('P1.1 '), column('P1.2 ')
        for record in source:
            if not record[0] or not str(record[2]).isdigit():
                continue
            residents, contracts = number(record[resident]), number(record[contracting])
            population = residents + contracts if residents is not None and contracts is not None else None
            for label,i,period in measures:
                if record[i] is not None:
                    rows.append(with_population([record[0],'Ontario',str(record[2]),label,record[i],period],population))
    finally:
        book.close()
    years = sorted({r[2] for r in rows if r[1]=='British Columbia'})
    return sorted(rows,key=lambda r:(-int(r[2]),r[0],r[3])), f'BC {years[0]}–{years[-1]} · Ontario 2024'

if __name__=='__main__':
    refresh(collect)
