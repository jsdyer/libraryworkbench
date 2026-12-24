import {gap, nearest, indexBranch, positions, challenge, matching} from './model.mjs';
const $=id=>document.getElementById(id);
const make=(tag,text)=>{
  const n=document.createElement(tag);
  if(text!==undefined)n.textContent=text;
  return n;
};
const stamp=day=>new Date(day+'T12:00:00Z').toLocaleDateString('en-CA',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});
const params=new URLSearchParams(location.hash.slice(1));
let branches, titles, days, runs, index, book, pinned, timer;
const name=id=>titles[id]||'Title missing from source';
const branchName=code=>branches[code].findLast(day=>day[1])?.[1] || code;
const label=code=>branchName(code)+' · '+code;

function stop(){
  clearInterval(timer);
  timer=null;
  $('play').textContent='▶ Play';
}
function selectTitle(id,atIndex){
  stop();
  pinned=true;
  book=id;
  index=atIndex;
  draw();
}
function changeDay(i){
  index=Math.min(days.length-1,Math.max(0,i));
  if(!pinned) book=days[index][2][0][0];
  draw();
}
function shelf(books){
  const top=books[0][1];
  $('shelf').replaceChildren();
  for(const [id,n,rank] of positions(books)){
    const button=make('button');
    button.setAttribute('aria-pressed', String(id===book));
    button.setAttribute('aria-label','Rank '+rank+' · '+name(id)+' · '+n+' holds');
    button.title=name(id);
    const bar=make('i');
    bar.style.width=100*n/top+'%';
    button.append(make('b',rank),make('span',name(id).split(' / ')[0]),make('strong',n),bar);
    button.onclick=()=>{
      selectTitle(id,index);
      $('card').focus({preventScroll:true});
      if(matchMedia('(max-width:750px)').matches) $('card').scrollIntoView({block:'start'});
    };
    $('shelf').append(button);
  }
}
function draw(){
  const [date,branch,books]=days[index];
  const code=$('branch').value;
  const branchLabel=(branch||'Branch name missing')+' · '+code;
  $('scrub').value=$('stamp').value=index;
  $('scrub').setAttribute('aria-valuetext',stamp(date));
  $('date').textContent=stamp(date);
  $('branchLabel').textContent=branchLabel+' · '+books.length+' entries · holds';
  $('back').disabled=index===0;
  $('forward').disabled=index===days.length-1;
  const gaps=[];
  if(index>0) gaps.push('Previous list '+gap(days[index-1][0],date)+' days earlier');
  if(index+1<days.length) gaps.push('Next list '+gap(date,days[index+1][0])+' days later');
  $('gaps').textContent='List '+(index+1)+' of '+days.length+' · '+gaps.join(' · ')+'. Playback skips missing dates.';
  shelf(books);
  const series=runs.get(book);
  const now=series.find(d=>d.i===index);
  const first=series[0], last=series.at(-1);
  const max=Math.max(...series.map(d=>d.holds));
  $('book').textContent=name(book);
  $('amount').textContent=now?now.holds+' holds':'Outside this list';
  $('detail').textContent=(pinned?'Following this title':'Top of this list')+' · '+series.length+' of '+days.length+
    ' dated lists. Peak '+max+' holds. Last listed '+stamp(last.stamp)+'.';
  $('runs').replaceChildren(...series.map(d=>new Option(stamp(d.stamp)+' · '+d.holds+' holds',d.i)));
  if(!now) $('runs').prepend(new Option('Go to a listed date',''));
  $('runs').value=now?String(index):'';
  $('first').onclick=()=>selectTitle(book,first.i);
  $('last').onclick=()=>selectTitle(book,last.i);
  $('timeline').replaceChildren(...days.map(()=>make('i')));
  $('ends').replaceChildren(make('span',days[0][0]),make('span',days.at(-1)[0]));
  for(const point of series) {
    const marker=$('timeline').children[point.i];
    marker.title=stamp(point.stamp)+' · '+point.holds+' holds';
    marker.style.height=100*point.holds/max+'%';
  }
  const current=$('timeline').children[index];
  current.className='current';
  if(!now) current.style.height='3px';
  const next=days[last.i+1];
  $('track').textContent=(next?'Absent from the next list on '+stamp(next[0])+'. ':'Archive ends on its last appearance. ')+
    'Each column is a snapshot, equally spaced. Blank means unlisted. Red marks the selected date.';
  $('evidence').textContent=branchLabel+' · '+date+' · '+(now?'CSV row '+now.row+' · Number of Holds '+now.holds:
    'No exact title match. This tells us nothing about the number of holds.');
  history.replaceState(null,'','#'+new URLSearchParams({branch:code,date,title:book,follow:pinned?'yes':'no'}));
}
function search(limit=8){
  const text=$('search').value;
  $('results').hidden=!text.trim();
  if($('results').hidden)return;
  const ids=matching(text,titles,runs);
  $('count').textContent=ids.length+' matching titles · choose one to open its first appearance';
  $('hits').replaceChildren(...ids.slice(0,limit).map(id=>{
    const series=runs.get(id);
    const b=make('button',name(id)+' · '+series.length+' lists');
    b.onclick=()=>{
      $('search').value='';
      $('results').hidden=true;
      selectTitle(id,series[0].i);
      $('card').focus();
    };
    return b;
  }));
  $('more').hidden=limit>=ids.length;
  $('more').onclick=()=>search(limit+12);
}
function question(){
  const choices=challenge(runs,titles);
  $('guess').hidden=!choices.length;
  $('answer').textContent='';
  $('inspect').hidden=true;
  $('round').textContent=label($('branch').value)+' · Which exact title appeared on more of this branch’s '+days.length+' archived dates? Count every appearance, even after a break.';
  $('options').replaceChildren(...choices.map(id=>{
    const b=make('button',name(id));
    b.onclick=()=>{
      stop();
      const winner=choices.reduce((a,b)=>runs.get(a).length>runs.get(b).length?a:b);
      for(const [i,node] of Array.from($('options').children).entries()){
        node.setAttribute('aria-pressed',String(choices[i]===winner));
        node.disabled=true;
        const series=runs.get(choices[i]);
        node.append(make('p',series.length+' lists · last on '+stamp(series.at(-1).stamp)));
      }
      $('answer').textContent=winner===id?'You got it! The highlighted book appeared more often.':'The highlighted book appeared more often.';
      $('inspect').hidden=false;
      $('inspect').onclick=()=>{
        selectTitle(winner,runs.get(winner).at(-1).i);
        $('card').focus();
        $('card').scrollIntoView({block:'start'});
      };
    };
    return b;
  }));
}
function loadBranch(restore=false){
  stop();
  const wanted=restore?(params.get('date')||'2019-04-05'):days[index][0];
  days=branches[$('branch').value];
  runs=indexBranch(days);
  index=nearest(days,wanted);
  $('stamp').replaceChildren(...days.map(([date],i)=>new Option(stamp(date),i)));
  $('scrub').max=days.length-1;
  $('search').value='';
  $('results').hidden=true;
  const selected=Number(params.get('title'));
  pinned=restore&&params.has('title')&&params.get('follow')!=='no'&&runs.has(selected);
  book=pinned?selected:days[index][2][0][0];
  draw();
  question();
}
fetch('./index.json').then(r=>r.json()).then(data=>{
  ({branches,titles}=data);
  const codes=Object.keys(branches).sort((a,b)=>branchName(a).localeCompare(branchName(b)));
  $('branch').replaceChildren(...codes.map(code=>new Option(label(code),code)));
  $('branch').value=codes.includes(params.get('branch'))?params.get('branch'):'EPLRIV';
  $('card').tabIndex=-1;
  $('branch').onchange=()=>loadBranch();
  $('stamp').onchange=$('scrub').oninput=e=>{stop();changeDay(+e.target.value);};
  $('back').onclick=()=>{stop();changeDay(index-1);};
  $('forward').onclick=()=>{stop();changeDay(index+1);};
  $('play').onclick=()=>{
    if(timer)return stop();
    if(index===days.length-1) changeDay(0);
    $('play').textContent='Ⅱ Pause';
    timer=setInterval(()=>{
      changeDay(index+1);
      if(index===days.length-1)stop();
    },1700);
  };
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  $('runs').onchange=e=>{if(e.target.value!=='')selectTitle(book,+e.target.value);};
  $('leader').onclick=()=>{stop();pinned=false;changeDay(index);};
  $('search').oninput=()=>{stop();search();};
  $('another').onclick=question;
  $('jump').onclick=()=>{
    stop();
    $('guess').scrollIntoView({block:'start'});
    $('options').querySelector('button:enabled')?.focus({preventScroll:true});
  };
  loadBranch(true);
  $('lists').disabled=false;
  $('lists').setAttribute('aria-busy','false');
  $('loading').hidden=true;
}).catch(()=>{$('loading').hidden=true;$('lists').setAttribute('aria-busy','false');$('error').textContent='The library archive did not load. Open the original file below or refresh this page.';});
