"""Postacie: jeden wspólny szkielet (przód/tył/bok), różne głowy i stroje."""
import math
from pix import *

OUT='#2a2038'
FW,FH=36,48; CX,FY=18,45     # rozmiar klatki, środek i linia stóp

SK={'S':'#fbd9bd','s':'#eab595','b':'#f3a08e','M':'#c0525c','m':'#e0808a','n':'#e2a486'}
HAIR={'D':'#7a5230','d':'#a87542','H':'#d3a261','h':'#eac787','i':'#f8e3b2'}
HAT={'R':'#d23b45','r':'#9c2440','q':'#ec6a62','W':'#fffaf2','w':'#d5d9ec','u':'#a9b3d6'}
GLS={'G':'#d9975f','g':'#fff3da'}
EYE={'K':'#33293a','E':'#5d7a70','e':'#a9c9b4','L':'#4b3328'}
WIK={**SK,**HAIR,**HAT,**GLS,**EYE,'O':OUT}

W_FRONT=[
"........rrrrr.........",
"......rrRRRRRrr.......",
".....rRRqqRRRRRrr.....",
"....rRqqqRRRRRRRRr....",
"....rRqqRRRRRRRrRRr...",
"...rRRqRRRRRRRRrrRRr..",
"...wWWWWWWWWWWWWwrRr..",
"..wWWWWWWWWWWWWWWwRr..",
"..wWWWwWWWWwWWWWwwWWw.",
"..dwwhhhiidhhhwwuWWWWw",
".dHhhiihSSSShhhhHwWWwu",
".dHhihSSSSSSSShihHuwu.",
".dHhhSLLSSSSLLShhHd...",
".dHhsGGGsSSsGGGshHd...",
".dHhGKKgGGGGKKgGhHd...",
".dHhGKEgGSSGKEgGhHd...",
".dHhGEeSGSSGEeSGhHd...",
".dHhsGGGbSSbGGGshHd...",
".dHHhSbbSnnSbbShHHd...",
".dHhHsSSmMMmSSsHhHd...",
".dHhHdsSSSSSSsdHhHd...",
]
W_FRONT_BLINK=list(W_FRONT)
W_FRONT_BLINK[14]=".dHhGSSSGGGGSSSGhHd..."
W_FRONT_BLINK[15]=".dHhGSSSGSSGSSSGhHd..."
W_FRONT_BLINK[16]=".dHhGLLLGSSGLLLGhHd..."
W_FRONT_JOY=list(W_FRONT)
W_FRONT_JOY[14]=".dHhGSLSGGGGSLSGhHd..."
W_FRONT_JOY[15]=".dHhGLSLGSSGLSLGhHd..."
W_FRONT_JOY[16]=".dHhGSSSGSSGSSSGhHd..."
W_FRONT_JOY[19]=".dHhHsSSMWWMSSsHhHd..."
W_FRONT_JOY[20]=".dHhHdsSSMMSSsdHhHd..."
W_BACK=[
"........rrrrr.........",
"......rrRRRRRrr.......",
".....rRRRRRRqqRrr.....",
"....rRRRRRRRRqqRRr....",
"...rRRrRRRRRRRqqRr....",
"..rRRrrRRRRRRRRqRRr...",
"..rRrwWWWWWWWWWWWWw...",
"..rRwWWWWWWWWWWWWWWw..",
".wWWwwWWWWwWWWWwWWWw..",
"wWWWWuwwwhhhdhhhwwwd..",
"uwWWwHhhhiihdhiihhHHd.",
".uwuHHhhiihhdhhiihhHd.",
"...dHHhhihhHdHhhihhHd.",
"...dHHhhihhHdHhhihhHd.",
"...dHhhhihHHdHHhihhHd.",
"...dHhhihhHHdHHhhihHd.",
"...dHhhihhHdHdHhhihHd.",
"...dHhhihHHdHdHHhihHd.",
"...dHhhihHHdHHdHhihHd.",
"...dHhhihHdHHHdHhihHd.",
"...dHhhhiHdHhHdHihhHd.",
]
# bok: patrzy w prawo
W_SIDE=[
".......rrrrrr.........",
".....rrRRRRRRrr.......",
"....rRRRRRqqqRRr......",
"...rRRrRRRRRqqRRr.....",
"..rRRrRRRRRRRRqRRr....",
"..rRrrRRRRRRRRRRRr....",
".rRrwWWWWWWWWWWWWWw...",
".rRwWWWWWWWWWWWWWWWw..",
".WWwwWWWwWWWWwWWWWw...",
"WWWWuwwwhhiihhhwwwu...",
"wWWwudHhhiihhiihSSs...",
".uwudHHhhihhhihSSSS...",
"....dHhhihhhihSSLLL...",
"....dHhhihhHhhSGGGGG..",
"....dHhhihHHhGGGKKgG..",
"....dHhihhHHhsSGKEgG..",
"....dHhihHHHhsSGEeSG..",
"....dHhihHHhihSbGGGn..",
"....dHhhihHhihSbbSSS..",
"....dHHhihHhhhsSSMm...",
"....dHHhhiHHhhdsSSs...",
]
W_SIDE_BLINK=list(W_SIDE)
W_SIDE_BLINK[14]="....dHhhihHHhGGGSSSG.."
W_SIDE_BLINK[15]="....dHhihhHHhsSGSSSG.."
W_SIDE_BLINK[16]="....dHhihHHHhsSGLLLG.."

