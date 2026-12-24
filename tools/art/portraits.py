"""Portrety do okien dialogowych, 64x64."""
from chars import *
from npcs import FOLK, GRN, NAVY
SKN=['#c9805f','#e3a283','#f4c3a3','#fcdcc2','#ffeedd']
W=64
def bg(seed,a=('#1b2350','#25306a','#33428a','#4a5aa6'),warm='#f2b45a'):
    c=C(W,W); y,x=np.mgrid[0:W,0:W]
    v=.15+.75*(1-((x-20)**2+(y-22)**2)**.5/62); c.a[:]=ramp_map(v,a)
    r=rng(seed)
    for i in range(9):
        cx,cy,rr=r.randint(2,62),r.randint(2,44),r.randint(1,4)
        c.ell(cx,cy,rr,rr,rgb(mix(warm,a[2],.45+.3*r.rand())))
        if rr>1: c.ell(cx-.5,cy-.5,rr-1,rr-1,rgb(mix(warm,a[3],.25+.3*r.rand())))
    for i in range(14): c.px(r.randint(0,64),r.randint(0,64),'#cfdcff')
    return c
def strands(c,m,cols,freq=.9,wave=2.2,wl=8,seed=0,lit=0,dirx=1):
    y,x=np.mgrid[0:c.h,0:c.w]
    xs=np.where(m,x,np.nan)
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore')
        l=np.nanmin(xs,1,keepdims=True); r=np.nanmax(xs,1,keepdims=True)
    u=np.nan_to_num((x-l)/np.maximum(r-l,1))
    ph=x+wave*np.sin(y/wl+seed)
    v=.5+.20*np.sin(ph*freq+seed)+.14*np.sin(ph*freq*2.3+y*.12+seed*2)+(.5-u)*.35*dirx+lit
    v+=.12*np.sin(y/5+seed)
    img=ramp_map(np.clip(v,0,1),cols,.1); c.a[m]=img[m]
def face(c,cx=32,cy=33,rx=12.5,ry=14.5,sk=SKN,chin=0):
    m=c.m_ell(cx,cy-2,rx,ry-2)|c.m_poly([(cx-rx+1,cy),(cx+rx-1,cy),(cx+6,cy+ry-1+chin),(cx+3,cy+ry+chin),(cx-3,cy+ry+chin),(cx-6,cy+ry-1+chin)])
    c.fill(m,sk[3]); c.fill(m&~np.roll(m,-3,1),sk[2]); c.fill(m&~np.roll(m,-1,1),sk[1])
    c.fill(m&~np.roll(m,-1,0)&c.m_rect(0,cy+4,64,40),sk[2])
    c.fill(m&c.m_ell(cx-4,cy-7,6,4),sk[4])
    return m
def eye(c,x,y,iris=('#3f5c55','#6f9384','#a9cdb6'),joy=False,lash='#3a2838',w=5):
    if joy:
        for i,(dx,dy) in enumerate([(0,3),(1,2),(2,1),(3,2),(4,3)]): c.px(x+dx,y+dy,lash)
        c.px(x+1,y+1,lash) if False else None; return
    c.rect(x,y+1,w,4,'#fffaf4'); c.rect(x+1,y+1,3,4,iris[0]); c.rect(x+1,y+3,3,2,iris[1]); c.px(x+2,y+4,iris[2])
    c.rect(x+2,y+2,1,1,'#1e1826'); c.px(x+1,y+1,'#ffffff') ; c.px(x+3,y+3,iris[2])
    c.rect(x,y,w,1,lash); c.px(x,y+1,lash) ; c.px(x+w-1,y+5,'#c9967e'); c.rect(x+1,y+5,3,1,'#e0aa8e')
def lash(c,x,y,side): 
    c.px(x+(-1 if side<0 else 5),y-0,'#3a2838')
