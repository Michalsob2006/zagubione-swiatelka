"""Buduje wszystkie grafiki gry do public/assets. Uruchom: tools/.venv/bin/python tools/art/build.py"""
import os,sys,json,hashlib,pickle,time
from concurrent.futures import ProcessPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'../../public/assets'); CACHE=os.path.join(HERE,'../.cache'); FONT=os.path.join(HERE,'Jersey15-Regular.ttf')
sys.path.insert(0,HERE); os.makedirs(CACHE,exist_ok=True); os.makedirs(OUT,exist_ok=True)
DEP={'props':['pix','props'],'chars':['pix','chars','npcs'],'portraits':['pix','chars','npcs','portraits'],'town':['pix','props','world'],'forest':['pix','props','world'],'bakery':['pix','props','world'],'scenes':['pix','props','scenes'],'font':['pix','font']}
def key(n): 
    h=hashlib.sha1()
    for f in DEP[n]: h.update(open(f'{HERE}/{f}.py','rb').read())
    return h.hexdigest()[:16]
def make(n):
    p=f'{CACHE}/{n}-{key(n)}.pkl'
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    if n=='props': import props; r=props.everything()
    elif n=='chars': import npcs; r=npcs.everyone()
    elif n=='portraits': import portraits; r=portraits.all_portraits()
    elif n in('town','forest','bakery'):
        import world; sp=make('props'); before=set(sp); c,M=(world.bakery_room if n=='bakery' else getattr(world,n))(sp); r=(c,M.finish(sp),{k:v for k,v in sp.items() if k not in before})
    elif n=='scenes':
        import scenes as s; sp=make('props'); r=dict(layers=dict(sky=s.sky(),mountains=s.mountains(),farwood=s.farwood(),village=s.village(),hill=s.hill(sp)),moon=s.moon(),ui={**s.icons(),'panel':s.panel(),'btn1':s.button(1),'btn0':s.button(0),'snowcap':s.snowcap(),'photo':s.frame_photo()})
    elif n=='font': import font; r=(font.atlas(font.small()),font.atlas(font.big(FONT)))
    for f in os.listdir(CACHE):
        if f.startswith(n+'-'): os.remove(f'{CACHE}/{f}')
    tmp=p+f'.{os.getpid()}'; pickle.dump(r,open(tmp,'wb')); os.replace(tmp,p); return r
