export const gap=(a,b)=>Math.round((Date.parse(b)-Date.parse(a))/86400000);
export const nearest=(days,stamp)=>{
  const i=days.findIndex(d=>d[0]>=stamp);
  return i<0?days.length-1:i;
};
export function indexBranch(days){
  const runs=new Map();
  days.forEach(([stamp,name,books],i)=>{
    for(const [id,holds,row] of books){
      if(!runs.has(id)) runs.set(id,[]);
      runs.get(id).push({i,stamp,holds,row});
    }
  });
  return runs;
}
export function positions(books){
  return books.map(([id,n])=>[id,n,1+books.findIndex(b=>b[1]===n)]);
}
export function challenge(runs,titles,random=Math.random){
  const all=[...runs.keys()].filter(id=>titles[id]).sort((a,b)=>runs.get(b).length-runs.get(a).length);
  const sample=ids=>ids[Math.floor(random()*ids.length)];
  const front=all.slice(0,Math.max(2,Math.ceil(all.length*.1)));
  const a=sample(front);
  const b=sample(all.filter(id=>runs.get(id).length!==runs.get(a).length));
  if(b===undefined)return [];
  return random()<.5?[a,b]:[b,a];
}
export function matching(query,titles,runs){
  const norm=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').trim();
  const term=norm(query);
  return [...runs.keys()].filter(id=>norm(titles[id]).includes(term)).sort((a,b)=>runs.get(b).length-runs.get(a).length);
}
