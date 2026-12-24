"""Mapy: podłoże malowane w całości (bez widocznych kafelków), rozmieszczenie obiektów i kolizje."""
from props import *
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
GS=4
SNOWG=['#a4b5de','#b9c8e9','#ccd8f2','#dde6f8','#ebf1fc','#f6f9ff']
PATH=['#7a7f9f','#8f95b3','#a2a8c4','#b6bcd4','#cdd2e4']
TRAIL=['#8d9ac6','#a0add4','#b2bfe0','#c4cfea']
def spline(p,n=24):
    p=[p[0]]+list(p)+[p[-1]]; out=[]
    for i in range(1,len(p)-2):
        a,b,c,d=[np.array(q,float) for q in p[i-1:i+3]]
        for k in range(n): t=k/n; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(np.array(p[-2],float)); return out
def strokes(W,H,lines):
    """odległość ze znakiem od wstęg: <0 w środku"""
    im=Image.new('1',(W,H),0); D=ImageDraw.Draw(im); res=np.full((H,W),1e9)
    for pts,w in lines:
        im=Image.new('1',(W,H),0); D=ImageDraw.Draw(im); s=spline(pts); D.line([tuple(q) for q in s],fill=1,width=1)
        for q in s: D.point(tuple(q),fill=1)
        res=np.minimum(res,edt(~np.array(im))-w/2)
    return res
def ell_d(W,H,cx,cy,rx,ry):
    y,x=np.mgrid[0:H,0:W]; return (np.hypot((x-cx)/rx,(y-cy)/ry)-1)*min(rx,ry)
