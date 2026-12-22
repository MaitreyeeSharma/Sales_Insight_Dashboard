const assert=require('node:assert/strict')
const analyze=require('./analysis.js')
const sample=[
  {
    "region": "East",
    "sales": [
      10000,
      12000
    ],
    "profit": [
      2000,
      1800
    ]
  },
  {
    "region": "West",
    "sales": [
      8000,
      9000
    ],
    "profit": [
      1200,
      1500
    ]
  }
]
assert.ok(analyze(sample).flat().includes('-600.00'))
assert.throws(()=>analyze([]))
assert.throws(()=>analyze([{}]))
assert.throws(()=>analyze(Array(501).fill(sample[0])))
assert.equal(analyze([{...sample[0],sales:[0,10]}])[0][2],'—')