def pack(sprites,name,W=1024):
    """półkowe pakowanie; dwa pliki: kolor i świecenie, wspólny układ"""
    from pix import C; import numpy as np
    from PIL import Image
    it=[]; 
    for k,s in sprites.items():
        t,(ox,oy)=s.trim(); by=s.meta.get('by',oy+t.h-1); it.append((k,t,ox-s.w//2,oy-by,s))
    it.sort(key=lambda q:-q[1].h); x=y=rowh=0; pos={}
    for k,t,ax,ay,s in it:
        if x+t.w+1>W: x=0; y+=rowh+1; rowh=0
        pos[k]=(x,y); x+=t.w+1; rowh=max(rowh,t.h)
    H=y+rowh; A=np.zeros((H,W,4),np.uint8); E=np.zeros((H,W,4),np.uint8); J={}
    for k,t,ax,ay,s in it:
        X,Y=pos[k]; A[Y:Y+t.h,X:X+t.w]=t.a; E[Y:Y+t.h,X:X+t.w]=t.e
        by=s.meta.get('by',ay*0+(int(np.where(s.op)[0].max()))); f=lambda p:[int(round(p[0]-s.w//2)),int(round(p[1]-by))]+list(p[2:])
        d=dict(r=[X,Y,t.w,t.h],o=[int(ax),int(ay)]); 
        if t.e[...,3].any(): d['e']=1
        for m in('lights','bulbs','smoke','hooks','balls'):
            if m in s.meta: d[m]=[f(p) for p in s.meta[m]]
        for m in('door','flame','bell'):
            if m in s.meta: d[m]=f(s.meta[m])
        J[k]=d
    Image.fromarray(A).save(f'{OUT}/{name}.png',optimize=True); Image.fromarray(E).save(f'{OUT}/{name}_e.png',optimize=True); return J
def main():
    t=time.time(); make('props')
    names=['chars','portraits','town','forest','bakery','scenes','font']
    with ProcessPoolExecutor(min(4,os.cpu_count() or 2)) as ex: R=dict(zip(names,ex.map(make,names)))
    P=dict(make('props')); P.update(R['bakery'][2]); 
    from pix import C,sheet
    S=R['scenes']; data={'maps':{}}
    data['world']=pack(P,'world')
    fr={}; an={}
    for who,A in R['chars'].items():
        an[who]={}
        for a,L in A.items():
            ids=[]
            for i,c in enumerate(L):
                if who in('wik','santa','baker','lamper') or c.h==48 and c.w==36: c.meta['by']=45 if who!='snowman' else 45
                k=f'{who}.{a}.{i}'; fr[k]=c; ids.append(k)
            an[who][a]=ids
    data['chars']=pack(fr,'chars'); data['anims']=an
    data['ui']=pack({**S['ui'],'moon':S['moon']},'ui',512); por={k:c for k,c in R['portraits'].items()}
    for c in por.values(): c.meta['by']=0
    data['portraits']=pack(por,'portraits',520)
    for n in('town','forest','bakery'): c,J,_=R[n]; c.img().save(f'{OUT}/ground_{n}.png',optimize=False,compress_level=9); data['maps'][n]=J
    data['layers']={}
    for n,c in S['layers'].items(): 
        c.img().save(f'{OUT}/layer_{n}.png',compress_level=9); data['layers'][n]={k:v for k,v in c.meta.items() if k in('bulbs','smoke','treetop','ground')}
        if c.e[...,3].any(): c.eimg().save(f'{OUT}/layer_{n}_e.png',compress_level=9); data['layers'][n]['e']=1
    (fi,fm),(bi,bm)=R['font']; fi.save(f'{OUT}/font.png'); bi.save(f'{OUT}/fontbig.png'); data['font']=fm; data['fontbig']=bm
    json.dump(data,open(f'{OUT}/data.json','w'),ensure_ascii=False,separators=(',',':'),default=lambda o:o.item() if hasattr(o,'item') else float(o))
    # pełny arkusz Wiktorii (podgląd / do dalszego użytku) i ikony aplikacji
    W=R['chars']['wik']; order=['walk_down','walk_up','walk_side','idle_down','idle_up','idle_side','pickup','joy','wave','reach']; sh=C(36*8,48*(len(order)+1))
    rows=[(a,False) for a in order[:3]]+[('walk_side',True)]+[(a,False) for a in order[3:]]
    for j,(a,fl) in enumerate(rows):
        for i,c in enumerate(W[a]): sh.blit(c,i*36,j*48,fl)
    D=f'{HERE}/../../docs'; os.makedirs(D,exist_ok=True); sh.img().save(f'{D}/wiktoria-spritesheet.png')
    from PIL import Image
    ic=R['portraits']['wik'].img().convert('RGB')
    for px,n in((192,'icon-192'),(512,'icon-512'),(1024,'icon-1024')): ic.resize((px,px),Image.NEAREST).save(f'{OUT}/{n}.png')
    ap=ic.resize((192,192),Image.NEAREST).resize((180,180),Image.LANCZOS); ap.save(f'{OUT}/apple-touch-icon.png')
    mk=Image.new('RGB',(80,80),(37,48,106)); mk.paste(ic.crop((0,0,64,64)),(8,8)); 
    e=ic.resize((80,80),Image.NEAREST); e.paste(ic,(8,8)); e.resize((512,512),Image.NEAREST).save(f'{OUT}/icon-maskable-512.png')
    print('gotowe w %.1fs'%(time.time()-t), {f:os.path.getsize(f'{OUT}/{f}')//1024 for f in sorted(os.listdir(OUT)) if os.path.isfile(f'{OUT}/{f}')})
if __name__=='__main__': main()
