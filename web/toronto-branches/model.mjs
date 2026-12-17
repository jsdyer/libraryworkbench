export const shown=n=>n==null?'Unreported':n.toLocaleString('en-CA',{maximumFractionDigits:0})
export const name=branch=>branch.name.split(' (formerly ')[0]

export function notes(context,code,row){
  const [year,visits]=row
  const info=[]
  for(const [key,a,b,message,url] of context.branches){
    if(code===key&&year>=a&&year<=b)info.push(['Branch',message,url||'https://tpl.ca/locations/'+key+'/'])
  }
  if(context.city[year])info.push(['System',...context.city[year]])
  if(visits!=null&&!Number.isInteger(visits))
    info.push(['Source','TPL reports '+visits+' visits. Rounded for display.','https://open.toronto.ca/dataset/library-visits/'])
  return info
}

export function change(now,prev){
  if(now==null||prev==null)return null
  return {difference:now-prev,percent:prev===0?null:(now-prev)*100/prev}
}

export function compare(rows,year){
  const current=rows.find(r=>r[0]===year)
  const previous=rows.find(r=>r[0]===year-1)
  if(!current)throw Error('Missing year')
  const views=[1,2].map(i=>change(current[i],previous?.[i]))
  let summary
  if(!previous)summary='No previous year for this branch code.'
  else if(views.includes(null)){
    const missing=views[0]===null?1:2
    const y=current[missing]===null?year:year-1
    const available=views[missing===1?1:0]
    const movement=available?(available.difference>0?'rose':available.difference<0?'fell':'held steady'):null
    summary=(missing===1?'No visit count':'No borrowing count')+' for '+y+'.'
    if(movement)summary+=' '+(missing===1?'Borrowing':'Visits')+' '+movement+'.'
  }
  else {
    const [v,b]=views.map(x=>Math.sign(x.difference))
    if(v===b)summary=v===1?'Visits and borrowing both rose.':v===-1?'Visits and borrowing both fell.':'Both counts stayed the same.'
    else{
      const action=n=>n===1?'rose':n===-1?'fell':'held steady'
      summary='Visits '+action(v)+' while borrowing '+action(b)+'.'
    }
  }
  return {current,previous,views,summary}
}

export function csv(branch,code,context){
  function cell(x){
    const s=String(x??'')
    return '"'+(/^\s*[=+@-]/.test(s)?"'":'')+s.replaceAll('"','""')+'"'
  }
  const rows=branch.rows.map(r=>[code,branch.name,...r,notes(context,code,r).map(([label,text,url])=>label+' · '+text+' '+url).join(' | ')])
  return [['Branch code','Branch','Year','Visits','Physical checkouts and renewals','Context'],...rows]
    .map(r=>r.map(cell).join(',')).join('\r\n')
}