def blush(c,x,y,r=3): 
    m=c.m_ell(x,y,r,r*.66); c.fill(m,'#f7b09c'); 
    for i in range(-1,2): c.px(x+i*2,y,'#ee9486')
def hat(c,cx,y,wd,cols=('#8c1f3a','#b52a3e','#d83c46','#f0665c','#ff9280'),tip=1,h=16):
    m=c.m_poly([(cx-wd,y),(cx-wd+2,y-7),(cx-6,y-h),(cx+4,y-h-1),(cx+12*tip+2,y-h+5),(cx+(wd+6)*tip,y+3),(cx+(wd+5)*tip,y+10),(cx+(wd-1)*tip,y+8),(cx+(wd-1)*tip,y)])
    yy,x=np.mgrid[0:W,0:W]; v=.78-((x-cx+8)/40)-((yy-(y-h))/50)
    v+=.10*np.sin((x*.5-yy*.9)*.55); c.a[m]=ramp_map(v,cols)[m]; c.e[m]=0
    c.line(cx+3,y-h+4,cx+wd+1,y-3,cols[1]); c.line(cx+4,y-h+4,cx+wd+2,y-3,cols[1])
    fur(c,cx-wd-2,y-4,2*wd+4,8)
    c.ell(cx+(wd+5),y+13,5,5,'#a9b3d6'); c.ell(cx+wd+4.5,y+12.5,4.5,4.4,'#e4e8f6'); c.ell(cx+wd+3.5,y+11.5,3,2.8,'#ffffff')
