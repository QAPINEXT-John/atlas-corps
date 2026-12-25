"""rendu argile rapide : clay([(v,t),...],'x.png',cols,view)"""
import json,base64,numpy as np,http.server,threading
from playwright.sync_api import sync_playwright
def clay(L,out,cols=5,S=320,cam=(0,0,1),fov=20,h=.30,c=None):
    ms=[]
    for v,t in L:
        v=np.asarray(v,'<f4'); ms.append(dict(v=base64.b64encode(v.tobytes()).decode(),i=base64.b64encode(np.asarray(t,'<u4').tobytes()).decode()))
    c=[(0,0,0)]*len(L) if c is None else [list(map(float,x)) for x in c]
    html='<canvas id=v></canvas><script>'+open('/home/claude/atlas/www/vendor/three.min.js').read()+'</script><script>const D='+json.dumps(ms)+',C='+json.dumps(c)+f''';
const T=THREE,r=new T.WebGLRenderer({{canvas:v,antialias:true,preserveDrawingBuffer:true}});const S={S},co={cols},ro=Math.ceil(D.length/co);r.setSize(S*co,S*ro);r.setScissorTest(true);r.outputEncoding=T.sRGBEncoding;
const f=(s,A)=>{{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new A(u.buffer)}};
D.forEach((d,i)=>{{const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(f(d.v,Float32Array),3));g.setIndex(new T.BufferAttribute(f(d.i,Uint32Array),1));g.computeVertexNormals();const s=new T.Scene();s.background=new T.Color(0x333333);s.add(new T.Mesh(g,new T.MeshStandardMaterial({{color:0xc9a08c,roughness:.55,side:2}})));s.add(new T.HemisphereLight(0xffffff,0x554433,.55));const l=new T.DirectionalLight(0xffffff,.9);const c=new T.Vector3(...C[i]),q=new T.Vector3({cam[0]},{cam[1]},{cam[2]}).normalize(),k=new T.PerspectiveCamera({fov},1,.01,50);k.position.copy(c).addScaledVector(q,{h}/2/Math.tan({fov}*Math.PI/360));k.lookAt(c);l.position.copy(k.position).add(new T.Vector3(-.8,.9,.2));l.target.position.copy(c);s.add(l,l.target);const X=i%co,Y=ro-1-(i/co|0);r.setViewport(X*S,Y*S,S,S);r.setScissor(X*S,Y*S,S,S);r.render(s,k)}});window.ok=1</script>'''
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.set_content(html); g.wait_for_function('window.ok',timeout=120000)
        import base64 as B; open(out,'wb').write(B.b64decode(g.evaluate("document.getElementById('v').toDataURL('image/png')").split(',')[1])); b.close()
