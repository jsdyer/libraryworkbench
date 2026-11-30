"""Keep provincial survey indicators in their original reporting periods."""
from feature_io import refresh
import csv
import openpyxl
def collect(get,c):
    rows=[]
    with get('bc-library.csv',c['inputs'][0]).open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            system=r['1 Legal Name of Library System']
            for label,key in [('Physical circulation','556 Total circulation of print and other physical materials'),('Electronic circulation or use','579 Total circulation and/or usage of all electronic materials'),('In-person visits','775 In-person visits.'),('Program attendance','720 Total program attendance')]:
                val=r[key]
                if val.strip():rows.append([system,'British Columbia',r['Period'],label,val,'Annual'])
    book=openpyxl.load_workbook(get('on-library.xlsx',c['inputs'][1]),read_only=True,data_only=True)
    rowsheet=book.active.values;head=next(rowsheet)
    def col(prefix):return next(i for i,n in enumerate(head) if n and n.startswith(prefix))
    for r in rowsheet:
        if not r[0] or not str(r[2]).isdigit():continue
        for label,prefix,period in [('Physical circulation','F1.0 ','Annual'),('E-book downloads or borrows','F1.1 ','Annual'),('Program attendance','F2.2.A ','Annual'),('In-person visits','G1.5.1.W ','Typical week')]:
            val=r[col(prefix)]
            if val is not None:rows.append([r[0],'Ontario',str(r[2]),label,val,period])
    book.close();years=sorted(set(r[2] for r in rows if r[1]=='British Columbia'))
    return sorted(rows,key=lambda r:(-int(r[2]),r[0],r[3])),f'BC {years[0]}–{years[-1]} · Ontario 2024'
if __name__=='__main__':refresh(collect)
