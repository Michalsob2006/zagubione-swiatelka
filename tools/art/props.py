"""Budynki, drzewa i rekwizyty. Punkt zaczepienia każdego sprite'a: środek dolnej krawędzi."""
from pix import *
OUT='#2a2038'
SNOW=['#8296cd','#a9bbe2','#ccd9f1','#e9f0fb','#ffffff']
WOOD=['#4a2f33','#6b4338','#8c5a40','#ab754e','#c99566']
DWOOD=['#33232f','#4a3036','#644039','#805645','#9c7050']
STONE=['#4a4a68','#676886','#8587a4','#a6a9c2','#c6cadc']
BULB=['#ff5a5a','#ffd35a','#6fe08a','#6fb8ff','#ff9ad0']
GREEN=['#17343f','#20494a','#2f6353','#46805c','#6a9f68']
def grid(c): return np.mgrid[0:c.h,0:c.w]

def planks(c,m,cols,ph=6,seed=1,vert=False):
    y,x=grid(c); 
    if vert: x,y=y,x
    r=rng(seed); row=(y//ph); jit=r.rand(200)*.28
    n=noise2(c.w,c.h,3,seed) if not vert else noise2(c.w,c.h,3,seed)
    v=.45+jit[row%200]+(n-.5)*.18
    v=np.where(y%ph==0,v+.2,v); v=np.where(y%ph==ph-1,.02,v)
    seam=((x+(row*37)%53)%53==0)&(y%ph!=0); v=np.where(seam,.05,v)
    g=(noise2(c.w,c.h,1.6,seed+5)>.8)&(y%ph==ph//2); v=np.where(g,v-.2,v)
    c.a[m]=ramp_map(np.clip(v,0,1),cols,.05)[m]; c.e[m]=0
def plaster(c,m,cols,seed=1):
    y,x=grid(c); n=fbm(c.w,c.h,14,seed); v=.55+(n-.5)*.7
    c.a[m]=ramp_map(v,cols,.2)[m]; c.e[m]=0
def beam(c,x0,y0,x1,y1,wd=4,cols=DWOOD):
    m=c.m_line(x0,y0,x1,y1,wd) if (x0!=x1 and y0!=y1) else c.m_rect(min(x0,x1)-(wd//2 if x0==x1 else 0),min(y0,y1)-(wd//2 if y0==y1 else 0),abs(x1-x0) if x0!=x1 else wd,abs(y1-y0) if y0!=y1 else wd)
    c.fill(m,cols[2]); c.fill(m&~np.roll(m,1,0)&~(np.roll(m,1,1)&False),cols[3]); c.fill(m&~np.roll(m,-1,0),cols[0]); c.fill(m&~np.roll(m,-1,1),cols[1])
def stones(c,m,cols=STONE,cell=7,seed=2,gap='#3a3a58',flat=.75):
    """kamienie z diagramu Woronoja"""
    y,x=grid(c); r=rng(seed); pts=[]
    ch=cell*flat
    for j in range(int(c.h/ch)+2):
        for i in range(int(c.w/cell)+2):
            pts.append(((i+(j%2)*.5)*cell+r.uniform(-1.3,1.3),j*ch+r.uniform(-1,1)))
    d1=np.full((c.h,c.w),1e9); d2=d1.copy(); idx=np.zeros((c.h,c.w),int)
    for k,(px,py) in enumerate(pts):
        x0,x1=max(0,int(px-cell*2)),min(c.w,int(px+cell*2)+1); y0,y1=max(0,int(py-cell*2)),min(c.h,int(py+cell*2)+1)
        if x1<=x0 or y1<=y0: continue
        d=np.hypot(x[y0:y1,x0:x1]-px,(y[y0:y1,x0:x1]-py)/flat)
        a,b=d1[y0:y1,x0:x1],d2[y0:y1,x0:x1]
        n=d<a; b[:]=np.where(n,a,np.minimum(b,d)); idx[y0:y1,x0:x1][n]=k; a[:]=np.minimum(a,d)
    e=d2-d1; tone=r.rand(len(pts))*.35
    P=np.array(pts); dy=(y-P[idx,1])/ch; dx=(x-P[idx,0])/cell
    v=.5+tone[idx]-.18-dy*.45-dx*.25
    c.a[m]=ramp_map(np.clip(v,0,1),cols,.05)[m]; c.e[m]=0
    c.fill(m&(e<1.15),gap); return e,idx
def shade_snow(c,m,seed=1,cols=SNOW,base=.86):
    """śnieżna czapa: jasna góra, niebieski cień przy dolnej krawędzi"""
    y,x=grid(c); d=np.zeros((c.h,c.w)); cur=m.copy()
    for i in range(6):
        d+=cur; cur=cur&np.roll(cur,-1,0)&np.roll(cur,-1,1) if i%2 else cur&np.roll(cur,-1,0)
    n=fbm(c.w,c.h,9,seed)
    v=np.select([d<=1,d<=2,d<=4],[.08,.32,.55],base)+(n-.5)*.35
    c.a[m]=ramp_map(np.clip(v,0,1),cols,.15)[m]; c.e[m]=0
def shingles(c,m,cols,seed=1,ph=5,pw=6):
    y,x=grid(c); row=y//ph; xo=x+(row%2)*(pw//2); col=xo//pw; r=rng(seed); t=r.rand(97,97)*.35
    v=.35+t[row%97,col%97]; v=np.where(y%ph==0,.05,v); v=np.where(y%ph==1,v+.18,v); v=np.where(xo%pw==0,v-.25,v)
    v=np.where((y%ph==0)&((xo%pw==0)|(xo%pw==pw-1)),.0,v)
    c.a[m]=ramp_map(np.clip(v,0,1),cols,.05)[m]; c.e[m]=0

def window(c,x,y,w=15,h=16,frame=WOOD,glow=('#ffcf70','#ffe7a6','#f3a14a','#d9763a'),cross=True,sill=True,curt=None,seed=0,shut=None):
    if shut:
        for sx in(x-6,x+w+1):
            c.rect(sx,y-1,5,h+2,shut[1]); c.rect(sx,y-1,1,h+2,shut[2]); 
            for yy in range(y+1,y+h,3): c.rect(sx+1,yy,3,1,shut[0])
            c.rect(sx+4,y-1,1,h+2,shut[0])
    c.rect(x-1,y-1,w+2,h+2,frame[1]); c.rect(x-1,y-1,w+2,1,frame[4]); c.rect(x-1,y-1,1,h+2,frame[3])
    m=c.m_rect(x,y,w,h); yy,xx=grid(c)
    v=.95-(yy-y)/h*.55-abs(xx-(x+w*.45))/w*.5
    im=ramp_map(np.clip(v,0,1),[glow[3],glow[2],glow[0],glow[1]],.4); c.a[m]=im[m]; c.e[m]=im[m]
    if curt:
        for k in range(h-4):
            t=max(1,int((w*.32)*(1-(k/(h))**1.5)))
            for i in range(t):
                col=curt if (i+k//5)%3 else mix(curt,'#ffffff',.25)
                c.px(x+i,y+k,col,e=False); c.px(x+w-1-i,y+k,col)
        # zasłona lekko prześwieca
        a=c.m_rect(x,y,w,h-4)&(c.e[...,3]==0); c.e[a]=np.concatenate([(c.a[a][:,:3]*.72).astype(np.uint8),np.full((a.sum(),1),255,np.uint8)],1)
    if cross:
        c.rect(x+w//2,y,1,h,frame[1]); c.rect(x,y+h//2-1,w,1,frame[1])
    if sill:
        c.rect(x-2,y+h+1,w+4,2,frame[2]); c.rect(x-2,y+h+2,w+4,1,frame[0]); c.rect(x-2,y+h,w+4,1,SNOW[4]); c.rect(x-1,y+h-1,w//2,1,SNOW[4]); c.px(x+w-1,y+h-1,SNOW[3])
    c.rect(x,y,w//2-1,1,'#fff6d6',e=True) if not curt else None
    c.meta.setdefault('lights',[]).append((x+w/2,y+h/2+4,'win'))

def wreath(c,cx,cy,r=5):
    y,x=grid(c); d=np.hypot(x-cx,y-cy); m=(d<=r)&(d>=r-2.6)
    n=noise2(c.w,c.h,1.4,int(cx*3+cy)); c.a[m]=ramp_map(.45+n*.55-(y-cy)/r*.2,GREEN[1:])[m]; c.e[m]=0
    for a in range(5):
        t=a*1.257+.5; c.px(cx+np.cos(t)*(r-1.2),cy+np.sin(t)*(r-1.2),'#e0454e')
    c.art(['r.r','rRr','r.r'],{'r':'#e0454e','R':'#ff8a80'},int(cx)-1,int(cy+r)-1)
def door(c,x,y,w=19,h=30,cols=('#5c2436','#8a3040','#b0464c','#d06a5c'),arch=True,wr=True):
    fr=DWOOD
    if arch: c.fill(c.m_rect(x-2,y+5,w+4,h-5)|c.m_ell(x+w/2-.5,y+6,w/2+1.5,8),fr[2]); 
    else: c.rect(x-2,y-2,w+4,h+2,fr[2])
    m=(c.m_rect(x,y+6,w,h-6)|c.m_ell(x+w/2-.5,y+7,w/2-.5,7)) if arch else c.m_rect(x,y,w,h)
    planks(c,m,cols,5,3,True)
    c.rect(x,y+h-3,w,1,cols[0]); c.rect(x+1,y+9,w-2,1,'#3a2a3a'); c.rect(x+1,y+h-7,w-2,1,'#3a2a3a')
    c.rect(x+w-4,y+h//2+3,2,2,'#ffd76a'); c.px(x+w-3,y+h//2+4,'#b87a34')
    if wr: wreath(c,x+w//2,y+13,5)
    c.rect(x-3,y+h,w+6,2,STONE[3]); c.rect(x-3,y+h+1,w+6,1,STONE[1]); c.rect(x-3,y+h,4,1,SNOW[4]); c.rect(x+w,y+h,3,1,SNOW[3])
def walllamp(c,x,y):
    c.rect(x-1,y-3,3,1,'#3a3350'); c.rect(x-1,y+4,3,1,'#3a3350'); c.rect(x-1,y-2,3,6,'#ffd76a',e=True); c.px(x,y,'#fff8d8',e=True); c.px(x,y+1,'#fff8d8',e=True); c.px(x,y-4,'#3a3350'); c.px(x-1,y-4,SNOW[4]); c.px(x+1,y-4,SNOW[4])
    c.meta.setdefault('lights',[]).append((x,y,'lamp'))
def icicles(c,x0,x1,y,seed=1):
    r=rng(seed); x=x0
    while x<x1:
        L=r.choice([0,0,1,2,2,3,4,5]); 
        for i in range(L): c.px(x,y+i,'#d5e8ff' if i<L-1 else '#ffffff'); 
        if L>3: c.px(x+1,y,'#a9c8f0'); c.px(x+1,y+1,'#a9c8f0')
        x+=r.randint(2,5)
def garl(c,x0,y0,x1,y1,sag=4,step=5,leaf=True,off=0):
    """zwis girlandy; żarówki trafiają do meta i świecą w grze"""
    n=max(abs(int(x1-x0)),1); pts=[]
    for i in range(n+1):
        t=i/n; pts.append((x0+(x1-x0)*t,y0+(y1-y0)*t+4*sag*t*(1-t)))
    for i,(x,y) in enumerate(pts):
        if leaf:
            c.px(x,y,GREEN[1+(i%3>0)]); c.px(x,y+1,GREEN[2 if i%2 else 3]); 
            if i%3==0: c.px(x,y-1,GREEN[3])
            if i%4==1: c.px(x,y+2,GREEN[1])
        else: c.px(x,y,'#2f2a48')
    for i in range(2,n,step):
        x,y=pts[i]; c.meta.setdefault('bulbs',[]).append((int(round(x)),int(round(y+2)),(i//step+off)%5)); c.px(x,y+2,mix(BULB[(i//step+off)%5],'#2a2038',.55))

ROOF={'red':['#3f1f33','#662b3c','#8d3a43','#ad5048','#c76d55'],'blue':['#232a4e','#33406b','#465a88','#5f78a3','#82a0bf'],'brown':['#36242f','#54363a','#744c41','#94664c','#b3845c'],'green':['#1a3440','#26504f','#386c5d','#52886a','#76a57b'],'plum':['#2f2145','#4a3161','#66477b','#846196','#a582b0']}
WALL={'cream':['#b8967c','#d6b896','#ecd6b2','#f7e8cb','#fff6e2'],'rose':['#8f4a55','#b06468','#cc8480','#e0a396','#f0c4b0'],'teal':['#33606c','#467f84','#62a09a','#86bcab','#b2d6c0'],'mustard':['#9a6334','#bd8440','#dba550','#edc36c','#f8dc94'],'blue':['#465a88','#5f78a3','#82a0bf','#a9c4d6','#d0e2ea']}
def slope_roof(c,x,y,w,h,cols,seed=1,ins=8,cover=.62,ph=5):
    """połać dachu frontem do gracza"""
    m=c.m_poly([(x+ins,y),(x+w-1-ins,y),(x+w-1,y+h-1),(x,y+h-1)])
    shingles(c,m,cols,seed,ph); yy,xx=grid(c)
    n=fbm(c.w,c.h,16,seed+3); n2=noise2(c.w,c.h,5,seed+9)
    edge=y+h*(cover-.2+.55*n+.12*n2)
    s=m&(yy<edge); s|=m&(xx<x+ins*(1-(yy-y)/h)+3+3*n2)&(yy<y+h-4)
    sh=np.roll(s,2,0)&m&~s; c.fill(sh,mix(cols[0],'#20284c',.4))
    shade_snow(c,s,seed+2)
    # czapa na kalenicy, wystaje ponad dach
    r=c.m_poly([(x+ins-2,y+2),(x+ins+1,y-3),(x+w-ins-3,y-3),(x+w-ins,y+2)])|c.m_ell(x+w*.3,y-2,w*.18,3)|c.m_ell(x+w*.72,y-2,w*.13,2.6); shade_snow(c,r,seed+4,base=.95)
    # zasp przy okapie
    c.rect(x-1,y+h-1,w+2,3,cols[0]); c.rect(x-1,y+h-1,w+2,1,cols[2])
    lip=np.zeros_like(m); rr=rng(seed+7); xx0=x-1
    while xx0<x+w-4:
        L=rr.randint(9,26)
        if rr.rand()<.72: lip|=c.m_ell(xx0+L/2,y+h-1,L/2,3.4)
        xx0+=L
    shade_snow(c,lip&c.m_rect(x-2,0,w+4,y+h+1),seed+6)
def gable(c,cx,y,hw,h,wall_fn,cols,seed=1,over=5,snowt=6):
    """szczyt: trójkątna ściana + dwie krawędzie dachu ze śniegiem"""
    tri=c.m_poly([(cx-hw,y+h),(cx,y),(cx+hw,y+h)]); wall_fn(tri)
    k=h/hw
    for s in(-1,1):
        ex=cx+s*(hw+over); ey=y+h+over*k
        b=c.m_poly([(cx,y-3),(ex,ey-3),(ex,ey+3),(cx,y+4)]); c.fill(b,cols[2]); c.fill(b&~np.roll(b,-2,0),cols[0]); c.fill(b&~np.roll(b,1,0),cols[3])
        sn=c.m_poly([(cx-s*1,y-3-snowt),(cx+s*3,y-2-snowt),(ex+s*1,ey-4-snowt*.4),(ex+s*1,ey-1),(cx-s*1,y-1)]); 
        n=noise2(c.w,c.h,6,seed+s); yy,xx=grid(c)
        ln=y-1+(xx-cx)*s*k; sn&=(yy>ln-snowt*.55-snowt*.55*n)
        shade_snow(c,sn,seed+3+s,base=.92 if s<0 else .74)
def chimney(c,x,y,w=11,h=20):
    m=c.m_rect(x,y,w,h); yy,xx=grid(c); row=(yy-y)//3; xo=xx+(row%2)*2; v=.5+rng(5).rand(60,60)[row%60,(xo//5)%60]*.3-(xx-x)/w*.35; v=np.where((yy-y)%3==0,.05,v); v=np.where(xo%5==0,.1,v)
    c.a[m]=ramp_map(v,['#4a2838','#7a3f45','#a05a52','#bd7a64'],.05)[m]
    c.rect(x-1,y-2,w+2,3,STONE[2]); c.rect(x-1,y,w+2,1,STONE[0]); shade_snow(c,c.m_ell(x+w/2-.5,y-3,w/2+1.4,2.8)&c.m_rect(0,0,c.w,y-1),3)
    c.rect(x+3,y-4,w-6,2,'#2a2038'); c.meta.setdefault('smoke',[]).append((x+w//2,y-5))
def drift(c,x0,x1,y,seed=1,h=4):
    r=rng(seed); m=np.zeros((c.h,c.w),bool); x=x0
    while x<x1: 
        L=r.randint(8,20); m|=c.m_ell(x+L/2,y,L/2+2,r.uniform(1.6,h)); x+=L*.8
    r2=rng(seed+50); x=x0-2
    while x<x1+2: m|=c.m_ell(x,y+r2.uniform(-.5,1.2),r2.uniform(3,6),r2.uniform(1.5,2.8)); x+=r2.uniform(3,7)
    c.meta['by']=int(y); yy=grid(c)[0]; m&=yy<=y+3
    n=fbm(c.w,c.h,7,seed); v=.98-np.clip((yy-y+1.5)/9,0,1)+(n-.5)*.3; top=m&~np.roll(m,1,0); c.a[m]=ramp_map(np.clip(v,0,1),SNOW[1:],.2)[m]; c.e[m]=0; c.fill(top,SNOW[4])
def timber(c,x,y,w,h,cols,seed=1,div=3):
    m=c.m_rect(x,y,w,h); plaster(c,m,cols,seed)
    beam(c,x,y+1,x+w,y+1,4); beam(c,x,y+h//2,x+w,y+h//2,3)
    for i in range(div+1): beam(c,x+2+round((w-4)*i/div),y,x+2+round((w-4)*i/div),y+h,4)

def house(kind):
    c=C(190,190); X=30; B=170
    if kind=='bakery':
        w,wh=126,46; y=B-wh; chimney(c,X+98,52,13,30)
        timber(c,X,y,w,wh-6,WALL['cream'],3,4); stones(c,c.m_rect(X,B-9,w,9),cell=8)
        slope_roof(c,X-8,72,w+16,54,ROOF['red'],2,9)
        def wf(m): plaster(c,m,WALL['cream'],5)
        G=X+36; c.fill(c.m_rect(G-30,96,60,30),WALL['cream'][2]); plaster(c,c.m_rect(G-30,96,60,30),WALL['cream'],4)
        gable(c,G,58,33,38,wf,ROOF['red'],4); beam(c,G-30,98,G+30,98,4); beam(c,G-30,124,G+30,124,4)
        for q in(-30,30): beam(c,G+q,98,G+q,126,4)
        beam(c,G-28,122,G-13,102,3); beam(c,G+28,122,G+13,102,3); beam(c,G,70,G,82,3); beam(c,G-12,84,G+12,84,3)
        window(c,G-8,102,17,17,curt='#c9485a')
        door(c,G-9,B-32,19,30,('#3a4a3a','#4a6a50','#64906a','#8ab88a'))
        # witryna
        wx=X+64; c.rect(wx-3,B-39,52,29,DWOOD[2]); c.rect(wx-3,B-39,52,1,DWOOD[4]); window(c,wx,B-36,46,23,cross=False,sill=False)
        for q in(15,30): c.rect(wx+q,B-36,2,23,DWOOD[2])
        c.rect(wx,B-22,46,2,WOOD[2]); 
        loaf={'a':'#d98a44','b':'#f4b868','c':'#8f4f2c','w':'#fff6e6','r':'#e0454e','g':'#5fa06a'}
        for i,t in enumerate([['.bb.','baab','caac'],['.bbb.','bcacb','caaac'],['.r.','www','bab'],['bab','aca','bab']]*2): c.art(t,loaf,wx+2+i*6-(i>2)*1,B-22-len(t))
        for i,t in enumerate([['.bbb.','baaab','caaac'],['.w.w.','bbbbb','caaac'],['.aa.','abba','caac']]*2): c.art(t,loaf,wx+2+i*8,B-13-len(t))
        c.rect(wx-3,B-12,52,3,WOOD[3]); c.rect(wx-3,B-10,52,1,WOOD[1]); c.rect(wx-3,B-13,20,1,SNOW[4]); c.rect(wx+30,B-13,14,1,SNOW[4])
        # markiza
        for i in range(56):
            col=('#fff6e6','#dcd3e0') if (i//7)%2 else ('#d8454e','#9c2c44')
            c.rect(wx-5+i,B-48,1,8+(1 if 1<i%7<5 else 0),col[0]); c.px(wx-5+i,B-41+(1 if 1<i%7<5 else 0),col[1]); c.px(wx-5+i,B-44,mix(col[0],col[1],.4))
        shade_snow(c,c.m_ell(wx+12,B-48,18,3.2)|c.m_ell(wx+38,B-48,12,2.6),5)
        # szyld z preclem
        sx=X-9; c.rect(sx-3,B-50,14,2,DWOOD[1]); c.rect(sx-2,B-48,1,3,'#3a3350'); c.rect(sx+7,B-48,1,3,'#3a3350'); c.rect(sx-6,B-45,16,15,DWOOD[1]); c.rect(sx-5,B-44,14,13,'#f7e8cb'); c.rect(sx-6,B-46,16,1,SNOW[4])
        c.art(['..aa.aa..','.a..a..a.','a...a...a','a..a.a..a','.aa...aa.','..aaaaa..'],{'a':'#b8662f'},sx-3,B-41); walllamp(c,G+15,B-22); walllamp(c,G-15,B-22)
        garl(c,G-36,99,G,66,2,5); garl(c,G,66,G+36,99,2,5,off=2); garl(c,X+72,127,X+100,127,4); garl(c,X+100,127,X+130,127,4,off=1)
        icicles(c,X+74,X+130,128,3); drift(c,X-4,G-13,B,4); drift(c,G+14,X+w+3,B,5)
        c.meta['door']=(G,B); c.meta['fp']=(X-2,B-34,w+4,36)
    elif kind in('red','blue','plum','green','gold'):
        spec={'red':('cream','red',104,1),'blue':('teal','blue',98,2),'plum':('mustard','plum',108,3),'green':('rose','green',96,4),'gold':('blue','brown',102,5)}[kind]
        wal,rf,w,sd=spec; wh=42; y=B-wh; chimney(c,X+(16 if sd%2 else w-26),62,11,26)
        if sd%2: timber(c,X,y,w,wh-6,WALL[wal],sd,4)
        else: planks(c,c.m_rect(X,y,w,wh-6),[mix(k,DWOOD[2],.12) for k in WALL[wal]],6,sd); beam(c,X+1,y,X+1,B-6,4); beam(c,X+w-2,y,X+w-2,B-6,4)
        stones(c,c.m_rect(X,B-8,w,8),cell=8,seed=sd)
        slope_roof(c,X-8,78,w+16,52,ROOF[rf],sd*5,10)
        # lukarna
        gx=X+w//2+(18 if sd%2 else -16)
        plaster(c,c.m_rect(gx-13,104,27,20),WALL[wal],sd); 
        gable(c,gx,90,15,15,lambda m:plaster(c,m,WALL[wal],sd),ROOF[rf],sd*3,4,5); window(c,gx-5,108,11,12,curt='#fff0dc'); shade_snow(c,c.m_ell(gx,125,17,3),sd)
        dx=X+w//2-9+(-26 if sd%2 else 24)
        door(c,dx,B-31,19,29,[('#5c2436','#8a3040','#b0464c','#d06a5c'),('#6b4030','#94603c','#c08a4c','#e0b46c'),('#2f4a6a','#40688c','#5a8cb0','#88b4cc'),('#5c2436','#8a3040','#b0464c','#d06a5c'),('#26504f','#386c5d','#52886a','#86b88a')][sd-1])
        cur=['#c9485a','#e9b44c','#5a8cb0','#fff0dc','#e9b44c'][sd-1]
        for wx in ([X+48,X+76] if sd%2 else [X+9,X+36]): window(c,wx,B-36,16,18,curt=cur,shut=[('#33606c','#467f84','#86bcab'),('#8a5a30','#bd8440','#edc36c'),('#4a3161','#66477b','#a582b0'),('#26504f','#386c5d','#76a57b'),('#36242f','#54363a','#94664c')][sd-1] if sd!=2 else None)
        walllamp(c,dx-6,B-20); mid=X+w//2
        garl(c,X-7,132,mid-18,132,5,5,off=sd); garl(c,mid-18,132,mid+20,132,5,5,off=sd+1); garl(c,mid+20,132,X+w+6,132,5,5,off=sd+2); icicles(c,X-6,X+w+6,132,sd+2)
        drift(c,X-4,dx-3,B,sd+4); drift(c,dx+22,X+w+3,B,sd+5)
        c.meta['door']=(dx+9,B); c.meta['fp']=(X-2,B-32,w+4,34)
    elif kind=='wik':   # domek Wiktorii
        w,wh=92,44; y=B-wh; chimney(c,X+70,58,12,30)
        planks(c,c.m_rect(X,y,w,wh-5),WOOD,7,8); stones(c,c.m_rect(X,B-8,w,8),cell=8,seed=8)
        for q in(X+1,X+w-2): 
            for yy in range(y,B-8,7): c.ell(q,yy+3,3.4,3.4,WOOD[1]); c.ell(q-.5,yy+2.5,2.6,2.6,WOOD[4]); c.px(q,yy+3,WOOD[2])
        G=X+w//2
        gable(c,G,52,w//2+2,68,lambda m:planks(c,m,WOOD,7,9),ROOF['red'],6,7,8)
        beam(c,X+2,y-4,X+w-2,y-4,4); window(c,G-9,90,19,18,curt='#c9485a',shut=('#6b2142','#a8344c','#e06a5c')); c.ell(G,76,5.5,5.5,DWOOD[2]); m=c.m_ell(G,76,4,4); c.fill(m,'#ffcf70',e=True); c.rect(G,72,1,9,DWOOD[2]); c.rect(G-4,76,9,1,DWOOD[2])
        door(c,G-10,B-32,20,30); window(c,X+9,B-33,15,16,curt='#fff0dc'); window(c,X+w-24,B-33,15,16,curt='#fff0dc'); walllamp(c,G-16,B-21); walllamp(c,G+16,B-21)
        garl(c,X-6,121,G,54,3,6); garl(c,G,54,X+w+5,121,3,6,off=2); garl(c,X+2,y-3,G,y-3,5); garl(c,G,y-3,X+w-3,y-3,5,off=3)
        drift(c,X-4,G-13,B,4); drift(c,G+14,X+w+3,B,9); c.meta['door']=(G,B); c.meta['fp']=(X-2,B-34,w+4,36)
    elif kind=='santa':
        w,wh=134,46; y=B-wh; chimney(c,X+20,50,14,34)
        planks(c,c.m_rect(X,y,w,wh-6),['#4a1a30','#74263a','#9c3643','#bd4e4c','#d87060'],7,6); stones(c,c.m_rect(X,B-9,w,9),cell=9,seed=6)
        for q in(X+1,X+w-3): c.rect(q-1,y,5,wh-9,'#fff6e6'); c.rect(q+3,y,1,wh-9,'#cbb8c6')
        slope_roof(c,X-9,70,w+18,55,ROOF['green'],14,9)
        G=X+88
        c.fill(c.m_rect(G-26,100,53,26),'#9c3643'); planks(c,c.m_rect(G-26,100,53,30),['#4a1a30','#74263a','#9c3643','#bd4e4c','#d87060'],7,7)
        gable(c,G,64,29,36,lambda m:planks(c,m,['#4a1a30','#74263a','#9c3643','#bd4e4c','#d87060'],7,7),ROOF['green'],12)
        c.ell(G,84,6,6,'#fff6e6'); c.fill(c.m_ell(G,84,4.5,4.5),'#ffcf70',e=True); c.art(['..1..','1.1.1','.111.','1.1.1','..1..'],{'1':'#fff6e6'},G-2,82)
        window(c,G-18,103,14,17,curt='#4f9992'); window(c,G+5,103,14,17,curt='#4f9992'); shade_snow(c,c.m_ell(G,125,30,3),4)
        door(c,G-11,B-34,22,32,('#26504f','#386c5d','#52886a','#86b88a')); walllamp(c,G-18,B-22); walllamp(c,G+18,B-22)
        window(c,X+10,B-37,17,19,curt='#fff0dc',shut=('#26504f','#386c5d','#86b88a')); window(c,X+44,B-37,17,19,curt='#fff0dc',shut=('#26504f','#386c5d','#86b88a'))
        # laski cukrowe
        for q in(G-26,G+26):
            for i in range(26): c.rect(q-1,B-27+i,3,1,'#fff6e6' if (i//3)%2 else '#e0454e')
            s=1 if q<G else -1
            for i,(dx,dy) in enumerate([(0,-28),(s,-30),(s*2,-31),(s*4,-31),(s*5,-30),(s*6,-28),(s*6,-27)]): c.rect(q+dx-1,B+dy,3,2,'#fff6e6' if i%3==0 else '#e0454e')
        garl(c,X-7,127,X+28,127,5); garl(c,X+28,127,X+62,127,5,off=1); garl(c,G-31,101,G,71,2,5); garl(c,G,71,G+31,101,2,5,off=2); icicles(c,X-8,X+56,127,8)
        drift(c,X-4,G-15,B,14); drift(c,G+15,X+w+3,B,15); c.meta['door']=(G,B); c.meta['fp']=(X-2,B-34,w+4,36)
    elif kind=='cabin':
        w,wh=88,40; y=B-wh; chimney(c,X+12,66,12,26)
        planks(c,c.m_rect(X,y,w,wh-4),DWOOD,7,18)
        for q in(X+1,X+w-2):
            for yy in range(y,B-7,7): c.ell(q,yy+3,3.4,3.4,DWOOD[1]); c.ell(q-.5,yy+2.5,2.4,2.4,DWOOD[4]); c.px(q,yy+3,DWOOD[2])
        slope_roof(c,X-9,82,w+18,48,ROOF['brown'],21,8,.8)
        door(c,X+50,B-31,18,29,('#33232f','#54363a','#805645','#ab754e')); window(c,X+16,B-33,19,17,curt='#b0464c'); walllamp(c,X+44,B-20)
        garl(c,X-8,132,X+w//2,132,6); garl(c,X+w//2,132,X+w+7,132,6,off=2); icicles(c,X-8,X+w+8,132,12)
        drift(c,X-4,X+47,B,24,5); drift(c,X+71,X+w+3,B,25,5); c.meta['door']=(X+59,B); c.meta['fp']=(X-2,B-30,w+4,32)
    c.outline(OUT); return c

# ---------------------------------------------------------------- drzewa
def conifer(h,wd,seed=1,snow=.75,tiers=None,cols=GREEN,trunk=True,town=False):
    pad=10 if not town else 20; c=C(int(wd+2*pad),int(h+pad+8)); cx=c.w//2; B=c.h-4; r=rng(seed); yy,xx=grid(c)
    tiers=tiers or max(4,int(h/7.2)); th=max(5,h*.12)
    if trunk:
        tw=max(3,int(wd*.09)); m=c.m_rect(cx-tw//2-1,B-th-3,tw+2,th+3); planks(c,m,DWOOD,4,seed,True); drift(c,cx-tw-3,cx+tw+3,B,seed,2.6)
    top=B-h; bot=B-th
    # rdzeń, żeby nie było prześwitów
    c.poly([(cx,top+4),(cx+wd*.36,bot-2),(cx-wd*.36,bot-2)],cols[0])
    for t in range(tiers):                        # od dołu do góry
        f=t/(tiers-1) if tiers>1 else 1
        hw=(wd/2)*(1-f)**.92+wd*.045; ty=bot-(bot-top-5)*f
        n=max(3,int(hw*2/ (5.2 if wd<70 else 6.2))+1); br=max(3.3,wd*.10*(1-f*.4)) if not town else 9.5-4*f
        order=sorted(range(n),key=lambda i:-abs(i-(n-1)/2))
        for i in order:
            u=(i/(n-1))*2-1; bx=cx+u*(hw-br*.45)+r.uniform(-1,1); by=ty-abs(u)**1.6*hw*.0+(1-u*u)*br*.5+r.uniform(-1,1)-(abs(u)*2)
            rx,ry=br*r.uniform(.9,1.2),br*r.uniform(.72,.9)
            m=c.m_ell(bx,by,rx,ry)|c.m_poly([(bx-rx*.8,by),(bx+rx*.8,by),(bx+u*rx*.7+rx*.2,by+ry*1.7),(bx+u*rx*.7-rx*.2,by+ry*1.7)])|c.m_poly([(bx-rx,by),(bx,by),(bx-rx*.7+u*2,by+ry*1.35)])|c.m_poly([(bx,by),(bx+rx,by),(bx+rx*.7+u*2,by+ry*1.35)])
            v=.62-(yy-by)/(ry*3.0)-(xx-bx)/(rx*4.2)-u*.16+(noise2(c.w,c.h,2.2,seed*31+t*7+i)-.5)*.34
            im=ramp_map(np.clip(v,0,1),cols,.2)
            c.fill(np.roll(m,1,0)&~m&c.op,cols[0]); c.a[m]=im[m]; c.e[m]=0
            if snow and r.rand()<snow+.25*(1-abs(u))*.5:
                s=(c.m_ell(bx-.6,by-ry*.42,rx*.86,ry*.62)|c.m_ell(bx-rx*.35,by-ry*.05,rx*.45,ry*.5))&m
                vs=.95-(yy-(by-ry))/(ry*2.0)-(xx-bx)/(rx*5)-max(0,u)*.18
                c.a[s]=ramp_map(np.clip(vs,0,1),SNOW,.15)[s]
    if snow: 
        s=c.m_ell(cx,top+3,2.6,3.4); shade_snow(c,s,seed,base=.95)
    c.outline(OUT if not town else '#14243a'); c.meta['tw']=max(5,wd*.2); return c
def town_tree():
    c=conifer(176,122,7,.42,12,['#102c3a','#17403f','#23594a','#35755a','#549268'],True,True)
    cx=c.w//2; B=c.h-4; r=rng(3); lights=[]; hooks=[]
    # girlandy światełek owijają drzewko spiralą
    for k in range(9):
        f=(k+.7)/9.6; hw=61*(1-f)**.92*.92; y0=B-24-(176-30)*f
        for i in range(int(hw*2/6.2)+1):
            u=(i/(max(1,int(hw*2/6.2))))*2-1; y=y0+(1-u*u)*7+u*3
            if c.op[int(np.clip(y,0,c.h-1)),int(np.clip(cx+u*hw,0,c.w-1))]: lights.append((int(cx+u*hw),int(y),(i+k*2)%5)); c.px(cx+u*hw,y,mix(BULB[(i+k*2)%5],'#14243a',.6))
    c.meta['bulbs']=lights; c.meta['hooks']=[(cx-26,B-62),(cx+24,B-88),(cx-8,B-116),(cx,B-176)]; c.meta['balls']=[(cx-40,B-38),(cx+38,B-44),(cx+4,B-50),(cx-14,B-86),(cx+12,B-134),(cx-22,B-104) ,(cx+30,B-66),(cx-2,B-150)]
    return c
def baretree(h,seed):
    c=C(int(h*1.2),int(h*1.15)); r=rng(seed); cx=c.w//2; B=c.h-3
    seg=[]
    def br(x,y,a,L,w,d):
        x2,y2=x+np.cos(a)*L,y+np.sin(a)*L; seg.append((x,y,x2,y2,max(1,int(round(w))),d))
        if d==0 or L<3: return
        k=2 if r.rand()<.7 else 3
        for i in range(k): br(x2,y2,a+(i-(k-1)/2)*r.uniform(.6,.95)+r.uniform(-.15,.15)-np.cos(a)*.06*0,L*r.uniform(.66,.82),w*.62,d-1)
    br(cx,B,-1.57+r.uniform(-.08,.08),h*.26,h*.075,5)
    for x,y,x2,y2,w,d in seg: c.line(x,y,x2,y2,DWOOD[1] if d<3 else DWOOD[2],w)
    for x,y,x2,y2,w,d in seg:
        if w>1: c.line(x-w//2,y,x2-w//2,y2,DWOOD[3])
        if abs(x2-x)>1.2 and r.rand()<.85:
            m=c.m_line(x,y-w//2-1,x2,y2-w//2-1,1); c.fill(m,SNOW[4] if r.rand()<.6 else SNOW[3])
            if d>1: c.fill(np.roll(m,-1,0)&c.m_rect(min(x,x2)+1,0,max(1,abs(x2-x)-2),c.h),SNOW[4])
    drift(c,cx-h*.1-2,cx+h*.1+2,B-1,seed,2.6); c.outline(OUT); c.meta['tw']=max(5,h*.1); return c
def bush(seed=1,berries=False,w=26):
    c=C(w+8,26); r=rng(seed); cx=c.w//2; yy,xx=grid(c)
    for i in range(9):
        bx=cx+r.uniform(-1,1)*(w/2-5); by=17-r.uniform(0,6)*(1-abs(bx-cx)/(w/2)); m=c.m_ell(bx,by,5.2,4.6)
        v=.6-(yy-by)/12-(xx-bx)/16+(noise2(c.w,c.h,1.8,seed+i)-.5)*.5; c.fill(np.roll(m,1,0)&~m&c.op,GREEN[0]); c.a[m]=ramp_map(np.clip(v,0,1),GREEN)[m]
        s=c.m_ell(bx-.5,by-2.4,4,2.4); 
        if r.rand()<.8: c.a[s]=ramp_map(np.clip(1.0-(yy-by+5)/7,0,1),SNOW)[s]
        if berries: 
            for k in range(2): c.px(bx+r.randint(-3,4),by+r.randint(0,4),'#e0454e')
    shade_snow(c,c.m_ell(cx,21,w/2,2.3),seed); c.outline(OUT); return c
def rock(w=22,seed=1):
    c=C(w+8,int(w*.8)+8); cx=c.w//2; by=c.h-5; r=rng(seed); h=w*.6
    pts=[(cx-w/2,by),(cx-w/2+2,by-h*.55),(cx-w*.2,by-h),(cx+w*.18,by-h*.94),(cx+w/2-1,by-h*.4),(cx+w/2,by)]
    m=c.m_poly(pts); yy,xx=grid(c); v=.75-(xx-cx+w/2)/w*.5-(yy-by+h)/h*.35+(noise2(c.w,c.h,4,seed)-.5)*.5; c.a[m]=ramp_map(np.clip(v,0,1),STONE)[m]
    s=m&(yy<by-h*.5+3*np.sin(xx*.7+seed)); shade_snow(c,s,seed); drift(c,cx-w/2,cx+w/2,by+1,seed,3); c.outline(OUT); return c
def stump():
    c=C(30,26); c.rect(7,10,16,11,DWOOD[2]); planks(c,c.m_rect(7,10,16,11),DWOOD,4,2,True); c.ell(14.5,10,8,3.6,WOOD[3]); c.ell(14.5,10,5.5,2.3,WOOD[4]); c.ell(14.5,10,3,1.2,WOOD[3]); shade_snow(c,c.m_ell(11,8.6,6,2.6),2); drift(c,5,25,21,3,3); c.outline(OUT); return c
def logs():
    c=C(44,30)
    for x,y in((10,20),(21,20),(32,20),(15.5,12),(26.5,12)): c.ell(x,y,5.6,5.2,WOOD[1]); c.ell(x-.4,y-.4,4.4,4,WOOD[4]); c.ell(x-.4,y-.4,2.6,2.4,WOOD[3]); c.px(x,y,WOOD[1])
    shade_snow(c,c.m_ell(20,7,11,2.8)|c.m_ell(8,14.5,4,1.8)|c.m_ell(35,14.5,4,1.8),4); drift(c,4,40,26,2,3); c.outline(OUT); return c

# ------------------------------------------------------------- latarnie itd.
IRON=['#1d1a33','#2f2b4c','#474368','#6a6690']
def lamp(lit=True):
    c=C(26,62); x=13; c.rect(x-1,20,3,36,IRON[1]); c.rect(x-1,20,1,36,IRON[3]); c.rect(x-3,52,7,3,IRON[1]); c.rect(x-4,55,9,3,IRON[0]); c.rect(x-4,55,9,1,IRON[2]); c.rect(x-2,34,5,2,IRON[2]); c.rect(x-3,20,7,2,IRON[2])
    c.poly([(x-4,7),(x+4,7),(x+3,19),(x-3,19)],IRON[1])
    g=['#ffb84a','#ffdf86','#fff6d0'] if lit else ['#3a4470','#4c5a88','#6f80ae']
    c.poly([(x-3,8),(x+3,8),(x+2,18),(x-2,18)],g[0],e=lit); 
    if lit: c.rect(x-1,10,3,7,g[1],e=True); c.rect(x,12,1,4,g[2],e=True)
    else: c.rect(x-2,9,1,6,g[2])
    c.poly([(x-6,7),(x+6,7),(x+2,3),(x-2,3)],IRON[1]); c.rect(x-6,7,13,1,IRON[0]); c.rect(x,0,1,3,IRON[2])
    shade_snow(c,c.m_poly([(x-6,5),(x-2,1),(x+2,1),(x+6,5)]),2,base=.95); wreath(c,x,27,4); drift(c,x-6,x+7,58,3,2.4)
    c.meta['flame']=(x,14); c.outline(OUT); return c
def bench():
    c=C(44,28); 
    for q in(6,36): c.rect(q,12,2,13,IRON[1]); c.rect(q-1,24,4,1,IRON[0])
    for i,yy in enumerate((8,12)): c.rect(4,yy,37,3,WOOD[3]); c.rect(4,yy+2,37,1,WOOD[1]); c.rect(4,yy,37,1,WOOD[4])
    c.rect(4,17,37,4,WOOD[2]); c.rect(4,17,37,1,WOOD[4]); c.rect(4,20,37,1,WOOD[0]); shade_snow(c,c.m_ell(14,8,9,2.4)|c.m_ell(31,8,8,2)|c.m_ell(12,17,7,1.8),2); c.outline(OUT); return c
def fence(n=3):
    w=n*16+4; c=C(w+4,26)
    for yy in(10,16): c.rect(2,yy,w,3,WOOD[2]); c.rect(2,yy,w,1,WOOD[3]); c.rect(2,yy+2,w,1,WOOD[0]); 
    for i in range(n+1): x=3+i*16; c.rect(x,5,4,18,WOOD[2]); c.rect(x,5,1,18,WOOD[4]); c.rect(x+3,5,1,18,WOOD[0]); shade_snow(c,c.m_ell(x+1.5,4,3.4,2.4),i)
    for i in range(n): shade_snow(c,c.m_ell(11+i*16,9.5,5,1.5),i+9)
    c.outline(OUT); return c
def vfence(n=3):
    h=n*14; c=C(12,h+22)
    c.rect(5,8,3,h,WOOD[1]); c.rect(4,8,1,h,SNOW[3]); c.rect(5,8,2,h,SNOW[4])
    for i in range(n+1): y=4+i*14; c.rect(4,y+2,4,12,WOOD[2]); c.rect(4,y+2,1,12,WOOD[4]); c.rect(7,y+2,1,12,WOOD[0]); shade_snow(c,c.m_ell(5.5,y+1,3.4,2.4),i)
    c.outline(OUT); return c
GIFT=[(['#7f1f3a','#b52f45','#dc4a50','#f47d6c'],'#ffd76a','#c98a34'),(['#24516e','#357a96','#52a4b8','#8dd0d0'],'#fff6e6','#c3bcd8'),(['#2a5a48','#3c8058','#5aa468','#94cc84'],'#f0565a','#a02c48'),(['#5a3478','#7f509e','#a673c0','#d0a2dc'],'#ffd76a','#c98a34'),(['#a86a2c','#d6973c','#f4c354','#ffe48e'],'#d8454e','#8f2442')]
def gift(k=0,w=15,h=11,sq=0):
    col,rb,rd=GIFT[k]; c=C(w+8,h+16); x=4; y=c.h-3-h+sq; h=h-sq; w+=0
    c.rect(x,y,w,h,col[1]); c.rect(x,y,w-3,h,col[2]); c.rect(x-1,y-1,w+2,4,col[2]); c.rect(x-1,y-1,w+2,1,col[3]); c.rect(x-1,y+3,w+2,1,col[0]); c.rect(x,y+h-1,w,1,col[0])
    q=x+w//2-1; c.rect(q,y-1,3,h+1,rb); c.rect(q+2,y-1,1,h+1,rd)
    for s in(-1,1): 
        c.ell(q+1+s*3.4,y-3.5,2.9,2.1,rb); c.px(q+1+s*3,y-3,rd); c.px(q+1+s*4,y-3,rd)
    c.rect(q,y-3,3,2,rb); c.px(q+1,y-2,rd); c.outline(OUT); return c
def giftpile():
    c=C(52,36); c.blit(gift(3,17,13),1,6); c.blit(gift(1,15,16),24,1); c.blit(gift(0,16,10),12,10); c.blit(gift(4,10,8),33,12); return c
def stall(k):
    c=C(84,84); B=78; x=8; w=68; A=[('#d8454e','#9c2c44'),('#4f9a72','#2f6353'),('#e0a040','#a86a2c')][k]
    for q in(x+1,x+w-5): c.rect(q,24,4,54,WOOD[2]); c.rect(q,24,1,54,WOOD[4]); c.rect(q+3,24,1,54,WOOD[0])
    c.rect(x+4,30,w-8,24,'#4a2f38'); c.rect(x+4,30,w-8,24,'#7a4a34',e=False); yy,xx=grid(c); m=c.m_rect(x+5,31,w-10,22); im=ramp_map(np.clip(.8-abs(xx-42)/50-(yy-31)/60,0,1),['#4a2a34','#744038','#a0623e','#cf8d48']); c.a[m]=im[m]; c.e[m]=(im[m]*np.array([.8,.8,.8,1])).astype(np.uint8)
    pr={'a':'#d98a44','b':'#f4b868','c':'#8f4f2c','w':'#fff6e6','r':'#e0454e','g':'#5fa06a','y':'#ffd76a','l':'#6fb8ff','p':'#c98ad8','k':'#33293a'}
    c.rect(x+6,41,w-12,2,WOOD[3]); c.rect(x+6,43,w-12,1,WOOD[0])
    goods=[[['.rr.','rwrr','rrrr','.rr.'],['.yy.','ywyy','yyyy','.yy.'],['.ll.','lwll','llll','.ll.'],['.gg.','gwgg','gggg','.gg.'],['.pp.','pwpp','pppp','.pp.']],[['www','wrw','www','aaa'],['ggg','gyg','ggg','aaa'],['rrr','rwr','rrr','aaa']],[['.a.','aba','.a.','a.a'],['a.a','aaa','.a.'],['.bb.','baab','caac']]][k]
    for i in range(9 if k else 8): t=goods[i%len(goods)]; c.art(t,pr,x+8+i*(6 if k else 7),41-len(t))
    c.rect(x-3,54,w+6,4,WOOD[4]); c.rect(x-3,57,w+6,1,WOOD[1]); planks(c,c.m_rect(x-1,58,w+2,20),WOOD,5,k+3,True); c.rect(x-1,58,w+2,2,WOOD[0]); c.rect(x-1,76,w+2,2,WOOD[1])
    for i in range(7): t=goods[(i*2+1)%len(goods)]; c.art(t,pr,x+1+i*9,54-len(t))
    # daszek w pasy
    for i in range(w+12):
        q=x-6+i; s=(i//8)%2; col=('#fff6e6','#d5cce0') if s else A; top=10+(abs(i-(w+12)/2)>(w+12)/2-4)*2
        c.rect(q,top,1,20-top+8,col[0]); c.rect(q,20,1,1,mix(col[0],col[1],.5)); d=2 if 1<i%8<6 else (1 if i%8 in(1,6) else 0); c.rect(q,28,1,d+1,col[0]); c.px(q,28+d,col[1])
    shade_snow(c,(c.m_ell(26,10,22,5.5)|c.m_ell(56,10,24,5)|c.m_ell(42,12,30,5))&c.m_rect(0,0,84,15+0),k+2,base=.92)
    c.rect(40,31,3,5,'#ffd76a',e=True); c.px(41,33,'#fff8d8',e=True); c.px(41,30,'#3a3350'); c.meta['lights']=[(42,42,'lamp'),(42,60,'win')]
    garl(c,x-5,32,x+22,32,3,5,off=k); garl(c,x+22,32,x+46,32,3,5,off=k+1); garl(c,x+46,32,x+w+4,32,3,5,off=k+2); wreath(c,42,67,6); drift(c,x-3,x+w+3,B,k+4,3)
    c.outline(OUT); return c
def well():
    c=C(48,62); 
    for q in(9,36): c.rect(q,20,3,26,WOOD[2]); c.rect(q,20,1,26,WOOD[4]); c.rect(q+2,20,1,26,WOOD[0])
    c.rect(11,26,26,2,WOOD[1]); c.rect(23,28,1,9,'#d8c4a4'); c.rect(20,36,7,6,WOOD[3]); c.rect(20,38,7,1,IRON[2]); c.rect(20,41,7,1,WOOD[1])
    m=c.m_rect(6,42,36,14)|c.m_ell(24,56,18,3); stones(c,m,cell=8,seed=5); c.ell(24,42,18,4.6,STONE[3]); c.ell(24,42.4,14.5,3,'#1b2350'); c.ell(20,42.6,6,1.2,'#3f63a8'); shade_snow(c,c.m_ell(12,40,6,2)|c.m_ell(37,41,5,2),3)
    r=c.m_poly([(3,22),(10,7),(38,7),(45,22)]); shingles(c,r,ROOF['red'],4); shade_snow(c,(c.m_poly([(4,17),(9,4),(39,4),(44,16)]))&(grid(c)[0]<15+2*np.sin(grid(c)[1]*.5)),4); c.rect(3,22,43,1,ROOF['red'][0]); garl(c,4,23,24,23,3); garl(c,24,23,44,23,3,off=2); drift(c,6,42,58,3,3); c.outline(OUT); return c
def sleigh():
    c=C(76,50); R=['#6e1832','#a02840','#cc3e4a','#ea6a5e']
    c.poly([(12,18),(17,32),(56,32),(64,20),(60,38),(14,38)],R[2]); c.poly([(8,10),(15,10),(20,28),(52,28),(58,18),(66,16),(62,38),(16,38)],R[2]); yy,xx=grid(c); m=c.op; v=.85-(yy-10)/40-(xx-8)/140; c.a[m]=ramp_map(v,R)[m]
    c.line(8,10,16,37,'#ffd76a'); c.line(20,28,52,28,'#ffd76a'); c.line(52,28,58,18,'#ffd76a'); c.line(58,18,66,16,'#ffd76a')
    for q,k in((22,1),(34,4),(43,2)): c.blit(gift(k,11,10),q-4,3 if q!=34 else 0)
    c.poly([(20,28),(52,28),(56,24),(62,38),(17,38)],R[1]); m=c.m_poly([(20,28),(52,28),(56,24),(62,37),(17,37)]); c.a[m]=ramp_map(.8-(yy-24)/24,R)[m]; c.line(20,28,52,28,'#ffd76a'); 
    c.art(['..y..','.yyy.','yyyyy','.yyy.','y...y'],{'y':'#ffd76a'},36,30)
    c.rect(8,43,54,2,'#e0a94a'); c.rect(8,45,54,1,'#94582f'); 
    for q in(20,48): c.rect(q,38,2,6,'#c98a34')
    for dx,dy in((62,42),(65,41),(67,39),(68,36),(67,34),(65,33)): c.rect(dx,dy,3,2,'#e0a94a')
    shade_snow(c,c.m_ell(12,10,5,2),2); drift(c,6,62,47,4,2); c.outline(OUT); return c
def signpost(txts=2):
    c=C(40,44); c.rect(18,6,4,34,WOOD[2]); c.rect(18,6,1,34,WOOD[4]); c.rect(21,6,1,34,WOOD[0])
    c.poly([(8,10),(30,10),(35,14),(30,18),(8,18)],WOOD[3]); c.rect(8,10,23,1,WOOD[4]); c.rect(8,18,23,1,WOOD[0]); c.poly([(32,22),(11,22),(6,26),(11,30),(32,30)],WOOD[3]); c.rect(11,22,22,1,WOOD[4]); c.rect(11,30,22,1,WOOD[0])
    for q in(12,15,19,22,26): c.rect(q,14,2,1,WOOD[0])
    for q in(13,17,21,24,28): c.rect(q,26,2,1,WOOD[0])
    shade_snow(c,c.m_ell(20,6,5,2.6)|c.m_ell(15,9.5,7,1.5)|c.m_ell(25,21.5,7,1.5),2); drift(c,13,27,40,3,3); c.outline(OUT); return c
def barrel():
    c=C(24,28); m=c.m_ell(12,15,8.4,11)&c.m_rect(0,6,24,18); planks(c,m,WOOD,4,3,True); 
    for q in(9,18): c.rect(3,q,18,2,IRON[2],only=m); c.rect(3,q+1,18,1,IRON[1],only=m)
    shade_snow(c,c.m_ell(12,6,8,3),2); c.outline(OUT); return c
def crate(apples=True):
    c=C(28,26); m=c.m_rect(4,10,20,13); planks(c,m,WOOD,4,5); c.rect(4,10,2,13,WOOD[4]); c.rect(22,10,2,13,WOOD[1]); r=rng(3)
    for i in range(11): x=6+r.randint(0,17); y=6+r.randint(0,4); c.ell(x,y,2.3,2.2,'#a8283e'); c.ell(x-.4,y-.4,1.6,1.4,'#e0484e'); c.px(x-1,y-1,'#ffb0a0')
    c.rect(4,10,20,1,WOOD[4]); c.outline(OUT); return c
def brazier():
    c=C(24,30); c.poly([(5,13),(19,13),(16,21),(8,21)],IRON[1]); c.rect(4,12,17,2,IRON[2]); c.rect(4,12,17,1,IRON[3]); c.line(9,21,6,27,IRON[1],2); c.line(15,21,18,27,IRON[1],2); c.rect(11,21,2,5,IRON[0])
    for q in(8,12,15): c.px(q,16,'#ff8a3a',e=True)
    c.outline(OUT); return c
def flame_frames(n=8,w=14,h=20):
    fr=[]
    for f in range(n):
        c=C(w,h); yy,xx=grid(c); t=f/n*2*np.pi
        for k,(col,s) in enumerate((('#d8402e',1),('#ff7a2e',.8),('#ffb83e',.58),('#ffec94',.34))):
            hh=(h-3)*s*(1+.12*np.sin(t+k)); wd=(w/2-1)*s
            u=(h-1-yy)/hh; sw=np.sin(t+u*4)*1.5*u+np.sin(2*t+u*7)*.7*u
            m=(u>=0)&(u<=1)&(abs(xx-w/2+.5-sw)<=wd*np.sqrt(np.clip(1-u,0,1))*(.75+.6*np.clip(u*3,0,.6)))
            c.fill(m,col,e=True)
        if f%2: c.px(w//2+[-3,3,2,-2][f//2],1+f%3,'#ffb83e',e=True)
        fr.append(c)
    return fr
def pole():
    c=C(12,66); c.rect(5,6,3,56,WOOD[2]); c.rect(5,6,1,56,WOOD[4]); c.rect(7,6,1,56,WOOD[0]); shade_snow(c,c.m_ell(6,5,3.4,2.6),2); drift(c,2,11,62,3,2); 
    for i in range(6,60,6): c.line(5,i+3,7,i,'#d8454e')
    c.outline(OUT); return c
def bell(k):
    s=[.62,.82,1.05][k]; H=int(62*s)+8; c=C(int(44*s)+10,H); x=c.w//2; B=H-5; hw=int(18*s); I=['#3f6a9c','#6a9cc8','#a4d0ea','#dff4ff']
    for q in(x-hw,x+hw-3): c.rect(q,8,4,B-8,STONE[2]); c.rect(q,8,1,B-8,STONE[4]); c.rect(q+3,8,1,B-8,STONE[0])
    c.rect(x-hw-2,6,2*hw+5,5,STONE[2]); c.rect(x-hw-2,6,2*hw+5,1,STONE[4]); c.rect(x-hw-2,10,2*hw+5,1,STONE[0]); shade_snow(c,c.m_ell(x,5.4,hw+2,2.8),k); drift(c,x-hw-2,x+hw+3,B,k+2,3)
    b=C(int(26*s)+6,int(26*s)+8); bx=b.w//2; R=11*s; hh=20*s; yy,xx=grid(b)
    m=(abs(xx-bx)<=R*(.45+.55*np.clip((yy-3)/hh,0,1)**1.6))&(yy>=3)&(yy<=3+hh)|b.m_rect(bx-R-1,2+hh,2*R+3,2); v=.9-(xx-bx+R)/(2*R)*.8+.1*np.sin(yy*.8); b.a[m]=ramp_map(np.clip(v,0,1),I)[m]; b.e[m]=(b.a[m]*np.array([.55,.6,.7,1])).astype(np.uint8); b.rect(bx-1,1,3,3,STONE[3]); b.ell(bx,5+hh,1.8,1.8,'#dff4ff',e=True); b.outline('#24406a')
    c.outline(OUT); c.meta['bell']=(x,11); return c,b
def pedestal(ice=True):
    c=C(40,46); m=c.m_rect(9,26,22,13)|c.m_ell(20,39,11,3); stones(c,m,cell=7,seed=4); c.ell(20,26,13,4.4,STONE[3]); c.ell(20,25.4,11.5,3.4,STONE[4]); shade_snow(c,c.m_ell(11,26,5,2)|c.m_ell(29,27,4,1.6),2); drift(c,7,33,41,3,3)
    if ice:
        I=[(106,156,200,190),(164,208,234,190),(223,244,255,210)]
        c.poly([(12,25),(14,12),(19,5),(25,9),(28,24),(20,28)],I[0]); c.poly([(12,25),(14,12),(19,5),(19,26)],I[1]); c.line(15,13,19,6,I[2]); c.line(14,22,16,14,I[2]); c.line(24,12,26,22,I[1]); m=c.a[...,3]>0
    c.outline(OUT); return c
def feeder():
    c=C(26,48); c.rect(12,20,3,24,WOOD[2]); c.rect(12,20,1,24,WOOD[4]); c.rect(4,18,18,3,WOOD[3]); c.rect(4,20,18,1,WOOD[0]); c.rect(6,11,2,8,WOOD[2]); c.rect(18,11,2,8,WOOD[2]); c.poly([(2,12),(13,4),(24,12)],ROOF['red'][2]); shade_snow(c,c.m_poly([(3,10),(13,2),(23,10)]),3); c.rect(8,17,10,1,'#e3b451'); drift(c,8,19,44,3,2.4); c.outline(OUT); return c
def floe(k):
    w=[14,20,26][k]; c=C(w+4,int(w*.5)+6); m=c.m_ell(c.w/2-.5,c.h/2-1,w/2,w*.2)|c.m_ell(c.w/2-2,c.h/2-2,w*.36,w*.22); c.fill(np.roll(m,2,0),'#5f86bd'); shade_snow(c,m,k+3); return c
def arch():
    """drewniana brama do lasu"""
    c=C(100,92); B=86
    for q in(10,82): planks(c,c.m_rect(q,22,8,B-22),WOOD,5,q,True); c.rect(q,22,1,B-22,WOOD[4]); drift(c,q-4,q+12,B,q,3)
    c.poly([(2,24),(50,6),(98,24),(98,30),(50,13),(2,30)],WOOD[2]); c.line(2,24,50,6,WOOD[4]); c.line(50,6,98,24,WOOD[4]); c.rect(12,30,76,5,WOOD[2]); c.rect(12,30,76,1,WOOD[4]); c.rect(12,34,76,1,WOOD[0]); beam(c,50,12,50,32,4)
    shade_snow(c,c.m_poly([(1,22),(50,2),(99,22),(99,24),(50,7),(1,25)]),3); c.rect(30,37,40,11,WOOD[3]); c.rect(30,37,40,1,WOOD[4]); c.rect(30,47,40,1,WOOD[0]); c.rect(34,35,1,2,IRON[1]); c.rect(65,35,1,2,IRON[1])
    c.art(['1....111..111','1...1..1.1...','1...1111..11.','1...1..1....1','1111.1..1.111.'],{'1':WOOD[0]},43,40)
    garl(c,14,36,50,36,6); garl(c,50,36,86,36,6,off=2); icicles(c,12,30,35,3); c.outline(OUT); return c
def mailbox():
    c=C(20,32); c.rect(9,16,3,13,WOOD[2]); c.rect(4,7,13,9,'#b52f45'); c.rect(4,7,13,1,'#f47d6c'); c.rect(4,15,13,1,'#7f1f3a'); c.rect(6,10,7,1,'#7f1f3a'); c.rect(17,6,1,5,'#ffd76a'); shade_snow(c,c.m_ell(10,6,7,2.4),2); drift(c,5,16,29,2,2); c.outline(OUT); return c
def ornament(k,size=1):
    """0 serce, 1 latarenka, 2 lodowa bombka, 3 gwiazda"""
    c=C(20,22)
    if k==0:
        m=c.m_ell(6.5,8,4.3,4.2)|c.m_ell(13,8,4.3,4.2)|c.m_poly([(2,9),(17,9),(10,18),(9,18)]); c.fill(m,'#b8662f'); c.fill(np.roll(m,-1,1)&m,'#d98a44'); i=m&np.roll(m,2,0)&np.roll(m,-2,0)&np.roll(m,2,1)&np.roll(m,-2,1); r=i&~(np.roll(i,1,0)&np.roll(i,-1,0)&np.roll(i,1,1)&np.roll(i,-1,1)); c.fill(r,'#fff6e6'); c.px(9,9,'#e0454e');c.px(10,9,'#e0454e');c.px(9,10,'#e0454e');c.px(10,10,'#e0454e')
    elif k==1:
        c.rect(6,7,8,10,'#e0a94a'); c.rect(7,8,6,8,'#ffb84a',e=True); c.rect(8,10,4,6,'#ffdf86',e=True); c.rect(9,12,2,3,'#fffbe6',e=True); c.poly([(5,7),(14,7),(11,4),(8,4)],'#c98a34'); c.rect(5,17,10,1,'#94582f'); c.rect(5,7,10,1,'#ffe48e'); c.rect(9,2,2,2,'#c98a34')
    elif k==2:
        c.ell(9.5,11,6.8,6.8,'#3f6a9c'); c.ell(9,10.5,6,6,'#6fb0e0'); c.ell(8,9.5,4.4,4.4,'#a4d8f4'); c.art(['..1..','1.1.1','.111.','1.1.1','..1..'],{'1':'#ffffff'},7,9,emis='1'); c.rect(8,3,4,2,'#ffd76a'); c.px(7,6,'#ffffff')
    else:
        import math
        pts=[]
        for i in range(10): a=-math.pi/2+i*math.pi/5; R=9.2 if i%2==0 else 4.1; pts.append((9.5+R*math.cos(a),10.5+R*math.sin(a)))
        c.poly(pts,'#ffc83e',e=True); 
        for i in range(0,10,2): c.poly([(9.5,10.5),pts[i],pts[(i+1)%10]],'#ffe68a',e=True)
        c.rect(9,8,2,4,'#fffbe0',e=True)
    c.outline(OUT if k!=3 else '#a8602a'); return c
def star_big():
    import math
    c=C(34,34); pts=[]
    for i in range(10): a=-math.pi/2+i*math.pi/5; R=15 if i%2==0 else 6.8; pts.append((16.5+R*math.cos(a),17.5+R*math.sin(a)))
    c.poly(pts,'#f7b52e',e=True)
    for i in range(0,10,2): c.poly([(16.5,17.5),pts[i],pts[(i+1)%10]],'#ffe06a',e=True)
    c.ell(16.5,17,3.6,3.6,'#fff6c8',e=True); c.outline('#a8602a'); return c
def snowflake_item():
    c=C(18,18); I={'1':'#ffffff','2':'#a4d8f4'}
    c.art(['......1......','....1.1.1....','.....111.....','..1...1...1..','...2..1..2...','.1..2.1.2..1.','1111112111111','.1..2.1.2..1.','...2..1..2...','..1...1...1..','.....111.....','....1.1.1....','......1......'],I,2,2,emis='12'); c.outline('#3f6a9c'); return c
def cookiebox():
    c=C(20,18); c.rect(3,7,14,8,'#d98a44'); c.rect(3,7,14,1,'#f4b868'); c.rect(3,14,14,1,'#8f4f2c'); c.rect(9,5,2,10,'#e0454e'); c.rect(3,10,14,2,'#e0454e'); c.ell(7.5,5,2,1.6,'#e0454e'); c.ell(12.5,5,2,1.6,'#e0454e'); c.outline(OUT); return c
def bird_bath(): return None
def bridge():
    """mostek poziomy; część tylna i przednia (balustrady) osobno"""
    W,H=112,64; deck=C(W,H); yy,xx=grid(deck); arcv=lambda x:-6*np.sin(np.pi*x/(W-1))
    off=arcv(xx); m=((yy-off)>=16)&((yy-off)<46); pl=(xx//6); v=.5+rng(4).rand(40)[pl%40]*.3-(yy-16)/140; v=np.where(xx%6==0,.05,v); v=np.where(xx%6==1,v+.15,v); deck.a[m]=ramp_map(v,WOOD,.1)[m]
    s=m&(noise2(W,H,7,3)>.66); shade_snow(deck,s,2); m2=((yy-off)>=46)&((yy-off)<51); deck.fill(m2,WOOD[1]); deck.fill(((yy-off)>=50)&((yy-off)<52),WOOD[0])
    def rail(base):
        c=C(W,H)
        for x in range(3,W,15): y=base+arcv(x); c.rect(x-1,y-15,4,16,WOOD[2]); c.rect(x-1,y-15,1,16,WOOD[4]); c.rect(x+2,y-15,1,16,WOOD[0])
        for x in range(W):
            y=base+arcv(x); c.rect(x,y-13,1,3,WOOD[3]); c.px(x,y-13,WOOD[4]); c.px(x,y-10,WOOD[0]); c.rect(x,y-6,1,2,WOOD[2]); 
            if (x*7+x//9)%23>5: c.px(x,y-14,SNOW[4]); 
            if (x//4)%5<3: c.px(x,y-15,SNOW[4])
        for x in range(3,W,15): y=base+arcv(x); shade_snow(c,c.m_ell(x+.5,y-15,3,2),2)
        for i in range(7): x0=3+i*15; garl(c,x0,base+arcv(x0)-9,x0+15,base+arcv(min(W-1,x0+15))-9,4,5,off=i)
        c.outline(OUT); return c
    return deck,rail(17),rail(50)
def crystal(k):
    c=C(30,30); I=['#2f6a9a','#5aa6d6','#9adcf4','#e4fbff']; r=rng(k+3)
    for i in range(3+k): 
        x=15+(i-(2+k)/2)*5; h=r.randint(7,16); t=(i-(2+k)/2)*2; p=[(x-2,25),(x-2.5+t*.6,25-h*.7),(x+t,25-h),(x+2.5+t*.6,25-h*.7),(x+2,25)]
        c.poly(p,I[1],e=True); c.line(x+2,24,x+2.5+t*.6,25-h*.7,I[0],e=True); c.line(x-1,24,x-1.5+t*.6,25-h*.7,I[3],e=True); c.line(x,24,x+t,25-h,I[2],e=True)
    drift(c,6,24,26,k+3,2.4); c.outline('#24406a'); return c
def campfire():
    c=C(36,24)
    for a in range(9): t=a/9*6.283; c.ell(18+13*np.cos(t),14+5.5*np.sin(t),3,2.4,STONE[1+a%3]); c.px(17+13*np.cos(t),12.6+5.5*np.sin(t),SNOW[4])
    c.ell(18,14,9,3.6,'#3a2a3a'); c.line(11,16,25,11,WOOD[2],3); c.line(11,11,25,16,WOOD[1],3); c.px(16,13,'#ff8a3a',e=True); c.px(20,14,'#ffb83e',e=True); c.outline(OUT); return c
def shadow(w,h):
    c=C(w,h); m=c.m_ell(w/2-.5,h/2-.5,w/2,h/2); c.fill(m,(24,28,72,95)); return c

def everything():
    A={}
    for k in('bakery','red','blue','plum','green','gold','wik','santa','cabin'): A['h_'+k]=house(k)
    for i,(h,w,s) in enumerate([(34,26,3),(50,36,5),(66,46,8),(82,54,11),(74,44,14)]): A[f'fir{i}']=conifer(h,w,s)
    A['tree']=town_tree()
    for i in range(3): A[f'bare{i}']=baretree(56+i*8,[4,9,15][i])
    A['bush0']=bush(1); A['bush1']=bush(4,True,30); A['bush2']=bush(8,False,20); A['rock0']=rock(20,2); A['rock1']=rock(30,5); A['stump']=stump(); A['logs']=logs()
    A['lamp1']=lamp(True); A['lamp0']=lamp(False); A['bench']=bench(); A['fence']=fence(3); A['fence1']=fence(1); A['vfence']=vfence(3)
    for i in range(5): A[f'gift{i}']=gift(i)
    A['giftpile']=giftpile()
    for i in range(3): A[f'stall{i}']=stall(i)
    A['well']=well(); A['sleigh']=sleigh(); A['sign']=signpost(); A['barrel']=barrel(); A['crate']=crate(); A['brazier']=brazier(); A['pole']=pole(); A['arch']=arch(); A['mailbox']=mailbox(); A['feeder']=feeder()
    for i in range(3): A[f'bellframe{i}'],A[f'bell{i}']=bell(i)
    A['pedestal1']=pedestal(True); A['pedestal0']=pedestal(False)
    for i in range(3): A[f'crystal{i}']=crystal(i)
    A['campfire']=campfire()
    for i in range(4): A[f'orn{i}']=ornament(i)
    A['star']=star_big(); A['flake']=snowflake_item(); A['cookies']=cookiebox()
    for i in range(3): A[f'floe{i}']=floe(i)
    A['bridge'],A['rail0'],A['rail1']=bridge()
    for f,c in enumerate(flame_frames()): A[f'flame{f}']=c
    for w,h in((22,8),(16,6),(40,12),(60,16),(120,26)): A[f'sh{w}']=shadow(w,h)
    return A
if __name__=='__main__':
    import sys
    P='/private/tmp/claude-501/s/947813750241/scratchpad/'
    A=everything()
    sheet([A[k] for k in A if k.startswith('h_')],4,scale=3).save(P+'h.png')
    sheet([A[k] for k in A if k[:3] in('fir','bar','tre') and k!='barrel'],9,scale=2).save(P+'t.png')
    sheet([A[k] for k in A if not k.startswith(('h_','fir','bare','tree','sh','flame'))],12,scale=2).save(P+'p.png')
