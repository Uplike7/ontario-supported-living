// Same-origin preview API. All content is scoped to a temporary test room.
const plans={basic:0,featured:4900,job:4900}
const send=(data,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'}})
const random=()=>crypto.randomUUID()
const hash=async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))),n=>n.toString(16).padStart(2,'0')).join('')
function check(ok,message='Invalid request',status=400){if(!ok)throw {message,status}}
function field(s,max){check(typeof s==='string'&&s.trim()&&s.length<=max,'Check the required fields and length.');return s.trim()}
async function stripeCall(secret,path,form,token){
 const headers={Authorization:'Bearer '+secret}
 if(token)headers['Idempotency-Key']=token
 const res=await fetch('https://api.stripe.com/v1/checkout/sessions'+path,{method:form?'POST':'GET',headers,body:form,signal:AbortSignal.timeout(10000)})
 check(res.ok,'Stripe test request failed. Retry later.',502)
 const obj=await res.json()
 check(obj.livemode===false&&obj.id?.startsWith('cs_test_'),'Invalid test session.',502)
 return obj
}
async function api(req,db,url,secret){
 const stripe=typeof secret==='string'&&/^(sk|rk)_test_/.test(secret)

 check(req.method==='POST'&&req.headers.get('Origin')===url.origin&&req.headers.get('Content-Type')==='application/json','Use the community preview.',403)
 check(db,'Room storage unavailable',503)
 check(Number(req.headers.get('Content-Length')||99999)<=8192)
 const a=await req.json().catch(()=>null);check(a&&typeof a.op==='string')
 const now=Date.now(),key=random(),identity=await hash(key)
 const sql=(q,...args)=>db.prepare(q).bind(...args)
 if(a.op==='create'){
  const id=random(),invite=random(),expiry=now+86400000
  await sql('DELETE FROM rooms WHERE expiry<=?',now).run()
  const result=await sql('INSERT INTO rooms SELECT ?,?,?,0,? WHERE (SELECT count(*) FROM rooms)<100',id,await hash(invite),expiry,JSON.stringify({members:[identity],posts:[],offers:[],reports:[]})).run()
  check(result.meta.changes,'Preview at capacity. Try later.',429)
  return send({id,key,invite})
 }
 const join=a.op==='join'
 const row=join?await sql('SELECT * FROM rooms WHERE invite=? AND expiry>?',await hash(field(a.invite,50)),now).first():await sql('SELECT * FROM rooms WHERE id=? AND expiry>?',field(a.id,50),now).first()
 check(row,'Room or invite expired. Start again.',404)
 const r=JSON.parse(row.data)
 const me=join?r.members.length:r.members.indexOf(await hash(field(a.key,50)))
 check(me>=0,'Session unavailable.',403)
 const host=me===0
 r.names??={};r.news??={};r.saved??={}
 const notify=(id,body)=>{if(id!==me)r.news[id]=[{body,time:now},...(r.news[id]||[])].slice(0,16)}
 const post=r.posts.find(p=>p.id===a.post)
 const offer=r.offers.find(o=>o.id===a.offer)
 let response={}
 switch(a.op){
 case 'join':
  check(me<12,'Room is full.');r.members.push(identity);response={id:row.id,key};break
 case 'profile':
  check(typeof a.name==='string'&&/^[a-zA-Z0-9 -]{2,22}$/.test(a.name.trim()),'Use 2–22 letters, numbers, spaces or hyphens.')
  r.names[me]=a.name.trim();break
 case 'clear':
  r.news[me]=[];break
 case 'save':
  check(post);r.saved[me]??=[];r.saved[me]=r.saved[me].includes(post.id)?r.saved[me].filter(x=>x!==post.id):r.saved[me].concat(post.id);break
 case 'interest':
  check(offer&&offer.author!==me&&offer.status==='listed','Only other members can request a listed service.',403)
  offer.leads??=[]
  check(!offer.leads.some(l=>l.member===me),'Already requested.')
  offer.leads.push({member:me,status:'new'})
  notify(offer.author,'New request for '+offer.name);break
 case 'respond':
  check(offer&&offer.author===me&&offer.status==='listed','Listing owner only.',403)
  {const lead=offer.leads?.find(l=>l.member===a.member);check(lead&&lead.status==='new')
  lead.status='acknowledged';notify(lead.member,'Request acknowledged for '+offer.name)}break
 case 'cancelRequest':
  check(offer&&offer.status==='listed');offer.leads=(offer.leads||[]).filter(l=>l.member!==me);break
 case 'read':
  return send({me,stripe,names:r.names,news:r.news[me]||[],saved:r.saved[me]||[],version:row.version,expiry:row.expiry,count:r.members.length,plans,posts:r.posts.map(({votes,...p})=>({...p,total:votes.length,voted:votes.includes(me)})),offers:r.offers.filter(o=>host||o.author===me||o.status==='listed').map(({leads=[],testReceipt,checkout,...o})=>({...o,
   ...(o.author===me||host?{testReceipt}:{}),
   ...(o.author===me?{leads,canVerify:!!checkout}:{}),
   ...(host?{leadCount:leads.length,handled:leads.filter(l=>l.status==='acknowledged').length}:{}),
   requested:leads.find(l=>l.member===me)?.status})),reports:host?r.reports:[]})
 case 'invite':
  check(host,'Host only',403);response.invite=random();row.invite=await hash(response.invite);break
 case 'close':
  check(host,'Host only',403);await sql('DELETE FROM rooms WHERE id=?',row.id).run();return send({closed:true})
 case 'post':
  check(r.posts.length<40,'Room post limit reached.');r.posts.unshift({id:random(),author:me,body:field(a.body,600),time:now,votes:[],replies:[]});break
 case 'reply':
  check(post&&post.replies.length<20);post.replies.push({id:random(),author:me,body:field(a.body,300)});notify(post.author,'New reply on your discussion');break
 case 'vote':
  check(post);post.votes=post.votes.includes(me)?post.votes.filter(x=>x!==me):post.votes.concat(me);break
 case 'report':
  check(post);if(!r.reports.includes(post.id))r.reports.push(post.id);break
 case 'remove':
  check(post)
  if(a.reply){const c=post.replies.find(x=>x.id===a.reply);check(c&&(host||c.author===me),'Author or host only',403);post.replies=post.replies.filter(x=>x!==c)}
  else{check(host||post.author===me,'Author or host only',403);r.posts=r.posts.filter(p=>p!==post)}
  r.reports=r.reports.filter(x=>x!==post.id);break
 case 'dismiss':
  check(host,'Host only',403);r.reports=r.reports.filter(x=>x!==a.post);break
 case 'submit':
  check(typeof a.plan==='string'&&Object.hasOwn(plans,a.plan));check(r.offers.length<32&&!r.offers.some(o=>o.author===me&&o.plan===a.plan),'One submission per plan. Withdraw the previous listing first.')
  r.offers.unshift({id:random(),author:me,name:field(a.name,65),city:field(a.city,40),body:field(a.body,280),plan:a.plan,cents:plans[a.plan],status:'pending'});notify(0,'New listing to review');break
 case 'withdraw':
  check(offer&&offer.author===me,'Author only',403);r.offers=r.offers.filter(o=>o!==offer);break
 case 'approve':case 'reject':
  check(host&&offer,'Host only',403);check(offer.status==='pending'||a.op==='reject')
  offer.status=a.op==='reject'?'declined':offer.cents?'checkout':'listed';notify(offer.author,offer.name+' · '+offer.status);break
 case 'stripeStart':case 'stripeVerify':{
  check(stripe,'Stripe test mode is not configured.',503)
  check(offer&&offer.author===me&&offer.status==='checkout'&&offer.cents===plans[offer.plan]&&offer.cents>0,'Approved listing required.',403)
  const mode=offer.plan==='featured'?'subscription':'payment'
  if(a.op==='stripeStart'){
   const back=url.origin+'/room'
   const params=new URLSearchParams({mode,client_reference_id:offer.id,success_url:back+'?verify='+offer.id,cancel_url:back+'?cancel=1',
    'line_items[0][price_data][currency]':'cad','line_items[0][price_data][unit_amount]':String(offer.cents),
    'line_items[0][price_data][product_data][name]':mode==='subscription'?'Test featured placement':'Test job post','line_items[0][quantity]':'1'})
   if(mode==='subscription')params.set('line_items[0][price_data][recurring][interval]','month')
   const x=await stripeCall(secret,'',params,'osl-'+offer.id)
   check(x.url&&new URL(x.url).origin==='https://checkout.stripe.com','Invalid test checkout.',502)
   offer.checkout=x.id;response.url=x.url
  }else{
   check(offer.checkout,'Start checkout first.')
   const x=await stripeCall(secret,'/'+encodeURIComponent(offer.checkout))
   check(x.id===offer.checkout&&x.status==='complete'&&x.payment_status==='paid'&&x.currency==='cad'&&x.amount_total===offer.cents&&x.client_reference_id===offer.id&&x.mode===mode,'Test payment not verified.',409)
   offer.status='listed';offer.testReceipt='Stripe test '+random()
  }
  break
 }
 case 'simulate':
  check(!stripe,'Use Stripe test checkout.',403)
  check(offer&&offer.author===me&&offer.status==='checkout','Approval required',403);offer.status='listed';offer.testReceipt=random();break
 default:check(false)
 }
 const data=JSON.stringify(r);check(data.length<=120000,'Room full. Remove old content first.')
 const changed=await sql('UPDATE rooms SET data=?,invite=?,version=version+1 WHERE id=? AND version=?',data,row.invite,row.id,row.version).run()
 check(changed.meta.changes,'Room updated elsewhere. Refresh and retry.',409)
 return send(response)
}
export default {async fetch(req,env){
 const url=new URL(req.url)
 if(url.pathname!=='/api/room')return env.ASSETS.fetch(req)
 try{return await api(req,env.OSL,url,env.STRIPE_TEST_SECRET)}catch(e){return send({error:e.status?e.message:'Preview temporarily unavailable.'},e.status||503)}
}}
