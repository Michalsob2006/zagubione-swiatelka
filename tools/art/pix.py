"""Mała biblioteka pixel-art: każdy piksel stawiany jest świadomie, bez wygładzania.
Każde płótno ma dwie warstwy: `a` (kolor) i `e` (to, co świeci po zmroku)."""
import numpy as np
from PIL import Image, ImageDraw

def rgb(c):
    if c is None: return (0,0,0,0)
    if isinstance(c,(tuple,list)): return tuple(c) if len(c)==4 else (*c,255)
    c=c.lstrip('#')
    v=[int(c[i:i+2],16) for i in range(0,len(c),2)]
    return tuple(v) if len(v)==4 else (*v,255)

def mix(a,b,t):
    a,b=rgb(a),rgb(b)
    return tuple(int(round(a[i]+(b[i]-a[i])*t)) for i in range(3))+(255,)

class C:
    def __init__(s,w,h,bg=None):
        s.w,s.h=w,h
        s.a=np.zeros((h,w,4),np.uint8); s.e=np.zeros((h,w,4),np.uint8)
        if bg: s.a[:]=rgb(bg)
        s.meta={}
    # --- maski
    def _m(s): return Image.new('1',(s.w,s.h),0)
    def m_poly(s,pts):
        im=s._m(); ImageDraw.Draw(im).polygon([tuple(map(round,p)) for p in pts],fill=1,outline=1); return np.array(im)
    def m_ell(s,cx,cy,rx,ry):
        y,x=np.mgrid[0:s.h,0:s.w]; return ((x-cx)/max(rx,.01))**2+((y-cy)/max(ry,.01))**2<=1
    def m_rect(s,x,y,w,h):
        m=np.zeros((s.h,s.w),bool); m[max(0,int(y)):max(0,int(y+h)),max(0,int(x)):max(0,int(x+w))]=True; return m
    def m_line(s,x0,y0,x1,y1,wd=1):
        im=s._m(); ImageDraw.Draw(im).line([round(x0),round(y0),round(x1),round(y1)],fill=1,width=wd); return np.array(im)
    @property
    def op(s): return s.a[...,3]>0
    # --- malowanie
    def fill(s,m,c,only=None,e=False):
        if only is not None: m=m&only
        c=rgb(c)
        if c[3]==0: s.a[m]=0; s.e[m]=0; return s
        if c[3]==255: s.a[m]=c
        else:
            t=c[3]/255; b=s.a[m].astype(float); o=b.copy()
            o[:,:3]=b[:,:3]*(1-t)+np.array(c[:3])*t; o[:,3]=np.maximum(b[:,3],c[3]); s.a[m]=o.astype(np.uint8)
        if e: s.e[m]=rgb(c)
        else: s.e[m]=0
        return s
    def px(s,x,y,c,e=False):
        x,y=int(round(x)),int(round(y))
        if 0<=x<s.w and 0<=y<s.h:
            s.a[y,x]=rgb(c); s.e[y,x]=rgb(c) if e else 0
    def get(s,x,y): return tuple(int(v) for v in s.a[y,x]) if 0<=x<s.w and 0<=y<s.h else (0,0,0,0)
    def rect(s,x,y,w,h,c,only=None,e=False): return s.fill(s.m_rect(x,y,w,h),c,only,e)
    def ell(s,cx,cy,rx,ry,c,only=None,e=False): return s.fill(s.m_ell(cx,cy,rx,ry),c,only,e)
    def poly(s,pts,c,only=None,e=False): return s.fill(s.m_poly(pts),c,only,e)
    def line(s,x0,y0,x1,y1,c,wd=1,only=None,e=False): return s.fill(s.m_line(x0,y0,x1,y1,wd),c,only,e)
    def art(s,rows,pal,x=0,y=0,flip=False,emis=''):
        for j,r in enumerate(rows):
            if flip: r=r[::-1]
            for i,ch in enumerate(r):
                if ch in ' .': continue
                s.px(x+i,y+j,pal[ch],e=ch in emis)
        return s
    def blit(s,o,x,y,flip=False):
        a,e=o.a,o.e
        if flip: a,e=a[:,::-1],e[:,::-1]
        x,y=int(round(x)),int(round(y))
        x0,y0=max(0,x),max(0,y); x1,y1=min(s.w,x+o.w),min(s.h,y+o.h)
        if x1<=x0 or y1<=y0: return s
        sa=a[y0-y:y1-y,x0-x:x1-x]; se=e[y0-y:y1-y,x0-x:x1-x]
        da=s.a[y0:y1,x0:x1]; de=s.e[y0:y1,x0:x1]
        t=sa[...,3:4].astype(float)/255
        out=da.astype(float); out[...,:3]=np.where(da[...,3:4]>0,da[...,:3]*(1-t)+sa[...,:3]*t,sa[...,:3]); out[...,3:4]=np.maximum(da[...,3:4],sa[...,3:4])
        m=sa[...,3]>0
        da[m]=out[m].round().astype(np.uint8)
        de[m]=se[m]
        return s
    def outline(s,c,diag=False):
        o=s.op; n=np.zeros_like(o)
        n[1:]|=o[:-1]; n[:-1]|=o[1:]; n[:,1:]|=o[:,:-1]; n[:,:-1]|=o[:,1:]
        if diag:
            n[1:,1:]|=o[:-1,:-1]; n[:-1,:-1]|=o[1:,1:]; n[1:,:-1]|=o[:-1,1:]; n[:-1,1:]|=o[1:,:-1]
        t=n&~o
        if 'by' in s.meta: t[max(0,s.meta['by']-1):]=False
        s.a[t]=rgb(c); return s
    def crop(s,x,y,w,h):
        o=C(w,h); o.a=s.a[y:y+h,x:x+w].copy(); o.e=s.e[y:y+h,x:x+w].copy(); return o
    def trim(s):
        ys,xs=np.where(s.op); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        o=s.crop(x0,y0,x1-x0,y1-y0); o.meta=dict(s.meta); return o,(int(x0),int(y0))
    def flipped(s):
        o=C(s.w,s.h); o.a=s.a[:,::-1].copy(); o.e=s.e[:,::-1].copy(); return o
    def img(s): return Image.fromarray(s.a,'RGBA')
    def eimg(s): return Image.fromarray(s.e,'RGBA')
    def save(s,p): s.img().save(p)