COAT={'c':'#dcc3a0','l':'#f0dfc2','k':'#b8956f','j':'#8d6a55'}
SWE={'x':'#b03048','X':'#7f2140','y':'#fff0dc'}
SCF={'p':'#f3ead8','P':'#a8917f','t':'#7f6a63'}
JEAN={'a':'#7f9fcc','A':'#56719f','B':'#a4c0e4'}
BOOT={'o':'#8a5638','O':'#5d3629','f':'#fff4e0','F':'#d6cbd0'}
MIT={'1':'#fffaf2','2':'#cfc9da'}
BASE=dict(coat=COAT,swe=SWE,scf=SCF,leg=JEAN,boot=BOOT,mit=MIT)

def boot(c,x,y,B,w=5,toe=0):
    """but o szerokości w, podeszwa na y"""
    c.rect(x,y-4,w,1,B['f']); c.px(x+w-1,y-4,B['F'])
    c.rect(x,y-3,w,3,B['o']); c.rect(x,y-1,w,1,B['O'])
    c.px(x+w-1,y-3,B['O'])
    if toe>0: c.rect(x+w,y-2,1,2,B['o']); c.px(x+w,y-1,B['O'])
    if toe<0: c.rect(x-1,y-2,1,2,B['o']); c.px(x-1,y-1,B['O'])

def scarf_pattern(c,m,S,seed=3):
    c.fill(m,S['p'])
    y,x=np.mgrid[0:c.h,0:c.w]
    c.fill(m&(((x*2+y*3+seed)%7<2)|((x-y*2+seed)%9==0)),S['P'])

