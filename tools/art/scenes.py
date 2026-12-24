"""Ekran tytułowy i finałowe niebo - warstwy z paralaksą, elementy interfejsu, ikony."""
from props import *
import math
W,H=960,420
def ridge(seed,base,amp,cell): 
    n=fbm(W,2,cell,seed,4)[0]; return base-(n-.5)*2*amp
def sky():
    c=C(W,H); yy,xx=np.mgrid[0:H,0:W]; v=(yy/H)*1.25+(fbm(W,H,120,3)-.5)*.10
    c.a[:]=ramp_map(np.clip(v,0,1),['#0b1030','#0f1740','#152052','#1d2c66','#28397a','#364b8f','#4a62a6','#6680bd','#8a9fd0'],.5); return c
def mountains():
    c=C(W,H); yy,xx=np.mgrid[0:H,0:W]
    for k,(sd,b,a,cell,cols) in enumerate([(5,212,52,90,['#2b3c7c','#3a4f92','#5069a8','#7f97c8','#b4c6e6']),(9,248,44,70,['#22306a','#2f4180','#425a9a','#6f89c0','#a6bbe2'])]):
        r=ridge(sd,b,a,cell); r=r+4*np.abs(((np.arange(W)*.13+sd)%2)-1)+3*np.abs(((np.arange(W)*.31)%2)-1); m=yy>=r[None,:]; sl=np.gradient(gaussian_filter1(r,2)); d=yy-r[None,:]
        v=.35-sl[None,:]*.35+(noise2(W,H,9,sd)-.5)*.5-np.clip(d/130,0,.35); sn=d<(16+26*noise2(W,H,14,sd+1)); v=np.where(sn&(v>.25),v+.38,v); c.a[m]=ramp_map(np.clip(v,0,1),cols,.3)[m]
    return c
def gaussian_filter1(r,s): 
    k=np.exp(-np.arange(-6,7)**2/(2*s*s)); k/=k.sum(); return np.convolve(np.pad(r,6,'edge'),k,'valid')
def tinytree(c,x,y,h,cols,r):
    for j in range(h): 
        w=max(0,int((j%4+1+j*.38)*.62)); c.rect(x-w,y-h+j,2*w+1,1,cols[1]); c.px(x-w,y-h+j,cols[2]); c.px(x+w,y-h+j,cols[0])
        if j%4==3 and r.rand()<.8: c.px(x-w+1,y-h+j-1,'#a9bbe2'); c.px(x-w+2,y-h+j-1,'#a9bbe2')
def farwood():
    c=C(W,H); r=rng(5)
    for row,(b,h,cols) in enumerate([(286,16,['#1c2b5c','#26386e','#334985']),(298,20,['#172650','#203262','#2d4378'])]):
        ln=ridge(20+row,b,10,120); 
        for x in range(0,W): c.rect(x,int(ln[x])-2,1,H-int(ln[x])+2,cols[0])
        for x in range(-4,W+4,4): xx=int(x+r.randint(-2,3)); tinytree(c,xx,int(ln[np.clip(xx,0,W-1)])+r.randint(0,4),h+r.randint(-5,7),cols,r)
    return c