def base_snow(c,seed,cols=SNOWG,dark=0):
    W,H=c.w,c.h; n=fbm(W,H,90,seed,4); n2=noise2(W,H,18,seed+3)
    v=.62+(n-.5)*1.15+(n2-.5)*.18-dark; c.a[:]=ramp_map(np.clip(v,0,1),cols,.3)
    r=rng(seed); 
    for i in range(W*H//1500):       # fałdki nawiane wiatrem
        x,y,L=r.randint(0,W),r.randint(2,H-2),r.randint(3,9); 
        for k in range(L): c.px(x+k,y-(1 if 1<k<L-2 else 0),cols[-1]); c.px(x+k,y+1-(1 if 1<k<L-2 else 0),cols[1])
    for i in range(W*H//5200):       # kępki trawy spod śniegu
        x,y=r.randint(4,W-6),r.randint(6,H-4)
        for dx,h in((0,2),(2,3),(4,2)): 
            for k in range(h): c.px(x+dx,y-k,['#6f86a8','#7f9c9c','#97b0a8'][min(k,2)])
def softshadow(c,m,t=.2,col='#4a5a9e'):
    c.a[m,:3]=(c.a[m,:3]*(1-t)+np.array(rgb(col)[:3])*t).astype(np.uint8)
def cobble(c,d,seed):
    W,H=c.w,c.h; n=noise2(W,H,7,seed)*7+noise2(W,H,22,seed+1)*7; e=d+n-7
    m=e<0; lay=C(W,H); stones(lay,np.ones((H,W),bool),PATH,10,seed,'#6d7296',.72)
    c.fill((e<3.2)&(e>=0),SNOWG[1]); c.a[m]=lay.a[m]
    sn=m&((fbm(W,H,34,seed+7)+np.clip((e+9)/9,0,1)*.32)>.66); k=C(W,H); k.a[:]=ramp_map(np.clip(.65+(noise2(W,H,11,seed)-.5)*.8,0,1),SNOWG[1:],.3); c.a[sn]=k.a[sn]
    c.fill(np.roll(sn,1,0)&m&~sn,'#7f86aa'); return m
def trail(c,d,seed):
    W,H=c.w,c.h; e=d+noise2(W,H,6,seed)*6+noise2(W,H,20,seed+1)*8-7; m=e<0
    v=.5+(fbm(W,H,9,seed)-.5)*1.3-np.clip(-e/14,0,.25); k=ramp_map(np.clip(v,0,1),TRAIL,.3); c.a[m]=k[m]
    c.fill((e<2)&(e>=0),SNOWG[5]); c.fill(np.roll(m,-1,0)&~m,SNOWG[0]); r=rng(seed); ys,xs=np.where(e<-5)
    for i in range(len(ys)//120): j=r.randint(len(ys)); x,y=xs[j],ys[j]; c.rect(x,y,3,2,TRAIL[0]); c.rect(x,y+2,3,1,SNOWG[4])
    return m
def ice(c,d,seed):
    W,H=c.w,c.h; e=d+noise2(W,H,16,seed)*7-3.5; m=e<0; y,x=np.mgrid[0:H,0:W]
    I=['#5a88c4','#6f9fd6','#86b6e4','#a2ceef','#c4e4f8']
    g=np.sin((x*.8+y*1.5)/19)+.6*np.sin((x*.8+y*1.5)/7.3+2); v=.42+.18*(g>1.1)+.1*(g>1.4)+(fbm(W,H,40,seed)-.5)*.6-np.clip((e+10)/10,0,1)*.22
    c.a[m]=ramp_map(np.clip(v,0,1),I,.2)[m]
    up=m&~np.roll(m,6,0); c.fill(up,'#7f93c8'); c.fill(m&~np.roll(m,3,0),'#a9bbe2'); c.fill(m&~np.roll(m,1,0),SNOWG[5]); c.fill(m&np.roll(up,1,0)&~up,'#4a74b4')
    c.fill(m&~np.roll(m,-2,0),'#cfe6f8'); r=rng(seed); ys,xs=np.where(e<-14)
    for i in range(7):               # pęknięcia
        j=r.randint(len(ys)); px,py=xs[j],ys[j]; a=r.uniform(0,6.28)
        for s in range(r.randint(4,9)):
            nx,ny=px+np.cos(a)*7,py+np.sin(a)*4; l=c.m_line(px,py,nx,ny)&(e<-8); c.fill(l,'#dcf0fc'); c.fill(np.roll(l,1,0)&(e<-8)&~l,'#5f90cc'); px,py=nx,ny; a+=r.uniform(-.8,.8)
    for i in range(9):               # ślady łyżew
        j=r.randint(len(ys)); cx,cy=xs[j],ys[j]; R=r.randint(12,34); a0=r.uniform(0,6.28)
        for t in np.arange(0,1.6,1/R): 
            qx,qy=int(cx+R*np.cos(a0+t)),int(cy+R*.5*np.sin(a0+t))
            if 0<=qx<W and 0<=qy<H and e[qy,qx]<-9: c.px(qx,qy,'#d4ebfa')
    s=(e<-2)&(noise2(W,H,24,seed+5)>.80); k=np.array(ramp_map(np.clip(.7+(noise2(W,H,9,seed)-.5),0,1),SNOWG[2:],.3)); c.a[s]=k[s]; return m,e
COL={'fir0':(16,7),'fir1':(20,8),'fir2':(26,10),'fir3':(32,11),'fir4':(26,10),'bare0':(12,7),'bare1':(12,7),'bare2':(14,8),'bush0':(24,8),'bush1':(28,8),'bush2':(18,7),'rock0':(20,8),'rock1':(30,10),'stump':(18,9),'logs':(36,12),
 'lamp0':(10,6),'lamp1':(10,6),'bench':(38,10),'fence':(54,7),'fence1':(22,7),'vfence':(6,46),'stall0':(72,24),'stall1':(72,24),'stall2':(72,24),'well':(38,18),'sleigh':(58,16),'sign':(10,7),'barrel':(18,9),'crate':(22,10),'brazier':(16,9),'pole':(6,5),'mailbox':(12,6),'feeder':(10,6),
 'bellframe0':(24,7),'bellframe1':(32,8),'bellframe2':(40,8),'pedestal1':(24,12),'crystal0':(14,6),'crystal1':(18,7),'crystal2':(20,7),'campfire':(28,13),'tree':(44,24),'giftpile':(44,14)}
class Map:
    def __init__(s,name,w,h): s.name,s.w,s.h=name,w,h; s.o=[]; s.solid=np.zeros((h//GS,w//GS),np.uint8); s.zone=np.zeros((h//GS,w//GS),np.uint8); s.extra={}
    def add(s,k,x,y,**e): s.o.append(dict(s=k,x=int(x),y=int(y),**e)); 
    def rect(s,x,y,w,h,v=1): s.solid[max(0,round(y/GS)):max(0,round((y+h)/GS)),max(0,round(x/GS)):max(0,round((x+w)/GS))]=v
    def down(s,m): return m[GS//2::GS,GS//2::GS][:s.h//GS,:s.w//GS]
    def finish(s,sprites):
        for o in s.o:
            sp=sprites.get(o['s'])
            if o.get('nc'): continue
            if sp is not None and 'fp' in sp.meta: fx,fy,fw,fh=sp.meta['fp']; s.rect(o['x']+fx-sp.w/2,o['y']-(170-fy)+0,fw,fh-2)
            elif o['s'] in COL: w,h=COL[o['s']]; s.rect(o['x']-w/2,o['y']-h,w,h)
        def rle(a):
            a=a.ravel(); out=[]; i=0; ch=np.flatnonzero(np.diff(a))+1; st=np.concatenate([[0],ch,[len(a)]]); return [[int(a[st[k]]),int(st[k+1]-st[k])] for k in range(len(st)-1)]
        flat=lambda q:[v for p in q for v in p]
        return dict(name=s.name,w=s.w,h=s.h,gs=GS,objs=sorted(s.o,key=lambda o:o['y']),solid=flat(rle(s.solid)),zone=flat(rle(s.zone)),**s.extra)
def shadows(c,M,sp):
    for o in M.o:
        k=o['s']; x,y=o['x'],o['y']
        if k.startswith('h_'):
            fx,_,fw,_=sp[k].meta['fp']; x0=x+fx-sp[k].w/2; softshadow(c,c.m_poly([(x0-3,y-2),(x0+fw+3,y-2),(x0+fw+20,y+5),(x0+fw+16,y+9),(x0+8,y+7)])|c.m_poly([(x0+fw,y-30),(x0+fw+26,y-14),(x0+fw+20,y+5),(x0+fw,y)]),.34)
        elif k[:3]=='fir' or k=='tree': w=sp[k].w-18 if k!='tree' else 120; softshadow(c,c.m_ell(x+w*.1,y-1,w*.52,w*.17),.36)
        elif k in COL and not o.get('nc'): w=COL[k][0]; softshadow(c,c.m_ell(x+2,y-2,w*.62+2,max(3,w*.17)),.28)
def scatter(M,allow,seed,n,mind,kinds,block=None):
    r=rng(seed); pts=[]; H,W=allow.shape
    for i in range(n*30):
        x,y=r.randint(0,W),r.randint(0,H)
        if not allow[y,x]: continue
        if any((x-a)**2+((y-b)*1.35)**2<mind*mind for a,b in pts): continue
        k=kinds[r.randint(len(kinds))]
        if block is not None:         # niskie drzewka tam, gdzie wysokie zasłaniałyby ścieżkę
            up=lambda q:any(block[max(0,y-q+j),x] for j in range(0,q-8,6))
            if up(74): k='fir2' if not up(58) else 'fir1' if not up(42) else 'fir0'
        pts.append((x,y)); M.add(k,x,y)
        if len(pts)>=n: break
    return pts

def town(sp):
    W,H=1408,1056; c=C(W,H); M=Map('town',W,H); base_snow(c,11); yy,xx=np.mgrid[0:H,0:W]
    river=[(1140,-30),(1112,140),(1078,300),(1094,450),(1100,600),(1076,760),(1012,900),(984,1090)]
    rd=strokes(W,H,[(river,58)])+noise2(W,H,20,5)*10-5
    pond=np.minimum(ell_d(W,H,262,880,128,74),ell_d(W,H,350,912,74,46))
    # drogi
    pl=ell_d(W,H,690,585,196,128)
    roads=strokes(W,H,[([(690,470),(660,400),(560,372),(411,366),(300,400),(240,500),(150,520)],24),([(560,372),(640,340),(780,345),(850,350)],20),([(860,600),(960,602),(1100,602),(1240,604),(1322,560),(1330,420),(1326,300),(1322,100)],28),([(540,640),(440,690),(330,740),(270,790)],22),([(600,905),(612,840),(660,700)],24),([(612,840),(760,800),(880,800),(908,858)],20),([(330,740),(250,720),(214,700)],18),([(1322,560),(1262,450)],18)])
    tr=strokes(W,H,[([(411,366),(500,392),(560,300),(520,236),(440,214)],16),([(214,700),(120,660),(86,600),(150,520)],14),([(270,960),(330,1000),(420,1000),(520,960),(600,908)],16),([(1240,604),(1230,720),(1290,820),(1330,930)],18),([(908,858),(1010,790)],1) if False else ([(880,800),(800,900),(810,980),(700,1000),(600,908)],14)])
    mt=trail(c,tr,31); d=np.minimum(pl,roads); mp=cobble(c,d,21)
    # kamienny krąg przy choince
    ring=abs(ell_d(W,H,690,580,70,40)); m=(ring<3)&(ell_d(W,H,690,580,70,40)<9); lay=C(W,H); stones(lay,m,['#8a7f9a','#a69ab0','#c2b6c6','#dcd2da'],9,9,'#6d6688'); c.a[m]=lay.a[m]; c.fill(ell_d(W,H,690,580,66,37)<0,SNOWG[4]); k=ell_d(W,H,690,580,66,37)<0; q=ramp_map(np.clip(.7+(noise2(W,H,12,2)-.5)*.8,0,1),SNOWG[2:],.3); c.a[k]=q[k]
    ic,ie=ice(c,pond,41)
    # rzeka: przezroczysty wycinek, pod nim animowana woda
    bank=(rd<0); face=bank&~np.roll(bank,9,0); shelf=(rd<9+0*xx)&(rd>=0)
    I=ramp_map(np.clip(.5+(noise2(W,H,8,8)-.5)*1.2,0,1),['#9fbbe4','#b9d2f0','#d3e6f8','#eaf5fd'],.2); s2=(rd>-7-6*noise2(W,H,13,9))&(rd<0); c.a[bank]=0; c.a[s2]=I[s2]; c.fill(s2&(np.roll(bank&~s2,-1,1)|np.roll(bank&~s2,1,1)|np.roll(bank&~s2,-1,0)),'#7fa6da'); c.fill(face&~s2,'#4a5a94')
    lip=(rd>=0)&(rd<5); c.a[lip]=ramp_map(np.clip(.95-noise2(W,H,6,3)*.3,0,1),SNOWG[2:],.2)[lip]; c.fill((rd>=0)&(rd<1.2),'#8fa5d8')
    # --- obiekty
    A=M.add
    A('h_bakery',440,360,id='bakery'); A('h_blue',652,322); A('h_red',868,330); A('h_plum',196,470); A('h_gold',176,682); A('h_santa',880,850,id='santahouse'); A('h_wik',600,898,id='home'); A('h_green',1240,440,id='lamphouse')
    A('tree',690,584,id='tree')
    A('stall0',536,540); A('stall1',534,648); A('stall2',846,536); A('sleigh',868,694); A('brazier',612,676,id='fire'); 
    for x,y in((604,500),(776,500),(604,716),(780,716)): A('bench',x,y) if y>600 else None
    for x,y in((588,478),(792,478),(740,722),(560,716)): A('lamp1',x,y)
    for i,(x,y) in enumerate([(975,578),(1196,582),(1356,430),(398,676),(318,452)]): A('lamp0',x,y,id=f'lamp{i}')
    for x,y in((564,916),(836,866),(1286,456),(480,372),(760,352)): A('lamp1',x,y)
    poles=[(556,498),(626,462),(754,462),(824,496),(806,716),(560,694)]; 
    for x,y in poles: A('pole',x,y)
    M.extra['wires']=[dict(a=[poles[i][0],poles[i][1]-56],b=[poles[j][0],poles[j][1]-56],g=3) for i,j in((0,1),(2,3),(3,4),(5,0))]+[dict(a=[626,406],b=[754,406],g=3)]
    pp=[(196,800),(330,806),(424,872),(150,948)]
    for x,y in pp: A('pole',x,y)
    M.extra['wires']+=[dict(a=[pp[i][0],pp[i][1]-56],b=[pp[j][0],pp[j][1]-56],g=2) for i,j in((0,1),(1,2))]
    A('well',500,452,id='well'); A('sign',930,634,id='sign'); A('arch',1322,190,nc=1); M.rect(1276,180,14,10); M.rect(1354,180,14,10); A('mailbox',658,908,id='mail'); A('snowmanspot',180,830,nc=1) if False else None
    A('barrel',520,368); A('crate',366,372); A('barrel',470,560); A('crate',478,664); A('crate',904,560); A('barrel',778,330); A('logs',952,850); A('logs',1176,452); A('logs',536,890); A('feeder',1268,730,id='feeder'); A('giftpile',950,870,nc=0) if False else None
    A('bench',470,770); A('bench',420,960); A('bench',1160,650)
    for x,y in((40,430),(96,430)): pass
    for x in(520,576,632,688): A('fence',x-190,300) if x<600 else None
    for x,y in((704,884),(500,884)): A('fence',x,y)
    for x,y in((100,726),(252,724),(118,512),(278,512)): A('fence',x,y)
    for x,y in((1156,492),(1300,482)): A('fence1',x,y)
    for k,x,y in(('bush0',560,348),('bush1',742,328),('bush0',770,380),('bush2',960,340),('bush1',946,376),('bush0',300,356),('bush1',676,866),('bush0',528,860),('bush1',786,858),('bush2',980,800),('bush1',1150,540),('bush0',1168,700),('bush2',1370,560),('bush0',440,740),('bush1',100,560),('bush0',430,430),('bush2',930,560),('bush1',960,680),('bush0',740,812),('bush2',560,800),('bush1',470,830),
        ('rock0',1040,520),('rock1',1160,300),('rock0',1034,700),('rock1',960,980),('rock0',1130,800),('rock0',110,820),('rock1',420,820),('rock0',1030,220)): A(k,x,y)
    for k,x,y in(('bare0',330,560),('bare1',420,600),('bare2',960,460),('bare0',500,800),('bare1',760,950),('bare2',1200,820),('bare0',1010,400),('bare1',330,650),('bare2',66,530)): A(k,x,y)
    for k,x,y in(('fir2',280,300),('fir3',330,260),('fir1',540,262),('fir2',750,276),('fir3',970,300),('fir1',1000,340),('fir2',356,620),('fir3',90,780),('fir4',60,850),('fir1',700,960),('fir2',500,1000),('fir3',920,960),('fir4',860,990),('fir1',1032,722),('fir2',980,740),('fir3',1180,380),('fir4',1150,420),('fir1',1200,900),('fir3',1370,700),('fir2',1380,640),('fir0',400,520),('fir0',900,460),('fir1',930,430),('fir0',760,880),('fir3',1200,1000),('fir2',1260,980),('fir0',1160,930),('fir4',440,170),('fir2',380,190),('fir0',640,760),('fir2',1290,350),('fir1',1370,330),('fir4',1250,260)): A(k,x,y)
    # obwódka z lasu
    e=np.minimum(np.minimum(xx-0,W-xx),np.minimum((yy-150)*1.0,(H-yy)*1.0+0)); clear=(roads>26)&(tr>18)&(rd>12)&(pond>24)
    bord=(e<46+18*noise2(W,H,60,4))&clear; M.extra['deep']=0
    scatter(M,bord,77,210,25,['fir2','fir3','fir4','fir1','fir3','fir4'],(tr<6)|(roads<6))
    M.solid|=M.down(((e<30)&clear)|((e<8)))
    M.solid|=M.down(yy<150).astype(np.uint8); M.solid[M.down((roads<4)&(yy>84)&(yy<200)&(xx>1200))]=0
    M.solid|=M.down((rd<6)).astype(np.uint8)
    # mostek
    M.rect(1040,580,112,38,0); M.rect(1036,572,122,8,1); M.rect(1036,618,122,8,1)
    M.extra['bridge']=[1099,632]
    M.zone[M.down(mt)]=1; M.zone[M.down(mp)]=2; M.zone[M.down(ie<-7)]=3; M.zone[M.down(rd<0)]=5
    M.rect; z=M.zone; z[round(580/GS):round(620/GS),round(1040/GS):round(1152/GS)]=4
    shadows(c,M,sp); return c,M

def forest(sp):
    W,H=1120,864; c=C(W,H); M=Map('forest',W,H); base_snow(c,51,dark=.10); yy,xx=np.mgrid[0:H,0:W]
    main=[([(210,900),(214,800),(236,700),(300,640)],30),([(300,640),(420,590),(500,480),(470,370),(400,290),(450,190),(570,160),(690,200),(730,300)],28),([(730,300),(830,360),(860,470),(830,570),(850,660)],28),([(300,640),(200,560),(130,470),(150,370)],24),([(500,480),(620,520),(690,570),(700,640)],22)]
    d=strokes(W,H,[(a,w+14) for a,w in main]); gl=np.minimum.reduce([ell_d(W,H,300,640,74,46),ell_d(W,H,150,350,64,44),ell_d(W,H,870,690,120,76),ell_d(W,H,640,640,86,58),ell_d(W,H,730,290,54,38)])
    mt=trail(c,np.minimum(strokes(W,H,[(a,w-10) for a,w in main]),gl+26),61)
    pd=ell_d(W,H,640,668,1,1)*0+ell_d(W,H,452,734,60,34); ic,ie=ice(c,pd,71)
    walk=np.minimum(np.minimum(d-4,gl),pd+2 if False else 1e9)
    A=M.add
    A('h_cabin',640,622,id='cabin'); A('campfire',604,676,id='fire2'); A('logs',716,656); A('bench',560,664); A('stump',330,604,id='owlstump'); A('sign',256,768)
    for i,(x,y) in enumerate([(800,668),(868,650),(942,672)]): A(f'bellframe{[1,2,0][i]}',x,y,id=f'bell{i}')
    A('pedestal1',870,724,id='pedestal')
    for k,x,y in(('crystal0',268,690),('crystal1',476,580),('crystal0',520,420),('crystal2',376,300),('crystal0',500,140),('crystal1',640,150),('crystal0',780,300),('crystal2',890,440),('crystal0',804,560),('crystal1',960,710),('crystal2',776,716),('crystal0',110,350),('crystal1',194,340),('crystal0',196,740),('rock1',356,664),('rock0',284,590),('rock0',466,322),('rock1',664,262),('rock0',890,560),('bush0',560,560),('bush2',720,600),('bush1',190,400),('stump',950,650),('logs',120,390),('bush1',820,740),('lamp1',580,612),('bush0',336,690)): A(k,x,y)
    allow=(walk>9)&(pd>14)
    near=allow&(walk<34); scatter(M,near,5,170,21,['fir2','fir3','fir4','fir1','fir4','fir2','fir1'],walk<0); scatter(M,allow&(walk>=30),6,230,25,['fir3','fir4','fir2','fir3','bare2'],walk<0)
    M.solid|=M.down(walk>3).astype(np.uint8); M.solid[:1]=1; M.solid[:, :2]=1; M.solid[:, -2:]=1
    M.zone[M.down(mt)]=1; shadows(c,M,sp)
    y=np.clip(walk/46,0,1); c.a[...,:3]=(c.a[...,:3]*(1-.28*y[...,None])).astype(np.uint8)
    return c,M

def bakery_room(sp):
    W,H=320,232; c=C(W,H,'#0f0d1c'); M=Map('bakery',W,H); L,R,T,B=24,296,20,208; WY=88
    planks(c,c.m_rect(L,WY,R-L,B-WY),['#5a3638','#744842','#8e5c4a','#a87254','#c08a62'],9,3)
    plaster(c,c.m_rect(L,T,R-L,WY-T),['#8f5a50','#b57a60','#d39a74','#e6b88a','#f2d0a4'],4); planks(c,c.m_rect(L,62,R-L,WY-62),WOOD,6,5,True); beam(c,L,62,R,62,4); beam(c,L,T+3,R,T+3,7)
    for x in(L+3,118,206,R-3): beam(c,x,T,x,WY,5)
    c.rect(L,WY,R-L,3,'#4a2f33'); softshadow(c,c.m_rect(L,WY+3,R-L,7),.35,'#2a1838')
    # piec
    m=c.m_rect(38,30,70,60)|c.m_ell(73,34,35,14); yy,xx=np.mgrid[0:H,0:W]; row=yy//6; xo=xx+(row%2)*5; v=.55+rng(2).rand(60,60)[row%60,(xo//10)%60]*.35-(xx-38)/70*.3; v=np.where(yy%6==0,.05,v); v=np.where(xo%10==0,.1,v); c.a[m]=ramp_map(v,['#4a2838','#7a3f45','#a05a52','#bd7a64','#d69a7c'],.05)[m]; c.rect(56,T,34,12,'#7a3f45'); planks(c,c.m_rect(56,T,34,12),['#4a2838','#7a3f45','#a05a52','#bd7a64'],6,2)
    a=c.m_rect(54,56,38,24)|c.m_ell(72.5,57,19,13); c.fill(a,'#2a1828'); c.fill((c.m_rect(57,58,32,22)|c.m_ell(72.5,58,16,10)),'#5a2028',e=True)
    y2=ramp_map(np.clip(1-(80-yy)/30-abs(xx-72)/40,0,1),['#6a2430','#b0402e','#f07a30','#ffc04a'],.4); q=c.m_rect(57,62,32,18)|c.m_ell(72.5,62,16,10); c.a[q]=y2[q]; c.e[q]=y2[q]
    c.rect(50,80,46,4,STONE[3]); c.rect(50,83,46,2,STONE[1]); c.rect(44,48,58,3,STONE[2]); c.rect(44,48,58,1,STONE[4]) if False else None
    c.rect(32,88,82,5,STONE[2]); c.rect(32,88,82,1,STONE[4]); c.rect(32,92,82,1,STONE[0])
    # okno z nocą
    window(c,136,28,50,28,cross=False,sill=False); n=ramp_map(np.clip(.2+(yy-28)/34,0,1),['#1b2350','#2a3a78','#45609f'],.4); m=c.m_rect(136,28,50,28); c.a[m]=n[m]; c.e[m]=0
    for x,y in((144,33),(152,40),(160,31),(171,37),(180,33),(166,45),(147,47)): c.px(x,y,'#ffffff')
    c.poly([(136,56),(136,50),(150,47),(166,52),(186,48),(186,56)],'#cfdcf6'); c.rect(154,46,5,6,'#5a3a4a'); c.poly([(152,46),(156.5,42),(161,46)],'#e9f0fb'); c.px(156,48,'#ffd76a',e=True); c.rect(160,28,2,28,WOOD[1]); c.rect(133,56,56,3,WOOD[3]); c.rect(133,58,56,1,WOOD[0])
    for s in range(24): t=int(9*(1-(s/26)**2)); c.rect(134,26+s,t,1,'#c9485a' if s%6<4 else '#e8808a'); c.rect(188-t,26+s,t,1,'#b03a50' if s%6<4 else '#e8808a')
    c.meta['lights']=[]
    # półki z pieczywem
    pr={'a':'#d98a44','b':'#f4b868','c':'#8f4f2c','w':'#fff6e6','r':'#e0454e','g':'#5fa06a','y':'#ffd76a','l':'#8db7d8'}
    G=[['.bbb.','baaab','caaac'],['.bb.','bbbb','aaaa','cccc'],['..b..','.bab.','baaab','ccccc'],['.w.w.','bbbbb','caaac'],['bb.bb','a.b.a','ab.ba','.aaa.'],['.r.','www','lll','lll'],['.y.','ggg','ggg']]
    for sy in(44,60):
        c.rect(214,sy,74,3,WOOD[4]); c.rect(214,sy+2,74,1,WOOD[0]); softshadow(c,c.m_rect(214,sy+3,74,3),.3,'#3a1828')
        for i in range(11): t=G[(i*3+sy)%len(G)]; c.art(t,pr,216+i*6+(i//4),sy-len(t))
    garl(c,L+4,27,118,27,7,6); garl(c,118,27,206,27,5,6,off=1); garl(c,206,27,R-4,27,7,6,off=3)
    # dywan
    m=c.m_ell(150,160,56,26); c.fill(m,'#7f2140'); c.fill(c.m_ell(150,160,53,24),'#b03048'); c.fill(c.m_ell(150,160,45,19),'#fff0dc'); c.fill(c.m_ell(150,160,42,17),'#c9485a'); 
    for t in range(16): c.art(['.1.','111','.1.'],{'1':'#fff0dc'},149+34*np.cos(t*.3927),159+12*np.sin(t*.3927))
    c.art(['....1....','.1..1..1.','..1.1.1..','...111...','111111111','...111...','..1.1.1..','.1..1..1.','....1....'],{'1':'#fff0dc'},146,156)
    # ściany boczne i wyjście
    c.rect(0,0,L,H,'#0f0d1c'); c.rect(R,0,30,H,'#0f0d1c'); c.rect(0,B,W,40,'#0f0d1c'); c.rect(0,0,W,T,'#0f0d1c'); c.rect(L-4,T-4,R-L+8,4,DWOOD[2]); c.rect(L-4,T-4,4,B-T+8,DWOOD[2]); c.rect(R,T-4,4,B-T+8,DWOOD[2]); c.rect(L-4,B,R-L+8,4,DWOOD[2]); c.rect(L-4,T-4,R-L+8,1,DWOOD[4])
    c.rect(138,B-2,26,8,'#8e5c4a'); c.rect(136,B-6,30,6,'#5f7a5a'); c.rect(138,B-5,26,4,'#8aa87a'); c.rect(136,B,2,6,DWOOD[4]); c.rect(164,B,2,6,DWOOD[4]); c.rect(139,B+3,24,3,'#cfe0ff')
    # lada
    A=M.add; ct=C(110,54); planks(ct,ct.m_rect(4,22,102,28),WOOD,6,3,True); ct.rect(2,16,106,7,WOOD[4]); ct.rect(2,22,106,2,WOOD[0]); ct.rect(4,48,102,2,WOOD[0]); 
    for i,t in enumerate([G[0],G[2],G[4],G[1],G[3],G[0],G[2]]): ct.art(t,pr,8+i*8,17-len(t))
    ct.rect(70,5,30,12,'#c8dcf0'); ct.rect(71,6,28,10,'#fff6e6'); 
    for i in range(3): ct.art(['.rrr.','wwwww','bbbbb'],pr,73+i*9,12)
    ct.rect(70,4,30,1,'#ffffff'); garl(ct,5,27,55,27,5,6); garl(ct,55,27,105,27,5,6,off=2); wreath(ct,55,39,6); ct.outline(OUT)
    tb=C(52,40); tb.ell(26,15,22,8,WOOD[1]); tb.ell(26,13,22,8,WOOD[4]); tb.ell(26,13,18,6,'#fff0dc'); tb.ell(26,13,15,4.6,'#e8c9c0') ; tb.rect(24,22,5,12,WOOD[2]); tb.rect(19,33,15,2,WOOD[1]); tb.rect(18,7,6,6,'#c9485a'); tb.rect(24,8,2,3,'#c9485a'); tb.rect(18,7,6,1,'#5a2a28'); tb.art(G[2],pr,30,8); tb.rect(26,3,2,7,'#fff6e6'); tb.rect(26,0,2,3,'#ffc04a',e=True); tb.meta['lights']=[(27,2,'candle')]; tb.outline(OUT)
    st=C(20,22); st.ell(10,8,7.5,3.4,'#c9485a'); st.ell(10,7,7,3,'#e8808a'); 
    for q in(4,14): st.rect(q,9,2,10,WOOD[2])
    st.rect(9,11,2,9,WOOD[1]); st.outline(OUT)
    sk=C(26,28); sk.ell(13,18,9.5,8,'#d8c4a4'); sk.ell(12,17,8,6.8,'#efe0c4'); sk.rect(9,5,8,6,'#e2d0b0'); sk.rect(8,9,10,2,'#a8704a'); sk.ell(13,5,4.5,2,'#ffffff'); sk.outline(OUT)
    pc=conifer(58,40,21,0,9,GREEN,False); cx=pc.w//2; Bb=pc.h-4; pc.rect(cx-6,Bb-9,13,11,'#b03048'); pc.rect(cx-7,Bb-10,15,3,'#e06a5c'); r=rng(9); pc.meta['bulbs']=[]
    for k in range(5):
        for i in range(3+(4-k)): 
            n=2+(4-k); u=i/max(1,n)*2-1; bx=int(cx+u*(18-3.6*k)); byy=int(Bb-14-k*9+(1-u*u)*3); pc.meta['bulbs'].append((bx,byy,(i+k)%5))
    pc.blit(star_small(),cx-6,Bb-66)
    sp.update(counter=ct,rtable=tb,stool=st,flour=sk,potted=pc)
    A('counter',228,150); A('rtable',74,164); A('stool',46,170); A('stool',104,172); A('flour',44,112); A('flour',62,108); A('potted',264,206,nc=1)
    s=M.solid; s[:]=1; M.rect(L+2,WY+8,R-L-4,B-WY-10,0); M.rect(140,B-6,22,16,0)
    for x,y,w,h in((172,128,112,22),(54,146,40,18),(38,162,16,8),(96,164,16,8),(32,98,42,14),(248,192,30,14),(32,88,82,8)): M.rect(x,y,w,h)
    M.rect(284,100,14,30,0) if False else None
    M.zone[:]=4; M.extra['lamps']=[[73,68,90,'fire'],[161,92,70,'lamp'],[228,120,80,'lamp']]
    return c,M
def star_small():
    c=C(14,14); c.art(['.....1.....','....121....','....121....','11112221111','.122222221.','..1222221..','..1222221..','.112212211.','.121...121.'],{'1':'#ffc83e','2':'#ffec9a'},1,1,emis='12'); return c

if __name__=='__main__':
    P='/private/tmp/claude-501/s/947813750241/scratchpad/'
    sp=everything(); r,m3=bakery_room(sp)
    def comp(c,M,f,wires=0):
        o=C(c.w,c.h,'#2a4a8a'); o.blit(c,0,0)
        if M.name=='town': 
            for k in('bridge','rail0','rail1'): o.blit(sp[k],1099-56,632-64)
        for q in sorted(M.o,key=lambda q:q['y']):
            s=sp[q['s']]; by=s.meta.get('by',int(np.where(s.op)[0].max())); o.blit(s,q['x']-s.w//2,q['y']-by)
        J=M.finish(sp); sol=np.kron(M.solid,np.ones((GS,GS),np.uint8)).astype(bool)[:c.h,:c.w]
        o.save(P+f); softshadow(o,sol,.5,'#ff0000'); o.save(P+'c_'+f)
    t,m1=town(sp); comp(t,m1,'town.png'); f,m2=forest(sp); comp(f,m2,'forest.png'); comp(r,m3,'room.png')
