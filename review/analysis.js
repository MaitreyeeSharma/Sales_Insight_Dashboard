function check(ok,message='Check the field names, types and values against the example.'){
 if(!ok)throw new Error(message)
}
const valid=(...values)=>values.every(v=>typeof v==='string'&&v.trim())
const num=Number.isFinite
const key=s=>s.trim().toLowerCase()
const pct=(a,b)=>b?(100*a/b).toFixed(1)+'%':'—'

function analyze(rows){
 check(Array.isArray(rows)&&rows.length>0&&rows.length<=500&&rows.every(r=>r&&typeof r==='object'&&!Array.isArray(r)),'Supply 1–500 JSON records.')
 return rows.map(({region,sales,profit})=>{
 check(valid(region)&&[sales,profit].every(a=>Array.isArray(a)&&a.length===2&&a.every(num)))
 const change=profit[1]-profit[0], volume=(sales[1]-sales[0])*profit[0]/sales[0]
 return [region,change.toFixed(2),sales[0]?volume.toFixed(2):'—',sales[0]?(change-volume).toFixed(2):'—']
})
}
if(typeof module!=='undefined')module.exports=analyze