def person(dir='down',ph=None,bob=0,arms='swing',head=None,hair=None,o=None,hy=0,blink=False,style=None,
           crouch=0,lift=0,sway=0,item=None):
    """dir: down/up/side; ph: faza chodu 0..1 lub None (stoi)"""
    o={**BASE,**(o or {})}; st={'coatlen':12,'width':15,'open':True,'legs':True,**(style or {})}
    c=C(FW,FH); K,J,S,B,M=o['coat'],o['leg'],o['scf'],o['boot'],o['mit']
    s=0 if ph is None else math.sin(ph*2*math.pi); co=0 if ph is None else math.cos(ph*2*math.pi)
    if ph is not None: bob=-1 if abs(s)>.75 else 0
    base=FY-lift; top=base-19+bob+crouch           # linia ramion
    hip=base-9+bob+crouch
    w=st['width']; x0=CX-w//2; L=st['coatlen']
    hh=len(head)
    if dir in('down','up'):
        lf=round(max(0,s)*3); rf=round(max(0,-s)*3)
        # nogi
        for (lx,f,dk) in ((CX-6,lf,0),(CX+1,rf,1)):
            c.rect(lx,hip,5,base-f-4-hip,J['a']); c.rect(lx+(4 if dk else 3),hip,1 if dk else 2,base-f-4-hip,J['A'])
            if not dk: c.rect(lx,hip,1,base-f-4-hip,J['B'])
            boot(c,lx,base-f,B)
        # płaszcz
        body=c.m_poly([(x0+1,top),(x0+w-2,top),(x0+w-1,top+3),(x0+w,top+L),(x0-1,top+L),(x0,top+3)])
        c.fill(body,K['c'])
        c.fill(body&c.m_rect(CX+4,top,20,20),K['k']); c.fill(body&c.m_rect(x0-1,top,3,20),K['l'])
        c.rect(x0-1,top+L,w+2,1,K['j'],only=body)
        if dir=='down':
            if st['open']:
                X=o['swe']; ww=6
                c.poly([(CX-2,top),(CX+2,top),(CX+3,top+L-1),(CX-3,top+L-1)],X['x'])
                for yy in (top+5,top+9):
                    for i,xx in enumerate(range(CX-3,CX+4)):
                        if (i+yy)%2: c.px(xx,yy,X['y'])
                c.rect(CX-3,top+7,7,1,X['X'])
                c.line(CX-3,top,CX-4,top+L,K['j']); c.line(CX+3,top,CX+4,top+L,K['j'])
                c.rect(CX-5,top+1,2,4,K['l']); c.rect(CX+4,top+1,2,4,K['c'])
            else:
                c.line(CX,top,CX,top+L,K['j'])
                for yy in (top+4,top+7,top+10): c.px(CX-2,yy,st.get('btn','#f2d58a'))
            c.rect(x0+1,top+L-4,3,1,K['k']); c.rect(x0+w-4,top+L-4,3,1,K['j'])
        else:
            c.line(CX,top+4,CX,top+L,K['k']); c.rect(x0+3,top+7,w-6,1,K['k']); c.px(CX,top+7,K['j'])
        # ręce
        al=round(s*2) if ph is not None else 0
        def arm(xa,dy,dark,up=0):
            if up:
                hx=xa+(-1 if xa<CX else 1)
                c.rect(hx,top-up,4,up+3,K['k'] if dark else K['c'])
                c.rect(hx,top-up,1,up+3,K['l'] if not dark else K['c'])
                c.rect(hx+3,top-up,1,up+3,K['j'] if dark else K['k'])
                c.rect(hx,top-up-3,4,3,M['1']); c.rect(hx+3,top-up-3,1,3,M['2'])
            else:
                c.rect(xa,top+1,4,8+dy,K['k'] if dark else K['c'])
                c.rect(xa,top+1,1,8+dy,K['l'] if not dark else K['c']); c.rect(xa+3,top+2,1,7+dy,K['j'] if dark else K['k'])
                c.rect(xa,top+8+dy,4,3,M['1']); c.rect(xa+3,top+8+dy,1,3,M['2'])
        lxa,rxa=x0-3,x0+w-1
        if arms=='swing': arm(lxa,-al if dir=='down' else -al,0); arm(rxa,al,1)
        elif arms=='up': arm(lxa,0,0,up=9); arm(rxa,0,1,up=9)
        elif arms=='rup': arm(lxa,0,0); arm(rxa,0,1,up=9)
        elif arms=='rup2': arm(lxa,0,0); arm(rxa,0,1,up=7)
        elif arms=='mid': arm(lxa,0,0,up=3); arm(rxa,0,1,up=3)
        elif arms=='front':
            for xa,d in ((lxa+1,0),(rxa-1,1)):
                c.rect(xa,top+1,4,5,K['k'] if d else K['c'])
            c.rect(lxa+3,top+6,5,3,K['c']); c.rect(rxa-4,top+6,5,3,K['k'])
            c.rect(CX-4,top+6,4,3,M['1']); c.rect(CX,top+6,4,3,M['2'])
        # szalik
        sy=top-1
        if S and dir=='down':
            m=c.m_poly([(CX-6,sy),(CX+6,sy),(CX+5,sy+3),(CX-5,sy+3)])
            scarf_pattern(c,m,S,5); c.rect(CX-5,sy+3,11,1,S['t'],only=m)
            m=c.m_rect(CX+1,sy+3,4,8); scarf_pattern(c,m,S,8); c.rect(CX+4,sy+3,1,8,S['t']); c.px(CX+1,sy+11,S['p']);c.px(CX+3,sy+11,S['p'])
        elif S:
            m=c.m_rect(CX-6,sy,13,3); scarf_pattern(c,m,S,5)
    else:   # bok w prawo
        fr=(round(co*4),round(max(0,-s)*3)); bk=(round(-co*4),round(max(0,s)*3))
        if ph is None: fr=(1,0); bk=(-1,0)
        for (fx,f,dk) in ((bk[0],bk[1],1),(fr[0],fr[1],0)):
            kx=CX-3; tx=CX-3+fx
            for i,yy in enumerate(range(hip,base-f-4)):
                t=i/max(1,base-f-5-hip); xx=round(kx+(tx-kx)*t)
                c.rect(xx,yy,5,1,J['A'] if dk else J['a'])
                if not dk: c.px(xx+4,yy,J['B'])
            boot(c,tx,base-f,B,toe=1)
        bx=CX-6; bw=st.get('sidew',11)
        body=c.m_poly([(bx+1,top),(bx+bw-2,top),(bx+bw-1,top+4),(bx+bw+0,top+L),(bx-1,top+L),(bx,top+4)])
        c.fill(body,K['c']); c.fill(body&c.m_rect(bx-1,top,3,20),K['k']); c.fill(body&c.m_rect(bx+bw-2,top,4,20),K['l'])
        if st['open']: c.rect(bx+bw-1,top+2,2,L-2,o['swe']['x'],only=body)
        c.rect(bx-1,top+L,bw+3,1,K['j'],only=body)
        # szalik z powiewającym końcem
        if S:
            m=c.m_rect(CX-6,top-1,12,4); scarf_pattern(c,m,S,5); c.rect(CX-6,top+2,12,1,S['t'])
        # ręka
        def sarm(dx):
            sx,syy=CX-2,top+2
            for i in range(8):
                t=i/7; xx=round(sx+dx*t)
                c.rect(xx,syy+i,4,1,K['c']); c.px(xx,syy+i,K['k']); c.px(xx+3,syy+i,K['l'])
                c.px(xx-1,syy+i,K['j'])
            c.rect(round(sx+dx),syy+7,4,3,M['1']); c.rect(round(sx+dx),syy+9,4,1,M['2'])
        if arms=='swing': sarm(round(-co*4) if ph is not None else 0)
        elif arms=='reach':
            c.rect(CX+1,top+3,8,4,K['c']); c.rect(CX+1,top+6,8,1,K['k']); c.rect(CX+8,top+3,3,4,M['1'])
    # głowa
    hx=CX-len(head[0])//2+st.get('hx',0); yy=top-hh+2+hy
    pal=st.get('pal',WIK)
    if hair: hair(c,dir,top,sway,'under')
    c.art(head,pal,hx,yy)
    if S and st.get('scarf2',True):
        if dir=='down':
            m=c.m_poly([(CX-6,top+1),(CX+6,top+1),(CX+5,top+4),(CX-5,top+4)])
            scarf_pattern(c,m,S,5); c.rect(CX-5,top+4,11,1,S['t'],only=m)
            if arms!='front':
                m=c.m_rect(CX,top+5,5,7); scarf_pattern(c,m,S,8); c.rect(CX+4,top+5,1,7,S['t'])
                for xx in (CX,CX+2,CX+4): c.px(xx,top+12,S['p'])
        elif dir=='side':
            m=c.m_poly([(CX-3,top+1),(CX+5,top+1),(CX+5,top+4),(CX-4,top+4)])
            scarf_pattern(c,m,S,5); c.rect(CX-4,top+4,10,1,S['t'],only=m)
            m=c.m_rect(CX+2,top+5,4,6); scarf_pattern(c,m,S,9); c.rect(CX+2,top+5,1,6,S['t'])
            c.px(CX+3,top+11,S['p']); c.px(CX+5,top+11,S['p'])
    if hair: hair(c,dir,top,sway,'over')
    if item: item(c,top)
    c.outline(OUT)
    return c

