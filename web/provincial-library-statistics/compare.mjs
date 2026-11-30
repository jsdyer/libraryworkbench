const integer = new Intl.NumberFormat('en-CA',{maximumFractionDigits:0});
function reported(value) {
  if (value==='' || value==null) return '—';
  const text=String(value).replace(/,/g,'');
  return /^\d+(?:\.\d+)?$/.test(text) ? integer.format(Number(text)) : String(value);
}
export function comparison(rows,province,year,a,b) {
  const labels = new Map();
  const populations = new Map();
  for (const [system,region,period,measure,count,window,pop,rate] of rows) {
    if (region!==province || period!==year || (system!==a && system!==b)) continue;
    const label=JSON.stringify([measure,window]);
    if (!labels.has(label)) labels.set(label,new Map());
    labels.get(label).set(system,[reported(count),rate==='' || rate==null ? '—' : Number(rate).toFixed(3)]);
    if (pop!=='' && pop!=null) populations.set(system,pop);
  }
  const body=[...labels.keys()].sort().map(label=>[...JSON.parse(label),...(labels.get(label).get(a)||['—','—']),...(labels.get(label).get(b)||['—','—'])]);
  const head=['Survey indicator','Period',a+' · reported',a+' · per person',b+' · reported',b+' · per person'];
  return {head,body,population:[a,b].map(k=>populations.has(k) ? k+' '+integer.format(populations.get(k)) : k+' unreported').join(' · ')};
}
export function setup(data,ui) {
  const rows=data.rows;
  const regions=[...new Set(rows.map(r=>r[1]))].sort();
  ui.options('region',regions,ui.param('region') || 'British Columbia');
  function updateYears(init) {
    const years=[...new Set(rows.filter(r=>r[1]===ui.val('region')).map(r=>r[2]))].sort().reverse();
    ui.options('period',years,init ? ui.param('period') || years[0] : ui.val('period'));
  }
  function updateBoards(init) {
    const filtered=rows.filter(r=>r[1]===ui.val('region') && r[2]===ui.val('period'));
    const names=[...new Set(filtered.map(r=>r[0]))].sort();
    ui.pair(names,init ? ui.param('a') || 'Vancouver Public Library' : ui.val('a'),init ? ui.param('b') || 'Burnaby Public Library' : ui.val('b'));
  }
  function draw(save) {
    const region=ui.val('region'),period=ui.val('period'),a=ui.val('a'),b=ui.val('b');
    const result=comparison(rows,region,period,a,b);
    ui.show(result,region+' · '+period+' · Service population: '+result.population);
    if (save) ui.save(['region','period','a','b']);
  }
  ui.change('region',()=>{updateYears(false);updateBoards(false);draw(true);});
  ui.change('period',()=>{updateBoards(false);draw(true);});
  for (const which of ['a','b']) ui.change(which,()=>{ui.separate(which);draw(true);});
  updateYears(true);updateBoards(true);draw(false);
}
