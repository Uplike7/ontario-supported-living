import requests,sys
u=sys.argv[1]
s=requests.Session()
def call(op,who={},status=200,**kw):
 data={k:v for k,v in who.items() if k in ('id','key')}
 r=s.post(u+'/api/room',headers={'Origin':u},json={**data,**kw,'op':op},timeout=25)
 assert r.status_code==status,(op,r.status_code,r.text[:100] if not r.ok else 'unexpected success')
 return r.json()
h=call('create')
try:
 g=call('join',invite=h['invite'])
 call('read',{**g,'id':'invalid-room'},404)
 call('close',g,403)
 call('post',g,body='Test post')
 post=call('read',h)['posts'][0]['id']
 call('reply',h,post=post,body='Test reply')
 assert len(call('read',g)['posts'][0]['replies'])==1
 print('Shared posts and auth checks passed',flush=True)
 call('submit',g,name='Demo only',city='Ottawa',body='Test',plan='job',cents=0)
 o=call('read',h)['offers'][0]
 assert o['cents']==4900
 call('approve',g,403,offer=o['id'])
 call('simulate',g,403,offer=o['id'])
 call('approve',h,offer=o['id'])
 call('simulate',g,offer=o['id'])
 assert call('read',h)['offers'][0]['status']=='listed'
 print('Review, price, simulated checkout passed',flush=True)
finally:
 call('close',h);print('Test room deleted',flush=True)
