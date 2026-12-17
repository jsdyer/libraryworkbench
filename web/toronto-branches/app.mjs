import {name,shown,compare,notes,csv} from './model.mjs'

const $=id=>document.getElementById(id)
const el=(tag,text='',cls='')=>{
  const node=document.createElement(tag)
  node.textContent=text
  node.className=cls
  return node
}
const link=(text,url)=>{
  const a=el('a',text)
  a.href=url
  return a
}
async function json(url){
  const response=await fetch(url)
  if(!response.ok)throw Error('File unavailable')
  return response.json()
}

function changeWords(change,year){
  if(!change)return 'No year-over-year comparison'
  const {difference,percent}=change
  if(!difference)return 'Unchanged from '+(year-1)
  const relative=percent==null?'':(Math.abs(percent)<.1?'<0.1':Math.abs(percent).toFixed(1))+'%'
  return shown(Math.abs(difference))+(difference>0?' more':' fewer')+(relative?' ('+relative+')':'')+' than in '+(year-1)
}

function renderNotes(parent,details){
  for(const [label,content,url] of details)parent.append(link(label+' · '+content,url))
}

async function run(){
  const [data,config]=await Promise.all([json('../data/toronto.json'),json('./context.json')])
  const {branches}=data
  if(data.schema!==1||data.count!==Object.values(branches).reduce((n,b)=>n+b.rows.length,0))throw Error()
  const params=new URLSearchParams(location.search)
  let code=Object.hasOwn(branches,params.get('branch'))?params.get('branch'):config.start
  let year=Number(params.get('year')),url
  for(const [key,b] of Object.entries(branches).sort((a,b)=>a[1].name.localeCompare(b[1].name,'en-CA'))){
    $('branch').add(new Option(b.name+(b.successor?' · older code':'')+' · '+key,key))
  }
  $('examples').append(el('span','Try'))
  for(const key of config.examples){
    const button=el('button',name(branches[key]))
    button.onclick=()=>{code=key;year=0;select()}
    $('examples').append(button)
  }
  const rows=Object.values(branches).flatMap(b=>b.rows)
  const years=rows.map(r=>r[0])
  $('coverage').textContent=data.physical+' current branches · '+shown(data.count)+' branch-years including former codes · '+Math.min(...years)+'–'+Math.max(...years)+' · Files checked '+data.retrieved+'.'
  $('outside').append(el('p',shown(data.totals.visits[0])+' visit rows and '+shown(data.totals.loans[0])+' circulation rows checked across all service codes. '+rows.filter(r=>r[1]==null).length+' branch-years have no visit figure.'))
  for(const [y,,n] of data.other.TM||[])$('outside').append(el('p',y+' · '+shown(n)+' transactions labelled TM could not be assigned to a branch in the directory.'))
  for(const [y,,n] of data.other.VIR.slice().reverse())$('digital').append(el('div',y+' · '+shown(n)))

  function select(){
    const b=branches[code]
    if(!b.rows.some(r=>r[0]===year))year=b.rows.at(-1)[0]
    $('branch').value=code
    $('year').replaceChildren()
    for(const [y] of b.rows.slice().reverse())$('year').add(new Option(y,y))
    $('year').value=String(year)
    $('history').textContent=name(b)+' · annual counts'
    $('series').replaceChildren()
    const max=Math.max(1,...b.rows.flatMap(r=>r.slice(1)))
    for(const row of b.rows.slice().reverse()){
      const wrap=el('div','','annual')
      const btn=el('button',row[0])
      btn.setAttribute('aria-label','Compare '+row[0])
      btn.dataset.year=row[0]
      btn.onclick=()=>{
        year=row[0]; $('year').value=String(year)
        focusYear()
        $('finding').focus()
      }
      wrap.append(btn)
      const chart=el('div','','chart')
      for(const [i,label] of ['Visits','Borrowing'].entries()){
        const n=row[i+1]
        const line=el('div','','measure')
        const track=el('div','','track')
        const bar=el('div','','bar')
        if(n!=null)bar.style.width=100*n/max+'%'
        else track.hidden=true
        track.append(bar)
        line.append(el('span',label),track,el('b',shown(n)))
        chart.append(line)
      }
      const context=el('div','','context')
      renderNotes(context,notes(config,code,row))
      wrap.append(chart,context)
      $('series').append(wrap)
    }
    if(url)URL.revokeObjectURL(url)
    url=URL.createObjectURL(new Blob(['\ufeff',csv(b,code,config)],{type:'text/csv;charset=utf-8'}))
    $('download').href=url
    $('download').download='tpl-'+code+'-history.csv'
    focusYear()
  }

  function focusYear(){
    const b=branches[code]
    const {current,previous,views,summary}=compare(b.rows,year)
    $('period').textContent=name(b)+' · '+(previous?(year-1)+' to ':'')+year
    $('finding').textContent=summary
    $('stats').replaceChildren()
    for(const [i,label] of ['Visits','Physical checkouts and renewals'].entries()){
      const box=el('div','','metric')
      box.append(el('span',label+' · '+year),el('strong',shown(current[i+1])),el('div',changeWords(views[i],year)))
      $('stats').append(box)
    }
    $('events').replaceChildren()
    renderNotes($('events'),notes(config,code,current))
    if(current[1]==null)$('events').append(el('p','No visit count was reported. Online renewals of physical items can still be credited to the borrower’s home branch.'))
    $('related').replaceChildren()
    const next=b.successor||b.earlier
    if(next)$('related').append(link((b.successor?'Later code · ':'Earlier code · ')+name(branches[next]),'?branch='+next))
    if(!b.successor)$('related').append(link('Branch hours and services','https://tpl.ca/locations/'+code+'/'))
    if(b.hub)$('related').append(link('Plan a Toronto 3D print','../?project=print&city=Toronto#toronto-fit'))
    for(const btn of $('series').querySelectorAll('button'))btn.setAttribute('aria-pressed',String(+btn.dataset.year===year))
    $('share').href='?'+new URLSearchParams({branch:code,year})
    history.replaceState(null,'',$('share').href)
  }
  $('finding').tabIndex=-1
  $('branch').onchange=()=>{code=$('branch').value;select()}
  $('year').onchange=()=>{year=+$('year').value;focusYear()}
  select()
  $('ready').hidden=false
  $('status').hidden=true
}
run().catch(()=>{$('status').textContent='Could not verify the branch files. Reload or try again later.'})
