import test from 'node:test'
import assert from 'node:assert/strict'
import {change,compare,notes,csv} from '../web/toronto-branches/model.mjs'

const rows=[[2012,100,200],[2013,200,250],[2014,180,300],[2016,200,400],[2017,null,90],[2018,140,90]]

test('Use only adjacent years and preserve missing and zero values',()=>{
  assert.match(compare(rows,2013).summary,/both rose/)
  assert.match(compare(rows,2014).summary,/fell while borrowing rose/)
  assert.match(compare(rows,2016).summary,/No previous year/)
  assert.match(compare(rows,2017).summary,/No visit count for 2017. Borrowing fell./)
  assert.equal(compare(rows,2018).views[0],null)
  assert.deepEqual(change(10,0),{difference:10,percent:null})
  assert.deepEqual(change(0,10),{difference:-10,percent:-100})
})

test('Attach notes only to the relevant years and codes. Preserve CSV precision and blanks.',()=>{
  const ctx={city:{2017:['Limits','https://tpl.ca/']},branches:[['AW',2016,2017,'Closed']]}
  assert.equal(notes(ctx,'AW',rows[4]).length,2)
  assert.equal(notes(ctx,'AW',rows[5]).length,0)
  assert.equal(notes(ctx,'ZZ',rows[4]).length,1)
  const file=csv({name:'=formula',rows:[rows[4],[2024,151483.5271,920]]},'AW',ctx)
  assert.match(file,/"'=formula","2017","","90"/)
  assert.match(file,/"151483.5271"/)
})