def wik_hair(c,dir,top,sway,layer):
    """długie, falujące włosy opadające na ramiona"""
    h=HAIR
    if layer=='under': return
    if dir=='down':
        L=["dHhHd","dHhhd","dhhHd","dHihHd","dHihHd",".dHihd",".dHhHd",".dHhd","..dHd","..dd."]
        for j,r in enumerate(L):
            sx=0 if j<4 else sway
            c.art([r],h,CX-10+sx,top+1+j)
            c.art([r[::-1]],h,CX+8-len(r)+sx-0,top+1+j)
    elif dir=='up':
        L=["dHhhihHdHHHdHhihHd","dHhhihHdHhHdHhihHd","dHhihHHdHhHdHHihHd","dHhihHdHHhHHdHihHd",".dHhihdHhhHHdihHd.",".dHhhihHdhHdHihHd.","..dHhihHdHHdihHd..","..dHHhihHdHihHHd..","...ddHhHddHhHdd...",".....ddd..ddd....."]
        for j,r in enumerate(L): c.art([r],h,CX-8+(0 if j<4 else sway),top+1+j)
    else:
        L=["dHHhihHHhd","dHhhihHhHd","dHhihHHhHd","dHhihHhHd.",".dHhihhHd.",".dHhhihHd.","..dHhihd..","..dHHhhd..","...dHHd...","....dd...."]
        for j,r in enumerate(L): c.art([r],h,CX-7+(0 if j<3 else sway),top+1+j)

