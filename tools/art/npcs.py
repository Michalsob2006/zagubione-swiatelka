"""Mieszkańcy miasteczka i zwierzęta."""
from chars import *

def P(**k): return {**SK,**EYE,**GLS,**HAT,**k}
# --- Mikołaj -----------------------------------------------------------
SANTA=P(V='#ffffff',v='#dfe3f3',z='#b3bcda')
S_F=[
".........rrrrr.........",
".......rrRRRRRrr.......",
"......rRRqqRRRRRr......",
".....rRqqqRRRRRRRr.....",
".....rRqqRRRRRRrRRr....",
"....rRRqRRRRRRRrrRRr...",
"....wWWWWWWWWWWWWwRr...",
"...wWWWWWWWWWWWWWWwRr..",
"...wWWWwWWWWwWWWWwwWWw.",
"....vVSSSSSSSSSSVvWWWWw",
"....VVSSSSSSSSSSVVwWWwu",
"....VVVVVSSSSVVVVVuwu..",
"....VVSSSSSSSSSSVV.....",
"....VVSKKSSSSKKSVV.....",
"....VVSKKSSSSKKSVV.....",
"....VVSbbSnnSbbSVV.....",
"....VVbbvVnnVvbbVV.....",
"....VVVVVVVVVVVVVV.....",
"....vVVVVVmmVVVVVv.....",
"....vVVVVVVVVVVVVv.....",
".....vVVVVVVVVVVv......",
]
S_B=[r if i<9 else r for i,r in enumerate(S_F)]
def flat_back(rows,start,hair,light,dark):
    out=[]
    for j,r in enumerate(rows):
        if j<start: out.append(r); continue
        t=list(r)
        for i,ch in enumerate(t):
            if ch in'WwuRrq': continue
            if ch!='.': t[i]=hair if (i+j//3)%5 else light
        idx=[i for i,ch in enumerate(t) if ch in (hair,light)]
        if idx: t[idx[0]]=dark; t[idx[-1]]=dark
        out.append(''.join(t))
    return out
S_BK=flat_back(S_F,9,'V','V','v')
S_SD=[
"........rrrrr.........",
"......rrRRRRRrr.......",
".....rRRRRqqqRRr......",
"....rRRRRRRqqRRRr.....",
"...rRRrRRRRRRqRRr.....",
"..rRRrRRRRRRRRRRRr....",
"..rRrwWWWWWWWWWWWw....",
"..rRwWWWWWWWWWWWWWw...",
".WWwwWWWwWWWWwWWWw....",
"WWWWuvVVVVSSSSSSs.....",
"wWWwuvVVVSSSSSSSS.....",
".uwu.vVVVSSSVVVVV.....",
".....vVVVSSSSSSSS.....",
".....vVVVSSSSKKSS.....",
".....vVVVSSSSKKSSn....",
".....vVVVVSSbbSSnn....",
".....vVVVVVbVVVVn.....",
".....vVVVVVVVVVVVV....",
".....vVVVVVVVVmVVVV...",
"......vVVVVVVVVVVVV...",
".......vVVVVVVVVVV....",
]
RED={'c':'#c93440','l':'#ea5f58','k':'#99243f','j':'#fffaf2'}
def santa_beard(c,dir,top,sway,layer):
    if layer!='over' or dir=='up': return
    ox=0 if dir=='down' else 4
    for j,(a,b) in enumerate([(7,7),(7,7),(6,6),(5,5),(4,3),(2,2)]):
        c.rect(CX-a+ox,top+1+j,a+b,1,'#ffffff'); c.px(CX-a+ox,top+1+j,'#dfe3f3'); c.px(CX+b-1+ox,top+1+j,'#c4cbe4')
        if j%2: c.px(CX-2+ox+j%3,top+1+j,'#dfe3f3')
def santa(dir='down',**k):
    b=k.pop('blink',False); head={'down':S_F,'up':S_BK,'side':S_SD}[dir]
    if b and dir=='down':
        head=list(head); head[13]=head[13].replace('KK','SS'); head[14]=head[14].replace('KK','LL')
    st={'open':False,'width':19,'coatlen':13,'pal':SANTA,'scarf2':False,'sidew':15,'btn':'#f2d58a','hx':0}
    c=person(dir,head=head,hair=santa_beard,o=dict(coat=RED,scf=None,leg={'a':'#99243f','A':'#7a1d38','B':'#c93440'},boot={'o':'#3d3550','O':'#2a2038','f':'#fffaf2','F':'#d5d9ec'},mit={'1':'#4f7a5a','2':'#36584a'}),style=st,**k)
    return c

# --- piekarka ----------------------------------------------------------
B_PAL=P(T='#4f8f8a',t='#356a70',Q='#7dbcae',H='#b9b4c4',h='#dcd8e2',D='#827c96')
B_F=[
"......................",
"......................",
"......................",
".......tttttt.........",
".....ttTTTTTTtt.......",
"....tTTQQTTTTTTt......",
"...tTQQTTWTTTWTTt.....",
"...tTQTTTTTTTTTTt.....",
"..tTTTWTTTTWTTTTTt....",
"..tTTTTTTTTTTTWTTt....",
"..tTHhhhHHhhhHHTTt....",
"..tHhhSSSSSSShhHTt....",
"..tHhSSSSSSSSShHTt....",
"..tTSSDDSSSDDSSTTt....",
"..tTSSKSSSSSKSSTTt....",
"..tTSSKSSSSSKSSTTt....",
"..tTSbbSSnSSbbSTTt....",
"...tTbbSnnSSbbTTt.....",
"...tTSSMSSSMSSTTt.....",
"....tTSSMMMSSTTt......",
".....tTTSSSTTtt.......",
]
B_B=flat_back(B_F,10,'T','T','t')
APRON={'c':'#8a5a8c','l':'#ad7ba8','k':'#64406f','j':'#4a2f58'}
def apron(c,dir,top,sway,layer):
    if layer!='over': return
    if dir=='down':
        c.poly([(CX-5,top+4),(CX+5,top+4),(CX+6,top+13),(CX-6,top+13)],'#fff6e6')
        c.rect(CX+4,top+5,2,8,'#dcd3e0'); c.rect(CX-6,top+12,13,1,'#dcd3e0')
        c.rect(CX-3,top+7,6,1,'#e8c9b8'); c.rect(CX-3,top+8,6,3,'#fbead2')
        c.art(['r.r','rrr','.r.'],{'r':'#c93440'},CX-2,top+8)
def baker(dir='down',**k):
    b=k.pop('blink',False); head=B_F if dir!='up' else B_B
    if b: head=list(head); head[14]=head[14].replace('K','S'); head[15]=head[15].replace('K','L')
    return person('down' if dir=='side' else dir,head=head,hair=apron,o=dict(coat=APRON,scf=None,leg={'a':'#64406f','A':'#4a2f58','B':'#8a5a8c'},mit={'1':'#fbd9bd','2':'#eab595'}),style={'open':False,'width':17,'pal':B_PAL,'btn':'#8a5a8c','scarf2':False,'hx':1},**k)

# --- latarnik ----------------------------------------------------------
L_PAL=P(N='#3f4f7d',N2='#000',n='#e2a486',V='#e9e6ee',v='#b9b6cc',C='#2f3b63',c='#5e73a6',Y='#e3b451')
L_F=[
"......CCCCCCCCC.......",
"......CNccNNNNC.......",
"......CNccNNNNC.......",
"......CNcNNNNNC.......",
"......CNcNNNNNC.......",
"......CNcNNNNNC.......",
"......CYYYYYYYC.......",
"......CNNNNNNNC.......",
"...CCCCNNNNNNNCCCC....",
"...CcccccNNNNNNNNC....",
"....CCCCCCCCCCCCC.....",
"....vVSSSSSSSSSVv.....",
"....VSSVVSSSVVSSV.....",
"....VSSSSSSSSSSSV.....",
"....SSSKSSSSSKSSS.....",
"....SSSKSSSSSKSSS.....",
"....SbbSSnnSSSbbS.....",
"....sSbVVnnVVVbSs.....",
".....SVVVVVVVVVS......",
".....sSvVSSSVvSs......",
"......sSSSSSSSs.......",
]
L_B=flat_back(L_F,11,'V','V','v')
L_S=[
".....CCCCCCCCC........",
".....CNNNNccNC........",
".....CNNNNccNC........",
".....CNNNNNcNC........",
".....CNNNNNcNC........",
".....CNNNNNcNC........",
".....CYYYYYYYC........",
".....CNNNNNNNC........",
"..CCCCNNNNNNNCCCC.....",
"..CcccccNNNNNNNNC.....",
"...CCCCCCCCCCCCC......",
"...vVVVSSSSSSSS.......",
"...VVVSSSSSVVVS.......",
"...VVSSSSSSSSSS.......",
"...VVSSSSSSKSSS.......",
"...vVSnSSSSKSSSn......",
"....SSnSSbbSSSnnn.....",
"....sSSSSbVVVVVV......",
".....SSSSVVVVVVV......",
".....sSSSSSSMSS.......",
"......sSSSSSSs........",
]
NAVY={'c':'#4c659c','l':'#7892c4','k':'#374a7c','j':'#283562'}
def lamper(dir='down',**k):
    b=k.pop('blink',False); head={'down':L_F,'up':L_B,'side':L_S}[dir]
    if b: head=list(head); head[14]=head[14].replace('K','S'); head[15]=head[15].replace('K','L')
    return person(dir,head=head,o=dict(coat=NAVY,scf={'p':'#e9b44c','P':'#c9853a','t':'#94582f'},leg={'a':'#5b5670','A':'#413c56','B':'#7b7690'},mit={'1':'#a8683f','2':'#7c4632'}),style={'open':False,'width':14,'coatlen':14,'pal':L_PAL,'hx':1 if dir!='side' else 2,'btn':'#e3b451'},**k)

# --- dzieci i przechodnie (czapka z pomponem, dowolne kolory) ----------
K_F=[
"........WWW..........",
".......WWWWw.........",
"........wWw..........",
"......1113333........",
".....11222113........",
"....1122111113.......",
"...112211111133......",
"...112111111133......",
"...WWwWWWwWWWwW......",
"...WWWWWWWWWWWw......",
"...hHSSSSSSSSHd......",
"...HSSSSSSSSSSH......",
"...HSSSSSSSSSSd......",
"...HSSKSSSSKSSd......",
"...HSSKSSSSKSSd......",
"...HbbSSnnSSbbd......",
"...dSbSSMMSSbSd......",
"....sSSSSSSSSs.......",
".....ssSSSSss........",
]
K_S=[
"......WWW............",
".....wWWWW...........",
"......wWw............",
"......3331111........",
".....331112211.......",
"....33111112211......",
"...3311111112211.....",
"...3311111111211.....",
"...wWwWWWwWWWwWW.....",
"...wWWWWWWWWWWWW.....",
"...dHHhHSSSSSSS......",
"...dHhHHSSSSSSS......",
"...dHhHSSSSSSSS......",
"...dHHHSSSSSKSS......",
"...dHHSnSSSSKSSn.....",
"...dHHSSSbbSSSnn.....",
"....dHSSSSbSSMS......",
"....dsSSSSSSSSs......",
"......ssSSSSss.......",
]
def folk(dir='down',cap=('#e9b44c','#f7d98a','#bd7a35'),hair=('#8a5638','#b57a4a','#5d3629'),coat=NAVY,scf=None,leg=JEAN,kid=False,longhair=False,**k):
    pal=P(H=hair[0],h=hair[1],d=hair[2]); pal.update({'1':cap[0],'2':cap[1],'3':cap[2]})
    b=k.pop('blink',False); head={'down':K_F,'up':flat_back(K_F,10,'H','h','d'),'side':K_S}[dir]
    if b: head=[r.replace('K','S') if i==13 else r.replace('K','L') if i==14 else r for i,r in enumerate(head)]
    def hr(c,d,top,sway,layer):
        if not longhair or layer!='over': return
        if d=='down':
            for j in range(6 if not kid else 5):
                for x in (CX-8,CX+3): c.art(['dHhHd'],pal,x+(sway if j>3 else 0),top+j)
        elif d=='up':
            for j in range(7): c.art(['dHhHHhHHhHd'],pal,CX-6,top+j)
        else:
            for j in range(7): c.art(['dHhHHd'],pal,CX-7,top+j)
    st={'open':False,'width':13 if kid else 15,'coatlen':10 if kid else 12,'pal':pal,'hx':2 if dir!='side' else 2,'sidew':10 if kid else 11}
    c=person(dir,head=head,hair=hr,o=dict(coat=coat,scf=scf,leg=leg),style=st,**k)
    return c
GRN={'c':'#5f9a6a','l':'#93c48a','k':'#3f7058','j':'#2c5049'}
PUR={'c':'#9b6bb0','l':'#c79bd2','k':'#714a8c','j':'#523469'}
ORG={'c':'#d9824a','l':'#f2ab6c','k':'#a95a3c','j':'#7c3d35'}
TEAL={'c':'#4d9b9b','l':'#83c9bd','k':'#357279','j':'#27525e'}
FOLK={
 'zosia':dict(cap=('#e06a8c','#f7a3b4','#a8416c'),hair=('#c4753c','#e39a58','#8a4a2c'),coat=PUR,scf={'p':'#f7d98a','P':'#e9b44c','t':'#bd7a35'},kid=True,longhair=True),
 'antek':dict(cap=('#5f9a6a','#93c48a','#3f7058'),hair=('#5d4030','#8a6040','#3f2a28'),coat=ORG,scf={'p':'#fff0dc','P':'#e06a5c','t':'#b03048'},kid=True),
 'marta':dict(cap=('#f3ead8','#ffffff','#b8a99a'),hair=('#5a3a34','#85584a','#3b2529'),coat=TEAL,scf={'p':'#e06a5c','P':'#b03048','t':'#7f2140'},longhair=True),
 'jan':dict(cap=('#b03048','#e06a5c','#7f2140'),hair=('#6e6a78','#9a96a4','#4b4858'),coat={'c':'#8a6a4e','l':'#b38f68','k':'#654a40','j':'#473335'},scf={'p':'#93c48a','P':'#5f9a6a','t':'#3f7058'}),
 'ola':dict(cap=('#4d9b9b','#83c9bd','#357279'),hair=('#e0b25a','#f4d58a','#a87a3a'),coat={'c':'#c9485a','l':'#ec7a78','k':'#952f50','j':'#6b2142'},scf={'p':'#fff0dc','P':'#d9c0a8','t':'#a8917f'},longhair=True),
}
def folk_anims(n):
    f=lambda d,**k: folk(d,**{**FOLK[n],**k})
    return std(f)
def std(f):
    A={}
    for d in('down','up','side'):
        A['walk_'+d]=[f(d,ph=i/8) for i in range(8)]
        A['idle_'+d]=[f(d),f(d,hy=1),f(d,hy=1,blink=True),f(d,hy=1)]
    A['joy']=[f('down',crouch=1,arms='mid'),f('down',lift=2,arms='up'),f('down',lift=4,arms='up'),f('down',lift=2,arms='up'),f('down',arms='up'),f('down',arms='mid')]
    A['wave']=[f('down',arms='rup'),f('down',arms='rup2')]
    return A

# --- zwierzęta ---------------------------------------------------------
def cat_frames():
    pal={'O':OUT,'c':'#e89a4f','l':'#f9c582','k':'#b8653a','W':'#fff6e6','w':'#dccfd6','E':'#4b7a5a','n':'#d9707a'}
    sit=[
    "..c....c........",
    "..ck..kc........",
    "..cccccc........",
    ".ckcccckc.......",
    ".cEccccEc.......",
    ".cccWWccc.......",
    "..cWnnWc........",
    "...cWWcc....cc..",
    "..cWWWcck...ckc.",
    "..cWWWccck...kc.",
    ".ccWWWcckc...kc.",
    ".ccWWccccck.ckc.",
    ".cccWccckccckc..",
    ".cWWcWWccccck...",
    ]
    def mk(rows,fl=False):
        c=C(24,20); c.art(rows,pal,4,4); c.outline(OUT); return c
    b=[r.replace('E','k') if i==4 else r for i,r in enumerate(sit)]
    s2=list(sit)
    s2[7]="...cWWcc...cc..."; s2[8]="..cWWWcck..ckc.."; s2[9]="..cWWWccck..kc.."
    walk=[]
    for f in range(4):
        rows=[
        "...........c..c.",
        "c..........cccc.",
        "cc........ccccck",
        ".c........cEccEc",
        ".cc.......ccWnWc",
        "..cccccccccccWc.",
        "...cckcckccccc..",
        "...cccccccccWc..",
        "...cclllllccc...",
        ]
        L=[["...ck.k....cck..","..ck...k...c.ck.","..W....W..W....W"],["....ckk.....cc..","....ck.k...ckc..","....W..W...W.W.."],["...kck....kcc...","..k..ck..k..ck..","..W...W..W...W.."],["....kc......cc..","...k.ck....ckc..","...W..W....W.W.."]][f]
        walk.append(mk(rows+L))
    return {'idle_down':[mk(sit),mk(s2),mk(b),mk(s2)],'walk_side':walk}

def dog_frames():
    pal={'c':'#f3e6d2','l':'#ffffff','k':'#c8a98a','B':'#7a4a36','b':'#a0694a','E':'#33293a','n':'#33293a','T':'#e8707e','R':'#c93440'}
    def mk(rows):
        c=C(28,24); c.art(rows,pal,4,6); c.outline(OUT); return c
    head=[
    "............BB..BB..",
    "...........BbcccbB..",
    "...........BcccccB..",
    "k..........BcEccEB..",
    "ck.........BcccccB..",
    ".cc........cccnncc..",
    ]
    W=[]
    for f in range(4):
        body=["..ccccccccckRRRRRk..","...cbbcccccccccck...","...cbbbcccccccccc...","...kccccccccccckk..."]
        L=[["...ck.k.....ckk.....","..ck...k....c..k....","..k....k...ck...k..."],["....ckk......ck.....","....ck.k....ck.k....","....k..k....k..k...."],["...kck......kck.....","..k..ck....k..ck....","..k...k....k...k...."],["....kc.......kc.....","...k.ck.....k.ck....","...k..k.....k..k...."]][f]
        W.append(mk(head+body+L))
    sit=[
    "...BB....BB.....",
    "...BbccccbB.....",
    "...BccccccB.....",
    "...BcEccEcB.....",
    "...BcccnccB.....",
    "....ccnnnc......",
    "....cccTcc......",
    "....RRRRRR......",
    "...cclllcck.....",
    "...clllllcck.kk.",
    "...clllllccckck.",
    "...cllllccckkk..",
    "...cclcclcck....",
    "...kccckcckk....",
    ]
    s2=list(sit); s2[9]="...clllllcck..kk"; s2[10]="...clllllccckkck"
    b=list(sit); b[3]="...BckcckcB....."
    return {'idle_down':[mk(sit),mk(s2),mk(sit),mk(s2)],'walk_side':W}

def fox_frames():
    pal={'c':'#e07840','l':'#f7a860','k':'#a84a34','W':'#fff6ea','w':'#d8ccdc','K':'#3a2a3a','E':'#33293a'}
    def mk(rows):
        c=C(34,24); c.art(rows,pal,3,5); c.outline(OUT); return c
    head=[
    "......................K..K..",
    "......................cKcK..",
    "WW....................ccccc.",
    "Wccc.................ccEccEc",
    ".cccck..............cccccccK",
    "..ccccc..cccccccccccccWWWWW.",
    "...kccccccllllccccccccWWW...",
    ]
    W=[]
    for f in range(4):
        body=["....kccccccccccccccWWc......",".......cccccccccccWWc.......",".......kccccccccccck........"]
        L=[[".......ck..k....ck..k.......","......ck....k..ck....k......","......K.....K..K.....K......"],["........ckk......ck.........","........ck.k....ck.k........","........K..K....K..K........"],[".......kck......kck.........","......k..ck....k..ck........","......K...K....K...K........"],["........kc.......kc.........",".......k.ck.....k.ck........",".......K..K.....K..K........"]][f]
        W.append(mk(head+body+L))
    sit=[
    ".........K....K.............",
    ".........cK..Kc.............",
    ".........cccccc.............",
    "........cccccccc............",
    "........cEccccEc............",
    "........WWccccWW............",
    ".........WWKKWW.............",
    "..........cWWc......Wc......",
    ".........cWWWWc....WWcc.....",
    ".........cWWWWcc...Wcccc....",
    "........ccWWWWccc..cccck....",
    "........cccWWcccckccccck....",
    "........kccccccckccccck.....",
    "........kKccccKkkcckkk......",
    ".........K....K.............",
    ]
    b=list(sit); b[4]="........ckcccckc............"
    return {'idle_down':[mk(sit),mk(sit),mk(b),mk(sit)],'walk_side':W}

def owl_frames():
    pal={'c':'#a89078','l':'#d8c4a4','k':'#6e5a58','W':'#fff6ea','Y':'#f7c84a','K':'#33293a','n':'#e39a58','q':'#8a7468'}
    a=[
    "..k........k..",
    "..kk......kk..",
    "..kckkkkkkck..",
    ".kcWWWccWWWck.",
    ".kWYYWWWYYWWk.",
    ".kWYKWWWKYWWk.",
    ".kWWWWnnWWWWk.",
    ".kcWWWnnWWWck.",
    "kccclWWWWlccck",
    "kqcllclclllcqk",
    "kqclclllclcqqk",
    "kqqllclclllqqk",
    ".kqclllclcqqk.",
    "..kqqllllqqk..",
    "...kn.kk.nk...",
    ]
    b=list(a); b[4]=".kWWWWWWWWWWk."; b[5]=".kWkkWWWkkWWk."
    def mk(r,dx=0):
        c=C(20,20); c.art(r,pal,3+dx,3); c.outline(OUT); return c
    return {'idle_down':[mk(a),mk(a),mk(b),mk(a)]}

def bird_frames():
    pal={'c':'#7f90b8','k':'#566490','R':'#e06a4c','W':'#f3ecec','K':'#2a2038','n':'#e3b451'}
    a=["..cc...",".cKc...","ncRRcc.",".RRRcck",".WRRkk.","..n.n.."]
    b=[".......","..cc...",".cKRcck","nRRRck.",".WRRkk.","..n.n.."]
    f1=["kk...kk",".kccck.","ncKcc..",".cRRck.","..W...."]; f2=[".......","..cc...","ncKccck",".kRRkk.","k.W..k."]
    def mk(r):
        c=C(11,10); c.art(r,pal,2,2); c.outline(OUT); return c
    return {'idle_down':[mk(a),mk(a),mk(b),mk(b)],'fly':[mk(f1),mk(f2)]}

def snowman():
    """bałwan Bolek"""
    def mk(d=0,blink=0):
        c=C(36,48)
        for cy,r in((36,10.5),(23,7.6)):
            cy=cy+ (d if r<9 else 0)
            c.ell(17.5,cy,r+.3,r-.3,'#a9b8e2'); c.ell(16.8,cy-1,r-.8,r-1.2,'#dbe4f7',only=c.op); c.ell(15.6,cy-2,r-2.8,r-3.2,'#fbfdff',only=c.op)
        y=d
        c.rect(12,20+y,2,2,'#33293a') if not blink else c.rect(12,21+y,2,1,'#33293a')
        c.rect(19,20+y,2,2,'#33293a') if not blink else c.rect(19,21+y,2,1,'#33293a')
        c.rect(15,23+y,7,2,'#ee8a3c'); c.px(21,24+y,'#b8562e'); c.px(22,23+y,'#ee8a3c'); c.rect(15,24+y,6,1,'#c96a34')
        for x,yy in((12,26),(14,27),(16,27),(18,27),(20,26)): c.px(x,yy+y,'#4b3a4e')
        # szalik
        c.rect(10,29+y,16,3,'#5f9a6a'); 
        for x in range(10,26,4): c.rect(x,29+y,2,3,'#93c48a')
        c.rect(22,32+y,4,7,'#5f9a6a'); c.rect(22,34+y,4,1,'#93c48a'); c.rect(22,37+y,4,1,'#93c48a'); c.rect(25,32+y,1,7,'#3f7058')
        for yy in(36,41): c.rect(16,yy,2,2,'#4b3a4e')
        # patyki
        c.line(7,34,1,27+y,'#7a5040'); c.line(3,29,1,31,'#7a5040'); c.line(28,34,34,28+y,'#7a5040'); c.line(32,30,34,33,'#7a5040')
        # melonik
        c.rect(9,15+y,17,2,'#4a4468'); c.rect(12,7+y,11,8,'#4a4468'); c.rect(13,8+y,2,6,'#6d6794'); c.rect(12,13+y,11,2,'#c93440'); c.rect(9,16+y,17,1,'#332e50'); c.rect(12,6+y,10,1,'#eef3ff'); c.rect(10,14+y,2,1,'#eef3ff')
        c.outline(OUT); return c
    return {'idle_down':[mk(),mk(1),mk(1,1),mk(1)]}

def deer_frames():
    """renifer - do sań w finale i na jarmark"""
    pal={'c':'#a8714c','l':'#d09a68','k':'#7a4a3a','W':'#f7e8d4','A':'#e2c08a','K':'#33293a','R':'#e8404a','r':'#ff9a8a','B':'#c93440'}
    W=[]
    top=[
    "...................A...A..A.",
    "..................AA.A.AAA..",
    "...................AAA.A....",
    ".....................AAA....",
    "....................ccc.....",
    "...................kcccck...",
    "....................cccKcc..",
    "....................ccccccR.",
    "...................cccccWWR.",
    "W.................cccc......",
    "Wccccccccccccccccccck.......",
    ".cclllllBBlllcccccck........",
    ".cccclllBBllcccccck.........",
    ".kcccccWBBWcccccck..........",
    "..kkccccccccckkkk...........",
    ]
    LL=[["..ck..k......ck..k..","..k....k....ck....k.",".k......k...k......k"],["...ckk........ckk...","..kk..kk....kk..kk..",".k......k..k......k."],["...kck.......kck....","...k..k......k..k...","...k..k......k..k..."],["..kk..ck....kk..ck..",".k.....k...k.....k..","k......k..k......k.."]]
    for f in range(4):
        c=C(34,26); c.art(top+LL[f],pal,3,4); c.outline(OUT); W.append(c)
    return {'walk_side':W,'idle_side':[W[2]]*4}

def everyone():
    A={'wik':wik_anims(),'santa':std(santa),'baker':std(baker),'lamper':std(lamper),
       'cat':cat_frames(),'dog':dog_frames(),'fox':fox_frames(),'owl':owl_frames(),'bird':bird_frames(),'snowman':snowman(),'deer':deer_frames()}
    for n in FOLK: A[n]=folk_anims(n)
    return A
if __name__=='__main__':
    A=everyone(); it=[]
    for n in('wik','santa','baker','lamper','zosia','antek','marta','jan','ola'):
        it+=[A[n][k][i] for k,i in(('idle_down',0),('idle_side',0),('idle_up',0),('walk_side',0),('walk_down',2),('joy',2))]
    sheet(it,18,scale=3).save('/private/tmp/claude-501/s/947813750241/scratchpad/npc.png')
    it=[A['wik']['idle_down'][0],A['wik']['idle_side'][0],A['cat']['idle_down'][0],A['cat']['walk_side'][0],A['dog']['idle_down'][0],A['dog']['walk_side'][0],A['fox']['idle_down'][0],A['fox']['walk_side'][0],A['owl']['idle_down'][0],A['bird']['idle_down'][0],A['bird']['fly'][0],A['snowman']['idle_down'][0],A['deer']['walk_side'][0],A['deer']['walk_side'][1]]
    sheet(it,7,scale=5).save('/private/tmp/claude-501/s/947813750241/scratchpad/ani.png')
