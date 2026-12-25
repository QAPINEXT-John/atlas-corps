import numpy as np,json,os
D='/home/claude/mh/makehuman/makehuman/data/'; TG=D+'targets/'
def base():
    V=[];U=[];F=[];g='';G=[]
    for l in open(D+'3dobjs/base.obj'):
        a=l.split()
        if not a: continue
        if a[0]=='v': V.append([float(x) for x in a[1:4]])
        elif a[0]=='vt': U.append([float(x) for x in a[1:3]])
        elif a[0]=='g': g=a[1]
        elif a[0]=='f':
            q=[[int(z) if z else 0 for z in x.split('/')] for x in a[1:]]; F.append(([z[0]-1 for z in q],[z[1]-1 for z in q])); G.append(g)
    return np.array(V),np.array(U),F,G
def tgt(V,f,w):
    p=TG+f+'.target'
    if not os.path.exists(p): print('ABSENT',f); return
    for l in open(p):
        if l[0]=='#' or not l.strip(): continue
        i,x,y,z=l.split(); V[int(i)]+=w*np.array([float(x),float(y),float(z)])
AGE=(('young',.78),('old',.22))   # adulte d'environ 40 ans
def adult(sex,mus,wei,extra=()):
    """mus/wei : {niveau: poids}"""
    V,U,F,G=base()
    for a,wa in AGE:
        for e in('caucasian','asian','african'): tgt(V,f'macrodetails/{e}-{sex}-{a}',wa/3)
        for m,wm in mus.items():
            for k,wk in wei.items():
                tgt(V,f'macrodetails/universal-{sex}-{a}-{m}muscle-{k}weight',wa*wm*wk)
                tgt(V,f'macrodetails/proportions/{sex}-{a}-{m}muscle-{k}weight-idealproportions',.35*wa*wm*wk)
    for f,w in extra: tgt(V,f,w)
    return V,U,F,G
