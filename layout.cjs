// Synthetic reference only. Run standalone or pass a replay via stdin using --pipe.
'use strict';
const assert=require('node:assert/strict');
const fixture={version:1,trials:[3,7,3,7].map((day,i)=>{
 const pair=[{id:'A',rev:2,day},{id:'B',rev:2,day:6}];
 return i<2?pair:pair.reverse();
})};
const input=process.argv.includes('--pipe')?JSON.parse(require('node:fs').readFileSync(0,'utf8')):fixture;
assert.deepEqual(input,fixture);
for(const scale of [24,48])for(const rows of input.trials){
 const positions=new Map(rows.map(row=>[row.id,row.day*scale]));
 const edge={from:positions.get('A')+5,to:positions.get('B')-5};
 assert.equal(edge.to,6*scale-5);
 assert.equal(edge.from,(rows.find(row=>row.id==='A').day*scale)+5);
 assert.equal(edge.from>edge.to,rows.some(row=>row.day>6));
}
console.log('PASS 8 synthetic coordinate checks. No editor or file-format claims.');
