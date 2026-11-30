import test from 'node:test';
import assert from 'node:assert/strict';
import {comparison} from '../web/provincial-library-statistics/compare.mjs';
test('peer metrics keep the same province, year and period and distinguish a zero from missing values',()=>{
  const rows=[['A','X','2024','Visits',0,'Typical week',10,0],['B','X','2024','Visits',5,'Annual','',''],['B','X','2023','Visits',50,'Typical week',10,5],['B','Y','2024','Visits',60,'Typical week',10,6]];
  const report=comparison(rows,'X','2024','A','B');
  assert.deepEqual(report.body,[['Visits','Annual','—','—','5','—'],['Visits','Typical week','0','0.000','—','—']]);
});
