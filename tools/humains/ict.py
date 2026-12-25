import numpy as np,os,pickle
I='/home/claude/dl/ict/FaceXModel/'
def rd(f):
    V=[];F=[]
    for l in open(I+f):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f '): F.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
    return np.array(V),F
if os.path.exists('ict.pkl'): M,F,ID=pickle.load(open('ict.pkl','rb'))
else:
    M,F=rd('generic_neutral_mesh.obj'); ID=np.stack([rd(f'identity{i:03d}.obj')[0]-M for i in range(100)]).astype('f4'); pickle.dump((M,F,ID),open('ict.pkl','wb'))
def tri(n): return np.array([[f[0],f[a],f[a+1]] for f in F[:n] for a in range(1,len(f)-1)])
