import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {challenge,gap,matching,indexBranch,nearest,positions} from '../web/edmonton-holds/model.mjs';
const {branches,titles}=JSON.parse(readFileSync(new URL('../web/edmonton-holds/index.json',import.meta.url)));
const days=branches.EPLRIV;
const runs=indexBranch(days);

test('retain sparse snapshots and shared ranks',()=>{
  assert.equal(days.length,235);
  const i=nearest(days,'2019-04-05');
  assert.equal(days[i][0],'2019-04-05');
  assert.equal(gap(days[i][0],days[i+1][0]),304);
  assert.deepEqual(positions(days[i][2]).map(row=>row[2]),[1,2,3,4,5,5,5,8,9,10]);
  const book=days[i][2][0][0];
  assert.equal(titles[book],'Becoming / Michelle Obama');
  assert.deepEqual(runs.get(book),[{i,stamp:'2019-04-05',holds:727,row:35377}]);
  assert.equal(runs.get(matching('Girl on the train',titles,runs)[0]).length,74);
});
test('quiz always has a unique answer, never a missing title',()=>{
  for(const days of Object.values(branches)){
    const branch=indexBranch(days);
    for(const frac of [0,.2,.6,.99]){
      const [a,b]=challenge(branch,titles,()=>frac);
      assert.ok(titles[a]&&titles[b]);
      assert.notEqual(branch.get(a).length,branch.get(b).length);
    }
  }
});
