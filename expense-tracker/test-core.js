const assert = require('node:assert/strict');
const c = require('./core.js');
assert.equal(c.cents('12.34'),1234); assert.equal(c.cents('0.01'),1); assert.equal(c.cents('0'),null); assert.equal(c.cents('1.234'),null); assert.equal(c.cents('-1'),null);
assert.equal(c.validDate('2024-02-29'),true); assert.equal(c.validDate('2025-02-29'),false);
const data=c.fresh(); data.transactions=[{id:'1',type:'income',amount:10000,date:'2026-12-01',category:'Salary',description:''},{id:'2',type:'expense',amount:1234,date:'2026-12-02',category:'Food',description:'Lunch'},{id:'3',type:'expense',amount:999,date:'2026-11-02',category:'Food',description:''}];
assert.deepEqual(c.totals(data.transactions,'2026-12'),{income:10000,expense:1234,categories:{Food:1234}}); assert.equal(c.validate(data),true); data.transactions[1].amount=-1; assert.equal(c.validate(data),false); assert.equal(c.validate({}),false);
console.log('Core tests passed');
