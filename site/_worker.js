// Same-origin preview API. All content is scoped to a temporary test room.
const plans={basic:0,featured:4900,job:4900}
const send=(data,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'}})
const random=()=>crypto.randomUUID()
const hash=async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))),n=>n.toString(16).padStart(2,'0')).join('')
function check(ok,message='Invalid request',status=400){if(!ok)throw {message,status}}
function field(s,max){check(typeof s==='string'&&s.trim()&&s.length<=max,'Check the required fields and length.');return s.trim()}
async function api(req,db,url){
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
 const post=r.posts.find(p=>p.id===a.post)
 const offer=r.offers.find(o=>o.id===a.offer)
 let response={}
 switch(a.op){
 case 'join':
  check(me<12,'Room is full.');r.members.push(identity);response={id:row.id,key};break
 case 'read':
  return send({me,expiry:row.expiry,count:r.members.length,plans,posts:r.posts.map(({votes,...p})=>({...p,total:votes.length,voted:votes.includes(me)})),offers:r.offers.filter(o=>host||o.author===me||o.status==='listed'),reports:host?r.reports:[]})
 case 'invite':
  check(host,'Host only',403);response.invite=random();row.invite=await hash(response.invite);break
 case 'close':
  check(host,'Host only',403);await sql('DELETE FROM rooms WHERE id=?',row.id).run();return send({closed:true})
 case 'post':
  check(r.posts.length<40,'Room post limit reached.');r.posts.unshift({id:random(),author:me,body:field(a.body,600),time:now,votes:[],replies:[]});break
 case 'reply':
  check(post&&post.replies.length<20);post.replies.push({id:random(),author:me,body:field(a.body,300)});break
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
  r.offers.unshift({id:random(),author:me,name:field(a.name,65),city:field(a.city,40),body:field(a.body,280),plan:a.plan,cents:plans[a.plan],status:'pending'});break
 case 'withdraw':
  check(offer&&offer.author===me,'Author only',403);r.offers=r.offers.filter(o=>o!==offer);break
 case 'approve':case 'reject':
  check(host&&offer,'Host only',403);check(offer.status==='pending'||a.op==='reject')
  offer.status=a.op==='reject'?'declined':offer.cents?'checkout':'listed';break
 case 'simulate':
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
 try{return await api(req,env.OSL,url)}catch(e){return send({error:e.status?e.message:'Preview temporarily unavailable.'},e.status||503)}
}}