def sheet(items,cols,pad=2,bg=(70,80,130,255),scale=6):
    w=max(i.w for i in items)+pad; h=max(i.h for i in items)+pad
    rows=(len(items)+cols-1)//cols
    im=Image.new('RGBA',(cols*w+pad,rows*h+pad),bg)
    for k,i in enumerate(items):
        t=i.img(); im.paste(t,(pad+(k%cols)*w,pad+(k//cols)*h),t)
    return im.resize((im.width*scale,im.height*scale),Image.NEAREST)

def rng(seed): return np.random.RandomState(seed)

def noise2(w,h,cell,seed,wrap=False):
    """gładki szum wartości 0..1"""
    r=rng(seed); gw,gh=int(np.ceil(w/cell))+2,int(np.ceil(h/cell))+2
    g=r.rand(gh,gw)
    if wrap: g[:, int(w/cell)]=g[:,0]; g[int(h/cell)]=g[0]
    y,x=np.mgrid[0:h,0:w]/cell
    xi,yi=x.astype(int),y.astype(int); fx,fy=x-xi,y-yi
    fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
    return (g[yi,xi]*(1-fx)+g[yi,xi+1]*fx)*(1-fy)+(g[yi+1,xi]*(1-fx)+g[yi+1,xi+1]*fx)*fy
def fbm(w,h,cell,seed,oct=3):
    t=0;amp=1;s=0
    for o in range(oct):
        t=t+noise2(w,h,max(1.5,cell/2**o),seed+o*17)*amp; s+=amp; amp*=.5
    return t/s
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def bayer(w,h): return np.tile(B4,(h//4+1,w//4+1))[:h,:w]
def ramp_map(v,cols,strip=.25):
    """wartość 0..1 -> płaskie pasma z wąskim ditherem na styku"""
    h,w=v.shape; n=len(cols); t=np.clip(v,0,.9999)*n; i=np.floor(t); f=t-i
    d=bayer(w,h); up=(f>1-strip)&((f-(1-strip))/strip*.5>d*.999)
    dn=(f<strip)&(((strip-f)/strip)*.5>d*.999)
    i=np.clip(i+up-dn,0,n-1).astype(int)
    return np.array([rgb(c) for c in cols],np.uint8)[i]
