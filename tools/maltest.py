import sys,http.server,threading
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/atlas/www',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8124),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
js=open('/home/claude/atlas/www/app.js').read().replace("\nrequestAnimationFrame(frame);","\nrequestAnimationFrame(frame);self.__a={parts,ctx,wait,frame,hit,pick,cam,ctl,r,sc};self.__m={on:malOn,at:malAt,g:()=>mal,off:()=>{sheet();malOff()},find};")
w,h=int(sys.argv[1]),int(sys.argv[2]); pre=sys.argv[3]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce',has_touch=w<900)
    g.on('console',lambda m:'GL Driver' in m.text or print(m.type,m.text[:300])); g.on('pageerror',lambda e:print('ERR',e))
    g.route('**/app.js',lambda r:r.fulfill(body=js,content_type='text/javascript'))
    if len(sys.argv)>5: g.add_init_script(sys.argv[5])
    g.goto('http://127.0.0.1:8124/index.html')
    g.wait_for_function('self.__a&&__a.parts.length>100&&!__a.wait.length',timeout=120000); g.evaluate('STOP=true'); g.wait_for_timeout(500)
    PT={'front':(0,1.62,1),'machoire G':(.055,1.53,.5),'cou':(.03,1.45,1),'epaule G':(.19,1.38,1),'poitrine':(.05,1.28,1),'ventre droit bas':(-.07,1.0,1),'ventre haut':(0,1.13,1),'bas ventre':(0,.9,1),'lombaires':(.04,1.07,-1),'fesse':(.08,.88,-1),'cuisse':(.1,.7,1),'genou':(.09,.46,1),'mollet':(.1,.32,-1),'cheville':(.1,.08,1)}
    for sx in ('#man','#woman'):
        g.locator(sx).click(); g.wait_for_timeout(300); g.wait_for_function('!__a.wait.length',timeout=180000)
        W=g.evaluate("()=>{const q=__m.find('Os du carpe')||__m.find('Os du poignet');const a=q&&q.m.geometry.attributes.position;if(!a)return null;let x=0,y=0,z=0,n=0;for(let i=0;i<a.count;i++)if(a.getX(i)>0){x+=a.getX(i);y+=a.getY(i);z+=a.getZ(i);n++}return [x/n,y/n,1]}"); P=dict(PT); 
        if W: P['poignet G']=W
        for k,(x,y,z) in P.items():
            r=g.evaluate("async v=>{__m.on();__a.cam.position.set(v[0],v[1],v[2]*3);__a.ctl.target.set(v[0],v[1],0);__a.cam.lookAt(v[0],v[1],0);__a.cam.updateMatrixWorld();const t=performance.now();await __m.at(innerWidth/2,innerHeight/2);const m=__m.g();const r=m&&m.l?{z:m.z,p:m.p.toArray().map(x=>+x.toFixed(3)),ms:Math.round(performance.now()-t),l:m.l.map(c=>c[0]+': '+c[1].map(p=>p.n).join(', '))}:'rate';__m.off();return r}",[x,y,z])
            print('==',sx,k,r['z'],r['p'],r['ms'],'ms') if r!='rate' else print('==',sx,k,'RATE')
            if r!='rate': [print('   ',l) for l in r['l']]
    b.close()
