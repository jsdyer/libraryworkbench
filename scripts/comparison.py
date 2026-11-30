from html import escape

def prepare(rows):
    province='British Columbia'
    left,right='Vancouver Public Library','Burnaby Public Library'
    years=[{r[2] for r in rows if r[1]==province and r[0]==board} for board in (left,right)]
    period=max(years[0]&years[1])
    labels={}
    for system,region,year,measure,count,window,population,per_person in rows:
        if region==province and year==period and system in (left,right):
            labels.setdefault((measure,window),{})[system]=(count,per_person)
    values=[]
    for (measure,window),pair in sorted(labels.items()):
        cells=[measure,window]
        for board in (left,right):
            count,rate=pair.get(board,('',''))
            if str(count).replace(',','').isdigit():
                count=f'{int(str(count).replace(",","")):,}'
            cells.extend([count if count!='' else '—',f'{rate:.3f}' if rate!='' else '—'])
        values.append(cells)
    headings=['Survey indicator','Period',left+' · reported',left+' · per person',right+' · reported',right+' · per person']
    return province,period,left,right,headings,values

def render(rows):
    province,period,left,right,headings,values=prepare(rows)
    h=''.join('<th scope="col">'+escape(c)+'</th>' for c in headings)
    b=''.join('<tr>'+''.join('<td>'+escape(str(c))+'</td>' for c in row)+'</tr>' for row in values)
    return f'''<section id="compare"><h2>Compare two public library systems</h2><p>Compare boards in the same provincial survey and reporting year. Each count keeps its original reporting period. Per-person values use the source’s service population. A dash marks an unreported count or an unavailable denominator.</p>
<form id="peer-form"><label>Province<select id="cmp-region"><option>{province}</option></select></label><label>Survey year<select id="cmp-period"><option>{period}</option></select></label><label>First board<select id="cmp-a"><option>{left}</option></select></label><label>Second board<select id="cmp-b"><option>{right}</option></select></label></form>
<p id="cmp-caption" aria-live="polite">{left} and {right} in {period}</p><div class="scroll"><table><thead><tr id="cmp-head">{h}</tr></thead><tbody id="cmp-rows">{b}</tbody></table></div></section>'''
