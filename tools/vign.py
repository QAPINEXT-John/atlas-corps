import sys,http.server,threading
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='/home/claude/atlas/www',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8124),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
js=open('/home/claude/atlas/www/app.js').read().replace("\nrequestAnimationFrame(frame);","\nrequestAnimationFrame(frame);self.__a={parts,ctx,wait,frame,hit,pick,cam,ctl,r,sc};self.__o=k=>{names=false;openIn(k)};")
w,h=int(sys.argv[1]),int(sys.argv[2]); pre=sys.argv[3]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce',has_touch=w<900)
    g.on('console',lambda m:'GL Driver' in m.text or print(m.type,m.text[:300])); g.on('pageerror',lambda e:print('ERR',e))
    g.route('**/app.js',lambda r:r.fulfill(body=js,content_type='text/javascript'))
    if len(sys.argv)>5: g.add_init_script(sys.argv[5])
    g.goto('http://127.0.0.1:8124/index.html')
    g.add_style_tag(content='#app>*:not(canvas),header,footer,#lab,#top,#sheet,#load,#tip,#toast{opacity:0!important}')
    g.wait_for_function('self.__a&&__a.parts.length>100&&!__a.wait.length',timeout=120000); g.evaluate('STOP=true'); g.wait_for_timeout(500)
    for k in 'cq ce cr co cd cg cp cb cs'.split():
        g.evaluate("k=>__o(k)",k); g.wait_for_timeout(400); g.wait_for_function('!__a.wait.length',timeout=120000)
        g.evaluate("()=>{__a.frame(performance.now()+1e5)}"); g.screenshot(path=f'/home/claude/work/vg_{k}.png',timeout=90000)
    print('sw',g.evaluate('document.documentElement.scrollWidth')); b.close()
