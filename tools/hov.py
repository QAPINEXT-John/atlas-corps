import sys,http.server,threading
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/atlas/www',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8124),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
js=open('/home/claude/atlas/www/app.js').read().replace("\nrequestAnimationFrame(frame);","\nrequestAnimationFrame(frame);self.__a={parts,ctx,wait,frame,hit,pick,cam,ctl,r,sc};self.__m={ctx,sex:()=>sex,ray:skinRay,on:malOn,at:malAt,g:()=>mal,off:()=>{sheet();malOff()},find};")
w,h=int(sys.argv[1]),int(sys.argv[2]); pre=sys.argv[3]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce',has_touch=False)
    g.on('console',lambda m:'GL Driver' in m.text or print(m.type,m.text[:300])); g.on('pageerror',lambda e:print('ERR',e))
    g.route('**/app.js',lambda r:r.fulfill(body=js,content_type='text/javascript'))
    if len(sys.argv)>5: g.add_init_script(sys.argv[5])
    g.goto('http://127.0.0.1:8124/index.html')
    g.wait_for_function('self.__a&&__a.parts.length>100&&!__a.wait.length',timeout=120000); g.evaluate('STOP=true'); g.wait_for_timeout(500)
    for sx in ('#man','#woman'):
        g.locator(sx).click(); g.wait_for_timeout(300); g.wait_for_function('!__a.wait.length',timeout=180000); g.evaluate('__m.on()'); g.wait_for_timeout(300); g.wait_for_function('!__a.wait.length',timeout=180000); g.evaluate('__a.frame(performance.now()+1e5)')
        print(sx,g.evaluate('''()=>{const o=__m.ctx['sk'+__m.sex()][1],T=THREE,rc=new T.Raycaster();let n=0,h=0,d=0,mx=0,ta=0,tb=0;o.updateMatrixWorld();for(let i=0;i<260;i++){const x=innerWidth*(.33+.36*((i*.618)%1)),y=innerHeight*(.1+.8*((i*.381)%1));rc.setFromCamera(new T.Vector2(x/innerWidth*2-1,1-y/innerHeight*2),__a.cam);let t=performance.now();const A=rc.intersectObject(o)[0];ta+=performance.now()-t;t=performance.now();const B=__m.ray(rc.ray);tb+=performance.now()-t;n++;if(!A!==!B)d++;else if(A){h++;mx=Math.max(mx,A.point.distanceTo(B.point))}}return{rayons:n,touches:h,desaccords:d,ecart_max:mx,ms_avant:ta/n,ms_apres:tb/n}}'''))
        for i,(x,y) in enumerate(((700,250),(735,180),(840,420),(700,560),(735,460),(400,300))):
            g.mouse.move(x,y); g.evaluate('__a.frame(performance.now()+1e5)'); g.screenshot(path=f'/home/claude/work/h{sx[1]}{i}.png',timeout=90000)
    b.close()