def fur(c,x,y,w,h):
    m=c.m_rect(x+1,y,w-2,h)|c.m_rect(x,y+1,w,h-2)
    r=rng(4); c.fill(m,'#e4e8f6')
    for i in range(int(w/3)+1):
        cx=x+2+i*3; c.ell(cx,y+h*.4+r.randint(-1,1),2.6,h*.36,'#ffffff',only=m)
    for i in range(w//2):
        c.px(x+r.randint(1,w-1),y+h-1-r.randint(0,3),'#b9c2e0')
    for i in range(x+2,x+w-2,5): c.px(i,y+h,'#e4e8f6')
def shoulders(c,cols,y=50,w=25,open_=None):
    m=c.m_poly([(32-w,64),(32-w+1,y+7),(32-w+8,y+1),(26,y-3),(38,y-3),(32+w-8,y+1),(32+w-1,y+7),(32+w,64)])
    yy,x=np.mgrid[0:W,0:W]; v=.85-(x-8)/62-(yy-y)/60
    c.a[m]=ramp_map(v,cols)[m]; return m
def outl(c,m,col='#2a2038'):
    o=m; n=np.zeros_like(o); n[1:]|=o[:-1]; n[:-1]|=o[1:]; n[:,1:]|=o[:,:-1]; n[:,:-1]|=o[:,1:]
    c.fill(n&~o,col)
def layer(fn,*a,**k):
    """rysuje element na osobnej warstwie i nakłada z obrysem"""
    def go(c):
        l=C(W,W); fn(l,*a,**k); l.outline('#33233f'); c.blit(l,0,0)
    return go

HR=['#6f4629','#94683a','#bd8a4c','#dcb06c','#f0d193','#fbe9bf']
def wik_p(joy=False):
    c=bg(2)
    # włosy z tyłu
    l=C(W,W)
    m=l.m_poly([(17,22),(14,34),(11,46),(8,58),(9,64),(55,64),(56,58),(53,46),(50,34),(47,22)])
    strands(l,m,HR[:4],.8,2.4,7,1); l.outline('#4a2f2c'); c.blit(l,0,0)
    # płaszcz i sweter
    l=C(W,W); shoulders(l,['#8d6a55','#ae8a68','#cdb08a','#e6d0ae','#f4e6cb'],50,25)
    l.poly([(26,50),(38,50),(41,64),(23,64)],'#b03048'); 
    for yy in(56,61):
        for xx in range(24,41): 
            if (xx+yy)%3==0: l.px(xx,yy,'#fff0dc')
    l.rect(23,58,18,1,'#7f2140'); l.line(25,50,22,64,'#8d6a55'); l.line(39,50,42,64,'#8d6a55')
    l.outline('#33233f'); c.blit(l,0,0)
    # szyja
    c.rect(27,44,10,8,SKN[2]); c.rect(27,44,10,4,SKN[1])
    # szalik z jej wzorem
    l=C(W,W); m=l.m_poly([(17,50),(22,46),(42,46),(47,50),(45,56),(38,58),(26,58),(19,56)])|l.m_poly([(35,55),(44,54),(46,64),(35,64)])
    n=noise2(W,W,4.2,12); n2=noise2(W,W,3.2,31)
    l.fill(m,'#f5ecdc'); l.fill(m&(abs(n-.5)<.085),'#b09a88'); l.fill(m&(n2>.74),'#cbb8a6')
    l.fill(m&~np.roll(m,-2,0),'#a8917f'); l.line(24,52,40,54,'#d9c9b8'); l.line(36,56,36,64,'#8f7a6c')
    l.outline('#4a3a42'); c.blit(l,0,0)
    # twarz
    l=C(W,W); face(l,32,32,12,15); l.outline('#8a5040'); c.blit(l,0,0)
    blush(c,24,37); blush(c,40,37)
    eye(c,23,28,joy=joy); eye(c,36,28,joy=joy); 
    if not joy: lash(c,23,28,-1); lash(c,36,28,1)
    for x in range(5): c.px(22+x,24-(1 if 0<x<4 else 0),'#8a5f3c'); c.px(37+x,24-(1 if 0<x<4 else 0),'#8a5f3c')
    # nos i uśmiech
    c.px(32,36,SKN[1]); c.px(33,36,SKN[1]); c.px(31,35,SKN[4]); c.px(33,35,SKN[2])
    if joy:
        c.poly([(28,40),(36,40),(34,43),(30,43)],'#8f2f45'); c.rect(29,40,7,1,'#ffffff'); c.rect(31,43,3,1,'#e8808a'); c.px(27,39,'#c25a62'); c.px(37,39,'#c25a62')
    else:
        c.rect(29,41,7,1,'#b84c58'); c.px(28,40,'#c96a68'); c.px(36,40,'#c96a68'); c.rect(30,42,5,1,'#e58a8a'); c.px(31,42,'#f5b0a8'); c.px(27,39,SKN[1]);c.px(37,39,SKN[1]); c.rect(31,44,3,1,SKN[2])
    # okulary: cienkie, geometryczne, w kolorze różowego złota
    g='#c98a5c'; g2='#f0c48e'
    for x0,f in((20,1),(34,-1)):
        pts=[(1,26),(8,26),(10,28),(10,32),(7,35),(3,35),(0,32),(0,28)]
        pts=[(x0+(p if f>0 else 10-p),q) for p,q in pts]
        for i in range(8): c.line(*pts[i],*pts[(i+1)%8],g)
        c.line(x0+2,26,x0+7,26,g2)
        c.px(x0+(8 if f>0 else 8),29,'#fff8ea'); c.px(x0+7,30,'#fff8ea')
    c.rect(31,28,3,1,g); c.px(32,28,g2); c.line(18,28,20,28,g); c.line(44,28,46,28,g)
    # pasma z przodu, przedziałek na środku
    for sgn in(-1,1):
        X=lambda v: 32+sgn*v
        l=C(W,W)
        m=l.m_poly([(X(0),14),(X(-0),18),(X(5),20),(X(10),25),(X(12),32),(X(12),40),(X(14),46),(X(11),53),(X(13),60),(X(17),64),(X(22),64),(X(24),58),(X(21),50),(X(20),44),(X(18),36),(X(18),28),(X(15),18),(X(8),13)])
        strands(l,m,HR,.95,2.2,6,3 if sgn<0 else 5.2,.04 if sgn<0 else -.02)
        l.outline('#5b3a2e'); c.blit(l,0,0)
    c.line(32,14,32,19,'#94683a')
    # kolczyk
    c.px(20,39,'#ffe08a'); c.px(20,40,'#d99a3a')
    layer(hat,32,14,18)(c)
    return c
def santa_p():
    c=bg(5)
    layer(shoulders,['#7a1d38','#99243f','#c12f3f','#dd4a4a'],48,29)(c)
    l=C(W,W); face(l,32,31,13.5,14); l.outline('#8a5040'); c.blit(l,0,0)
    blush(c,23,35,4); blush(c,42,35,4)
    eye(c,24,27,('#2f4a7a','#5c86c0','#a9d0f0')); eye(c,36,27,('#2f4a7a','#5c86c0','#a9d0f0'))
    BR=['#a9b3d6','#cdd5ea','#e8ecf7','#ffffff']
    def beard(l):
        m=l.m_poly([(16,26),(20,33),(26,37),(32,35),(38,37),(44,33),(48,26),(50,38),(47,50),(40,59),(32,63),(24,59),(17,50),(14,38)])
        strands(l,m,BR,.8,2,6,2,.12)
    layer(beard)(c)
    c.poly([(28,43),(37,43),(35,46),(30,46)],'#a83a4a'); c.rect(30,45,5,1,'#e8808a')
    def mous(l):
        for s in(-1,1):
            m=l.m_poly([(32,37),(32+s*5,36),(32+s*12,40),(32+s*15,44),(32+s*9,44),(32+s*3,42),(32,41)]); l.fill(m,'#ffffff'); l.fill(m&~np.roll(m,-2,0),'#d5dcee')
    layer(mous)(c)
    c.ell(32,35,3.4,2.6,'#e58f7c'); c.ell(31.5,34.5,2.4,1.7,'#f7b8a2'); c.px(31,34,'#ffe6d6')
    for s in(-1,1): 
        c.line(32+s*5,23,32+s*10,22,'#ffffff',2); c.line(32+s*5,25,32+s*10,24,'#cdd5ea')
    layer(hat,32,15,18)(c)
    return c
def baker_p():
    c=bg(8,warm='#ffc46a'); layer(shoulders,['#4a2f58','#64406f','#8a5a8c','#ad7ba8'],49,27)(c)
    def ap(l):
        l.poly([(20,56),(44,56),(46,64),(18,64)],'#fff6e6'); l.rect(20,56,25,1,'#ffffff'); l.line(21,56,17,49,'#f0e2dc',2); l.line(43,56,47,49,'#dcd3e0',2)
    layer(ap)(c)
    c.rect(27,45,10,6,SKN[2])
    l=C(W,W); face(l,32,33,14,14); l.outline('#8a5040'); c.blit(l,0,0)
    blush(c,23,38,4); blush(c,42,38,4)
    eye(c,24,29,('#5a3a2a','#8a5f3c','#d0a070')); eye(c,36,29,('#5a3a2a','#8a5f3c','#d0a070'))
    for s in(-1,1): c.line(32+s*5,26,32+s*10,26,'#a9a2b8'); c.px(32+s*11,33,SKN[1]); c.px(32+s*11,31,SKN[1])
    c.rect(31,36,4,1,SKN[1]); c.px(31,35,SKN[4])
    c.poly([(27,40),(38,40),(36,43),(30,43)],'#8f2f45'); c.rect(28,40,10,1,'#ffffff'); c.px(26,39,'#c25a62'); c.px(39,39,'#c25a62')
    for s in(-1,1):
        def hr(l,s=s):
            m=l.m_poly([(32,17),(32+s*8,18),(32+s*15,26),(32+s*16,33),(32+s*13,30),(32+s*9,24),(32+s*2,21)]); strands(l,m,['#827c96','#a39db5','#c9c4d4','#ebe7f0'],.9,1.4,5,s,.1)
        layer(hr)(c)
    def ker(l):
        m=(l.m_ell(32,20,20,15)&~l.m_ell(32,32,15.5,15))|l.m_poly([(12,20),(18,20),(17,34),(20,44),(14,40),(11,30)])|l.m_poly([(52,20),(46,20),(47,34),(44,44),(50,40),(53,30)])
        y,x=np.mgrid[0:W,0:W]; l.a[m]=ramp_map(.8-(x-12)/60-(y-6)/90,['#2c5a62','#3b7a7c','#4f9992','#74b9ab'])[m]
        for i,(a,b) in enumerate([(18,13),(26,8),(34,9),(42,12),(48,20),(14,26),(49,32),(15,35),(22,18),(30,14),(39,18)]): l.art(['.w.','www','.w.'],{'w':'#f0f6f0'},a-1,b-1) if m[b,a] else None
    layer(ker)(c)
    # mąka na policzku
    c.px(41,34,'#ffffff'); c.px(43,35,'#ffffff'); c.px(42,33,'#fff6e6')
    return c
def lamper_p():
    c=bg(11); layer(shoulders,['#283562','#374a7c','#4c659c','#7892c4'],49,26)(c)
    c.rect(27,45,10,6,SKN[1])
    def sc(l):
        m=l.m_poly([(17,48),(24,45),(41,45),(47,49),(45,56),(20,56)]); l.fill(m,'#e9b44c'); y,x=np.mgrid[0:W,0:W]; l.fill(m&((x+y)%6<2),'#c9853a'); l.fill(m&~np.roll(m,-2,0),'#94582f')
    layer(sc)(c)
    l=C(W,W); face(l,32,33,12,15); l.outline('#8a5040'); c.blit(l,0,0)
    blush(c,24,38,2.5); blush(c,41,38,2.5)
    eye(c,24,30,('#4a4a6a','#7a7fa8','#c0c8e8')); eye(c,36,30,('#4a4a6a','#7a7fa8','#c0c8e8'))
    for s in(-1,1): c.line(32+s*4,27,32+s*10,26,'#e9e6ee',2); c.px(32+s*11,34,SKN[1]); c.px(32+s*10,36,SKN[1])
    c.ell(32.5,37,2.4,2,'#ee9f86'); c.px(32,36,'#ffd9c4')
    def mo(l):
        for s in(-1,1):
            m=l.m_poly([(32,39),(32+s*6,39),(32+s*12,41),(32+s*17,38),(32+s*14,44),(32+s*6,44),(32,42)]); l.fill(m,'#f4f1f8'); l.fill(m&~np.roll(m,-2,0),'#b9b6cc')
    layer(mo)(c); c.rect(30,45,5,1,'#a85a58')
    for s in(-1,1): 
        def h(l,s=s): l.poly([(32+s*11,22),(32+s*15,23),(32+s*15,34),(32+s*12,32)],'#e9e6ee'); l.line(32+s*14,24,32+s*14,33,'#b9b6cc')
        layer(h)(c)
    def ha(l):
        m=l.m_poly([(20,-6),(44,-6),(43,19),(21,19)]); y,x=np.mgrid[0:W,0:W]; l.a[m]=ramp_map(.85-abs(x-26)/26,['#232c52','#2f3b63','#3f4f7d','#5e73a6'])[m]
        l.rect(20,13,25,5,'#e3b451',only=l.op); l.rect(20,17,25,1,'#a87a34',only=l.op); l.ell(32,20.5,21,3.6,'#2f3b63'); l.ell(31,19.6,19,2.2,'#4c5f92'); l.ell(32,18.4,12,1.5,'#2f3b63')
        l.rect(15,18,9,1,'#eef3ff'); l.rect(38,18,8,1,'#d5dcee')
    layer(ha)(c)
    return c
def folk_p(n):
    f=FOLK[n]; kid=f.get('kid'); c=bg(len(n)*3+ord(n[0])%9)
    k=f['coat']; layer(shoulders,[k['j'],k['k'],k['c'],k['l']],50,24 if kid else 26)(c)
    H=f['hair']; cols=[H[2],mix(H[2],H[0],.5),H[0],mix(H[0],H[1],.6),H[1]]
    if f.get('longhair'):
        def b(l): strands(l,l.m_poly([(18,24),(14,40),(12,56),(52,56),(50,40),(46,24)]),cols[:3],.8,2,7,1)
        layer(b)(c)
    c.rect(28,45,9,6,SKN[1])
    S=f['scf']
    def sc(l):
        m=l.m_poly([(18,49),(24,45),(41,45),(46,49),(44,56),(21,56)])|l.m_poly([(36,54),(43,54),(45,64),(36,64)]); l.fill(m,S['p']); y,x=np.mgrid[0:W,0:W]; l.fill(m&((x-y//2)%6<2),S['P']); l.fill(m&~np.roll(m,-2,0),S['t'])
    layer(sc)(c)
    l=C(W,W); face(l,32,33,13 if kid else 12,14.5); l.outline('#8a5040'); c.blit(l,0,0)
    blush(c,23,38,3.4); blush(c,41,38,3.4)
    ir={'zosia':('#3a5a3a','#6a9a5a','#b0d890'),'antek':('#4a3020','#7a5434','#c09a6a'),'marta':('#4a3020','#7a5434','#c09a6a'),'jan':('#3a4a6a','#6a86b0','#b0d0f0'),'ola':('#2f4a7a','#5c86c0','#a9d0f0')}[n]
    eye(c,23,30,ir); eye(c,36,30,ir)
    for s in(-1,1): c.line(32+s*5,26,32+s*9,26,H[2])
    c.px(32,36,SKN[1]); c.px(33,36,SKN[1])
    if kid:
        c.poly([(28,40),(37,40),(35,43),(30,43)],'#8f2f45'); c.rect(29,40,8,1,'#ffffff')
        for x,y in((21,35),(25,35),(39,35),(43,35)): c.px(x,y,'#e0a080')
    else: c.rect(29,41,7,1,'#b84c58'); c.px(28,40,'#c96a68'); c.px(36,40,'#c96a68'); c.rect(30,42,5,1,'#e58a8a')
    if f.get('longhair'):
        for s in(-1,1):
            def h(l,s=s): strands(l,l.m_poly([(32+s*1,18),(32+s*8,22),(32+s*13,32),(32+s*13,44),(32+s*12,56),(32+s*20,58),(32+s*20,44),(32+s*18,26),(32+s*12,17)]),cols,.95,1.8,6,s*2)
            layer(h)(c)
    else:
        def h(l): 
            strands(l,l.m_poly([(17,20),(18,32),(20,34),(21,26),(27,23),(30,25),(35,22),(43,26),(45,34),(47,32),(47,20)]),cols,.9,1,5,2)
        layer(h)(c)
    cp=f['cap']
    def ca(l):
        m=l.m_ell(32,17,18,14)&l.m_rect(0,0,64,18); y,x=np.mgrid[0:W,0:W]
        l.a[m]=ramp_map(.85-(x-14)/52-(y-4)/60+.12*((x%4)<2),[mix(cp[2],'#2a2038',.3),cp[2],cp[0],cp[1]])[m]
        fur(l,13,14,38,8); l.ell(32,3,5,4.5,'#d5dcee'); l.ell(31.3,2.4,4,3.4,'#ffffff')
    layer(ca)(c)
    return c
def snowman_p():
    c=bg(21)
    def bd(l):
        l.ell(32,66,26,18,'#b4c2e8'); l.ell(30,65,24,17,'#e4ebfa',only=l.op); l.ell(32,33,18,17,'#a9b8e2'); l.ell(30.5,31.5,16.5,15.5,'#dbe4f7'); l.ell(28.5,29.5,13,12.5,'#fbfdff')
    layer(bd)(c)
    for x in(23,38): c.ell(x+1,28,2.4,2.8,'#33293a'); c.px(x,27,'#ffffff')
    c.poly([(29,34),(31,31),(45,36),(44,37),(31,37)],'#ee8a3c'); c.poly([(30,36),(43,37),(31,38)],'#c0602e'); c.px(31,33,'#ffc07a')
    for x,y in((21,38),(24,41),(28,43),(33,44),(37,43)): c.rect(x,y,2,2,'#4b3a4e')
    blush(c,19,35,2.4)
    def sc(l):
        m=l.m_poly([(16,47),(48,47),(46,54),(18,54)])|l.m_poly([(38,52),(46,52),(47,64),(39,64)]); l.fill(m,'#5f9a6a'); y,x=np.mgrid[0:W,0:W]; l.fill(m&((x+y//3)%7<3),'#93c48a'); l.fill(m&~np.roll(m,-2,0),'#3f7058')
    layer(sc)(c)
    def h(l):
        m=l.m_poly([(20,-2),(44,-2),(43,14),(21,14)]); y,x=np.mgrid[0:W,0:W]; l.a[m]=ramp_map(.85-abs(x-26)/26,['#332e50','#4a4468','#5d5782','#7c76a6'])[m]
        l.rect(21,9,23,5,'#c93440'); l.rect(21,13,23,1,'#8c1f3a'); l.ell(32,16,20,3.4,'#3f3960'); l.ell(31,15,18,2,'#5d5782'); l.rect(14,13,9,2,'#ffffff'); l.rect(41,13,7,1,'#eef3ff')
    layer(h)(c)
    return c
def owl_p():
    c=bg(33,('#12283c','#1a3a50','#27506a','#3d6c84'),'#8ad0b0')
    def b(l):
        l.poly([(12,6),(24,16),(40,16),(52,6),(52,30),(12,30)],'#6e5a58'); l.ell(32,36,22,24,'#6e5a58'); l.ell(30,37,19,22,'#a08870',only=l.op); l.ell(31,50,14,18,'#dccbae',only=l.op)
        for j in range(5):
            for i in range(-2,3): 
                x=31+i*6+(3 if j%2 else 0); y=43+j*5
                l.line(x-2,y,x,y+2,'#8a7468',only=l.op); l.line(x,y+2,x+2,y,'#8a7468',only=l.op)
        for j in range(6): l.line(11+j//2,34+j*4,16+j//2,38+j*4,'#574548',only=l.op); l.line(48-j//2,38+j*4,53-j//2,34+j*4,'#574548',only=l.op)
    layer(b)(c)
    for x in(23,41): 
        c.ell(x,28,9.5,9.5,'#c9b492'); c.ell(x,28,8.5,8.5,'#fff6ea'); c.ell(x,28,5.6,5.6,'#d99a2e'); c.ell(x-.4,27.6,4.8,4.8,'#f7c84a'); c.ell(x,28,3,3,'#2a2038'); c.rect(x-2,25,2,2,'#ffffff')
    c.poly([(29,31),(35,31),(32,39)],'#e39a58'); c.line(32,31,32,38,'#b86f3c'); c.px(30,32,'#ffd09a')
    c.line(13,14,28,21,'#4d3d42',2); c.line(51,14,36,21,'#4d3d42',2)
    return c
def all_portraits():
    A={'wik':wik_p(),'wik_joy':wik_p(True),'santa':santa_p(),'baker':baker_p(),'lamper':lamper_p(),'snowman':snowman_p(),'owl':owl_p()}
    for n in FOLK: A[n]=folk_p(n)
    return A
if __name__=='__main__':
    sheet(list(all_portraits().values()),6,scale=4).save('/private/tmp/claude-501/s/947813750241/scratchpad/por.png')