def wik(dir='down',**k):
    blink=k.pop('blink',False); joy=k.pop('joy',False)
    head={'down':W_FRONT_JOY if joy else W_FRONT_BLINK if blink else W_FRONT,'up':W_BACK,'side':W_SIDE_BLINK if blink else W_SIDE}[dir]
    st={'hx':{'down':1,'up':-0,'side':0}[dir]}
    return person(dir,head=head,hair=wik_hair,style=st,**k)

def wik_anims():
    A={}
    for d in('down','up','side'):
        A['walk_'+d]=[wik(d,ph=i/8,sway=[0,0,1,1,0,0,-1,-1][i] if d!='side' else [-1,-1,0,0,-1,-1,0,0][i]) for i in range(8)]
        A['idle_'+d]=[wik(d),wik(d,bob=0,hy=1),wik(d,hy=1,blink=True),wik(d,hy=1)]
    A['pickup']=[wik('down',crouch=1,arms='front'),wik('down',crouch=3,arms='front',blink=True),wik('down',crouch=1,arms='mid'),wik('down',arms='up'),wik('down',arms='up',joy=True)]
    A['joy']=[wik('down',crouch=2,arms='mid',joy=True),wik('down',lift=3,arms='up',joy=True),wik('down',lift=5,arms='up',joy=True,sway=1),wik('down',lift=3,arms='up',joy=True,sway=-1),wik('down',crouch=1,arms='up',joy=True),wik('down',arms='mid',joy=True)]
    A['wave']=[wik('down',arms='rup',joy=True),wik('down',arms='rup2',joy=True)]
    A['reach']=[wik('up',arms='rup'),wik('up',arms='rup',lift=1)]
    return A

if __name__=='__main__':
    A=wik_anims(); fr=[A['idle_down'][0],A['idle_up'][0],A['idle_side'][0],A['walk_down'][2],A['walk_side'][0],A['walk_side'][2],A['pickup'][1],A['joy'][2]]
    sheet(fr,4,scale=9).save('/private/tmp/claude-501/s/947813750241/scratchpad/wik.png')