def minihouse(c,x,y,w,r,k):
    wall=[('#8a6a6a','#a98682'),('#5f7a94','#7d9ab0'),('#a07a4a','#c39a62'),('#8a4a54','#ab666a')][k%4]; h=r.randint(8,11)
    c.rect(x,y-h,w,h,wall[0]); c.rect(x,y-h,w//2,h,wall[1]); c.poly([(x-2,y-h),(x+w+1,y-h),(x+w-2,y-h-8),(x+1,y-h-8)],'#ccd9f1'); c.rect(x-2,y-h,w+4,1,'#8296cd'); c.rect(x+1,y-h-9,w-2,2,'#ffffff')
    c.rect(x+w-5,y-h-13,3,6,'#7a4a50'); c.rect(x+w-5,y-h-14,3,1,'#ffffff'); c.meta.setdefault('smoke',[]).append((x+w-4,y-h-15))
    for q in range(x+2,x+w-3,5): c.rect(q,y-h+3,3,3,'#ffcf70',e=True); c.px(q,y-h+3,'#fff0b8',e=True)
    c.rect(x+w//2-1,y-4,3,4,'#5a3038')
def village():
    c=C(W,H); r=rng(12); yy,xx=np.mgrid[0:H,0:W]
    ln=ridge(33,322,7,160); m=yy>=ln[None,:]; v=.62-(yy-ln[None,:])/150+(fbm(W,H,50,4)-.5)*.6; c.a[m]=ramp_map(np.clip(v,0,1),['#6f83bf','#8a9dd2','#a5b6e0','#c0cfee','#dbe5f8'],.3)[m]
    pos=[]
    for i,x in enumerate([300,338,366,404,432,522,556,590,628,664,316,352,392,570,612,648,270,700]):
        y=int(ln[x])+[4,2,8,3,10,8,3,12,4,9,24,30,26,28,24,32,14,16][i]; pos.append((y,x,i))
    for y,x,i in sorted(pos): 
        if i%3==0: tinytree(c,x-6,y,r.randint(12,18),['#17343f','#20494a','#2f6353'],r)
        minihouse(c,x,y,r.choice([15,18,20]),r,i)
    # wieża z zegarem
    x,y=462,int(ln[462])+2; c.rect(x,y-40,14,40,'#7d7a94'); c.rect(x,y-40,6,40,'#a09db4'); c.poly([(x-2,y-40),(x+15,y-40),(x+7,y-62)],'#ccd9f1'); c.poly([(x+7,y-40),(x+15,y-40),(x+7,y-62)],'#8296cd'); c.ell(x+6.5,y-31,4,4,'#fff0b8',e=True); c.line(x+7,y-31,x+7,y-34,'#5a3038'); c.line(x+7,y-31,x+9,y-31,'#5a3038'); c.rect(x+5,y-20,3,5,'#ffcf70',e=True); c.rect(x+7,y-66,1,5,'#ffd76a')
    # choinka w miasteczku
    t=C(40,60); tinytree(t,20,56,46,['#17403f','#23594a','#35755a'],r); L=[]
    for k in range(6):
        for i in range(k+2): L.append((20+int((i-(k+1)/2)*4),56-42+k*7+3-(i%2),(i+k)%5))
    c.blit(t,488,int(ln[508])-44+14); c.meta['bulbs']=[(a+488,b+int(ln[508])-44+14,d) for a,b,d in L]; c.meta['treetop']=(508,int(ln[508])-44+14+8)
    return c
def hill(sp):
    c=C(W,H); yy,xx=np.mgrid[0:H,0:W]; x=np.arange(W); ln=372+ (np.abs(x-480)/480)**1.6*-54+ (ridge(50,0,5,80)); m=yy>=ln[None,:]; v=.8-(yy-ln[None,:])/60+(fbm(W,H,40,6)-.5)*.5; c.a[m]=ramp_map(np.clip(v,0,1),['#7f93cc','#9db0dd','#bccbec','#d8e3f7','#f0f5fd'],.3)[m]
    r=rng(8)
    for x0,k in [(40,'fir3'),(96,'fir4'),(150,'fir2'),(196,'fir3'),(246,'fir1'),(700,'fir1'),(748,'fir3'),(806,'fir4'),(860,'fir2'),(914,'fir3'),(10,'fir2'),(950,'fir4'),(286,'fir0'),(672,'fir0'),(120,'fir3'),(222,'fir4'),(776,'fir2'),(884,'fir3')]:
        s=sp[k]; by=s.meta['by']; c.blit(s,x0-s.w//2,int(ln[x0])+14+r.randint(0,14)-by)
    a=c.a[...,:3].astype(float); f=np.array([.56,.64,.88]); c.a[...,:3]=(a*f).astype(np.uint8); c.meta['ground']=int(ln[480])
    return c
def moon():
    c=C(60,60); yy,xx=np.mgrid[0:60,0:60]; m=c.m_ell(29.5,29.5,24,24); v=.85-np.hypot(xx-22,yy-22)/60+(fbm(60,60,12,4)-.5)*.5
    for a,b,q in((20,34,5),(36,22,4),(38,38,6),(24,18,3)): v-=.22*np.exp(-((xx-a)**2+(yy-b)**2)/(q*q))
    c.a[m]=ramp_map(np.clip(v,0,1),['#c9b98e','#e2d3a6','#f4e8c0','#fdf6da','#fffdf0'],.3)[m]; return c
# ---- interfejs
def panel():
    """ramka 9-slice 48x48 z narożnikiem 14"""
    c=C(48,48); N=['#141a3c','#1c2450','#2a3468']
    c.rect(1,0,46,48,'#120f26'); c.rect(0,1,48,46,'#120f26'); c.rect(1,1,46,46,'#c98a34'); c.rect(1,1,46,1,'#ffe48e'); c.rect(1,1,1,46,'#f4c354'); c.rect(46,1,1,46,'#94582f'); c.rect(1,46,46,1,'#94582f'); c.rect(2,2,44,44,'#7a3f35'); c.rect(3,3,42,42,'#120f26'); c.rect(4,4,40,40,N[1]); c.rect(4,4,40,1,N[2]); c.rect(4,43,40,1,N[0])
    for x,y,fx,fy in((0,0,1,1),(47,0,-1,1),(0,47,1,-1),(47,47,-1,-1)):
        for dx,dy,k in((0,0,'#120f26'),(1,1,'#fff0b8'),(2,2,'#f4c354'),(3,3,'#f4c354'),(4,4,'#c98a34'),(3,4,'#f4c354'),(4,3,'#f4c354'),(5,3,'#c98a34'),(3,5,'#c98a34'),(6,3,'#7a3f35'),(3,6,'#7a3f35'),(5,5,'#7a3f35')): c.px(x+dx*fx,y+dy*fy,k)
    for x,y in((0,0),(47,0),(0,47),(47,47)): c.px(x,y,(0,0,0,0))
    return c
def button(hot):
    c=C(32,24); A=('#e0505a','#c93440','#99243f','#ff8f80') if hot else ('#4a5fa0','#34468a','#222f66','#7f9ad0')
    c.rect(1,0,30,24,'#120f26'); c.rect(0,1,32,22,'#120f26'); c.rect(1,1,30,21,A[1]); c.rect(1,1,30,1,A[3]); c.rect(1,2,30,8,A[0]); c.rect(1,19,30,3,A[2]); c.rect(1,1,1,18,A[0]); return c
def snowcap(w=64):
    c=C(w,10); r=rng(3); x=0; m=np.zeros((10,w),bool)
    m|=c.m_rect(0,1,w,3)
    while x<w: L=r.randint(6,14); m|=c.m_ell(x+L/2,3,L/2+1,r.randint(2,6)); x+=L-1
    y=np.mgrid[0:10,0:w][0]; c.a[m]=ramp_map(np.clip(1-y/9,0,1),SNOW[1:])[m]; return c
def icons():
    P={'o':'#120f26','w':'#ffffff','g':'#f4c354','G':'#c98a34','r':'#dc4a50','R':'#99243f','b':'#6fb8ff','n':'#34468a','l':'#7f9ad0','s':'#cfdcff'}
    I={}
    def mk(n,rows): c=C(max(map(len,rows)),len(rows)); c.art(rows,P); I[n]=c
    mk('excl',['.ooooo.','ogggggo','ogggggo','oggggGo','.ogggo.','.ogggo.','.oggGo.','..ooo..','.ogggo.','.oggGo.','..ooo..'])
    mk('talk',['..ooooooooo..','.owwwwwwwwwo.','owwwwwwwwwwwo','owwoowoowoowo','owwoowoowoowo','owwwwwwwwwwwo','.owwwwwwwwso.','..ooowwooooo.','....owwo.....','.....oo......'])
    mk('dots',['..ooooooooo..','.owwwwwwwwwo.','owwwwwwwwwwwo','owwwwwwwwwwwo','owwwwwwwwwwwo','.owwwwwwwwso.','..ooowwooooo.','....owwo.....','.....oo......'])
    mk('next',['ooooooooo','ogggggggo','.ogggggo.','..ogggo..','...ogo...','....o....'])
    mk('gift',['..oo.oo..','.oggoggo.','ooogggooo','orrrgrrro','orrrgrrRo','oooogoooo','.orrgrro.','.orrgrRo.','.orrgrRo.','.ooooooo.'])
    mk('sel',['oo....','oggo..','ogggo.','oggggo','ogggo.','oggo..','oo....'])
    mk('arrow',['...oo...','..oggo..','.oggggo.','oggggggo','ooggggoo','..oggo..','..oggo..','..oooo..'])
    mk('snow',['..w..','w.w.w','.www.','w.w.w','..w..'])
    mk('heart',['.oo.oo.','orrorro','orrrrro','orrrrRo','.orrRo.','..oRo..','...o...'])
    mk('spark0',['.w.','www','.w.']); mk('spark1',['..w..','..w..','wwwww','..w..','..w..'])
    mk('smoke0',['.ss.','swws','swws','.ss.']); mk('smoke1',['..sss..','.swwws.','swwwwws','swwwwws','swwwwss','.swwss.','..sss..']); mk('smoke2',['...ssss...','..swwwwss.','.swwwwwwss','swwwwwwwws','swwwwwwwws','swwwwwwwss','sswwwwwss.','.sswwwss..','...ssss...'])
    c=C(18,18); c.rect(1,0,16,18,'#120f26'); c.rect(0,1,18,16,'#120f26'); c.rect(1,1,16,15,'#c3cbe0'); c.rect(2,1,14,12,'#ffffff'); c.rect(2,13,14,1,'#a9b3d6'); I['key']=c
    # joystick i przyciski dotykowe
    c=C(76,76); c.ell(37.5,37.5,37,37,(20,26,60,120)); c.ell(37.5,37.5,34.5,34.5,(150,175,230,70)); c.a[c.m_ell(37.5,37.5,33,33)]=(24,32,74,110)
    for a in range(4): 
        t=a*math.pi/2; X,Y=37.5+27*math.cos(t),37.5+27*math.sin(t); n=(-math.sin(t),math.cos(t)); c.poly([(X+4*math.cos(t),Y+4*math.sin(t)),(X+n[0]*4,Y+n[1]*4),(X-n[0]*4,Y-n[1]*4)],(214,226,255,150))
    I['joy']=c
    c=C(32,32); c.ell(15.5,15.5,15,15,'#120f26'); c.ell(15.5,15,14,13.6,'#8f2442'); c.ell(15.5,14,13.5,12.6,'#dc4a50'); c.ell(13,11,7.5,6,'#f47d6c'); c.art(['..w..','w.w.w','.www.','w.w.w','..w..'],P,13,12); I['knob']=c
    def rb(col,r=21): c=C(r*2,r*2); q=r-.5; c.ell(q,q,q,q,'#120f26'); c.ell(q,q-.5,q-1,q-1.4,col[0]); c.ell(q,q-2,q-1.5,q-3,col[1]); c.ell(q-3,q-6,q-8,q-10,col[2]); return c
    c=rb(('#94582f','#e0a040','#f4c354')); c.art(['....oo.......','...owwo......','...owwo......','...owwoo.oo..','...owwowowoo.','.ooowwowowowo','owwowwwwwwwwo','owwwwwwwwwwwo','.owwwwwwwwwwo','..owwwwwwwwo.','...owwwwwwo..','...oooooooo..'],P,14,14); I['act']=c
    c=rb(('#222f66','#34468a','#4a5fa0'),12); c.rect(8,7,3,9,'#ffffff'); c.rect(13,7,3,9,'#ffffff'); I['pause']=c
    c=C(20,28); c.rect(6,6,8,17,'#e0a94a'); c.rect(7,7,6,15,'#ffb84a',e=True); c.rect(8,10,4,10,'#fff0b8',e=True); I['lantern']=c
    return I
def frame_photo():
    c=C(40,40); c.rect(0,0,40,40,'#120f26'); c.rect(1,1,38,38,'#fff6e6'); c.rect(1,38,38,1,'#cbb8c6'); return c
def app_icon(wikp,px=1024):
    """ikona: Wiktoria w czapce Mikołaja na tle nocy"""
    c=C(64,64); c.blit(wikp,0,0); return c.img().convert('RGB').resize((px,px),Image.NEAREST)
if __name__=='__main__':
    sp={f'fir{i}':conifer(h,w,s) for i,(h,w,s) in enumerate([(34,26,3),(50,36,5),(66,46,8),(82,54,11),(74,44,14)])}
    P='/private/tmp/claude-501/s/947813750241/scratchpad/'
    o=C(W,H)
    for l in(sky(),mountains(),farwood(),village(),hill(sp)): o.blit(l,0,0)
    o.blit(moon(),600,40); o.save(P+'title.png')
    sheet(list(icons().values())+[panel(),button(1),button(0),snowcap()],8,scale=3).save(P+'ui.png')
    import font; im,_=font.atlas(font.small()); im2=Image.new('RGBA',im.size,(30,38,80,255)); im2.paste(im,(0,0),im); im2.resize((im.width*4,im.height*4),0).save(P+'fs.png')
