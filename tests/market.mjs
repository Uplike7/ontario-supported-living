// Run with Node 24. Entirely local SQLite and fake Stripe responses.
import app from '../site/_worker.js'
import {DatabaseSync} from 'node:sqlite'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const db=new DatabaseSync(':memory:')
db.exec(readFileSync(new URL('../rooms.sql',import.meta.url),'utf8'))
const OSL={prepare:q=>({bind:(...args)=>({first:()=>db.prepare(q).get(...args),run:()=>({meta:db.prepare(q).run(...args)})})})}
const env={OSL,STRIPE_TEST_SECRET:'sk_test_fixture'}
const origin='https://example.invalid'
async function call(op,who={},args={},status=200){
 const body=JSON.stringify({op,id:who.id,key:who.key,...args})
 const req=new Request(origin+'/api/room',{method:'POST',headers:{Origin:origin,'Content-Type':'application/json','Content-Length':String(Buffer.byteLength(body))},body})
 const res=await app.fetch(req,env)
 const x=await res.json()
 assert.equal(res.status,status,op+' '+x.error)
 return x
}
let payment,amount,mode
globalThis.fetch=async(url,{body})=>{
 assert.ok(url.startsWith('https://api.stripe.com/v1/checkout/sessions'))
 if(body){
  mode=body.get('mode')
  assert.equal(body.get('line_items[0][price_data][unit_amount]'),'4900')
  assert.equal(body.get('line_items[0][price_data][recurring][interval]'),mode==='subscription'?'month':null)
  payment={id:'cs_test_mock',livemode:false,client_reference_id:body.get('client_reference_id'),currency:'cad',mode,url:'https://checkout.stripe.com/example'}
 }
 return Response.json({...payment,amount_total:amount,status:'complete',payment_status:'paid'})
}
const h=await call('create'),g=await call('join',{}, {invite:h.invite}),m=await call('join',{}, {invite:h.invite})
for(const plan of ['featured','job']){
 await call('submit',g,{name:'Example',body:'Test',city:'Toronto',plan,cents:0})
 const offer=(await call('read',h)).offers[0].id
 await call('approve',h,{offer})
 await call('simulate',g,{offer},403)
 await call('stripeStart',m,{offer},403)
 await call('stripeStart',g,{offer})
 assert.equal(mode,plan==='job'?'payment':'subscription')
 amount=1
 await call('stripeVerify',g,{offer},409)
 amount=4900
 await call('stripeVerify',g,{offer})
 await call('stripeVerify',g,{offer},403)
 await call('interest',m,{offer})
 await call('interest',m,{offer},400)
 await call('respond',h,{offer,member:2},403)
 assert.equal((await call('read',h)).offers[0].leads,undefined)
 await call('respond',g,{offer,member:2})
 assert.equal((await call('read',m)).offers[0].requested,'acknowledged')
 assert.equal((await call('read',m)).offers[0].testReceipt,undefined)
 await call('cancelRequest',m,{offer})
 assert.equal((await call('read',g)).offers[0].leads.length,0)
}
await call('close',h)
console.log('Mock Stripe, approvals and lead permissions passed')
