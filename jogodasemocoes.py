# ╔══════════════════════════════════════════════════════════════╗
# ║   JOGO DAS EMOÇÕES — TEA                                     ║
# ║   3 modos: Livre | Fonoaudióloga | Psiquiatra                ║
# ╚══════════════════════════════════════════════════════════════╝

import pygame, sys, math, random, struct, threading
pygame.init()

# ── Voz ──────────────────────────────────────────────────────────
def falar(texto):
    def _f():
        try:
            import pyttsx3
            e = pyttsx3.init()
            e.setProperty("rate", 120)
            for v in e.getProperty("voices"):
                if any(x in v.id.lower() for x in ["brazil","portuguese","brasil"]):
                    e.setProperty("voice", v.id); break
            e.say(texto); e.runAndWait()
        except: pass
    threading.Thread(target=_f, daemon=True).start()

# ── Áudio ────────────────────────────────────────────────────────
class Mudo:
    def play(self): pass

AUDIO_OK = False
try:
    pygame.mixer.pre_init(44100,-16,2,512); pygame.mixer.init(); AUDIO_OK=True
except: pass

def tom(freq, dur, vol=0.4):
    if not AUDIO_OK: return Mudo()
    try:
        n=int(44100*dur); buf=bytearray(n*4)
        for i in range(n):
            v=max(-32768,min(32767,int(math.sin(2*math.pi*freq*i/44100)*vol*32767)))
            struct.pack_into("<hh",buf,i*4,v,v)
        return pygame.mixer.Sound(buffer=bytes(buf))
    except: return Mudo()

snd_ok    = tom(660,0.10)
snd_err   = tom(220,0.15)
snd_click = tom(440,0.06)

# ── Janela ────────────────────────────────────────────────────────
W,H = 920,660
screen = pygame.display.set_mode((W,H))
pygame.display.set_caption("Jogo das Emoções — TEA")
clock = pygame.time.Clock()

BG    = (248,244,255)
DARK  = (50,40,100)
WHITE = (255,255,255)
SHADOW= (220,210,240)
GREEN = (50,190,100)
RED   = (220,70,70)
BLUE  = (80,140,220)

fnt_titulo = pygame.font.SysFont("Arial",40,bold=True)
fnt_perg   = pygame.font.SysFont("Arial",30,bold=True)
fnt_nome   = pygame.font.SysFont("Arial",24,bold=True)
fnt_small  = pygame.font.SysFont("Arial",18)
fnt_cena   = pygame.font.SysFont("Arial",20)
fnt_menu   = pygame.font.SysFont("Arial",21,bold=True)
fnt_intens = pygame.font.SysFont("Arial",26,bold=True)

# ══════════════════════════════════════════════════════════════════
# ROSTOS DESENHADOS
# ══════════════════════════════════════════════════════════════════
def c(s,col,x,y,r):   pygame.draw.circle(s,col,(int(x),int(y)),max(1,int(r)))
def el(s,col,x,y,rw,rh):
    pygame.draw.ellipse(s,col,pygame.Rect(int(x-rw),int(y-rh),max(2,int(rw*2)),max(2,int(rh*2))))

def rosto_base(s,cx,cy,r,cor,bochecha=(255,180,170)):
    c(s,(200,190,220),cx+4,cy+5,r)
    c(s,cor,cx,cy,r)
    el(s,bochecha,cx-r*.42,cy+r*.18,r*.20,r*.12)
    el(s,bochecha,cx+r*.42,cy+r*.18,r*.20,r*.12)
    el(s,WHITE,cx-r*.30,cy-r*.15,r*.16,r*.18)
    el(s,WHITE,cx+r*.30,cy-r*.15,r*.16,r*.18)

def olhos(s,cx,cy,r,p=(50,30,80)):
    c(s,p,cx-r*.30,cy-r*.15,r*.10); c(s,p,cx+r*.30,cy-r*.15,r*.10)
    c(s,WHITE,cx-r*.25,cy-r*.19,r*.04); c(s,WHITE,cx+r*.35,cy-r*.19,r*.04)

def sobranc(s,cx,cy,r,edy=0,ddy=0,esp=3):
    pygame.draw.line(s,(60,40,20),(int(cx-r*.44),int(cy-r*.36+edy)),(int(cx-r*.16),int(cy-r*.32+edy)),esp)
    pygame.draw.line(s,(60,40,20),(int(cx+r*.16),int(cy-r*.32+ddy)),(int(cx+r*.44),int(cy-r*.36+ddy)),esp)

def draw_feliz(s,cx,cy,r):
    rosto_base(s,cx,cy,r,(255,220,80),(255,160,140))
    olhos(s,cx,cy,r); sobranc(s,cx,cy,r)
    pygame.draw.arc(s,(60,30,10),pygame.Rect(int(cx-r*.42),int(cy+r*.05),int(r*.84),int(r*.52)),math.pi,2*math.pi,4)
    el(s,WHITE,cx,cy+r*.34,r*.22,r*.10)

def draw_triste(s,cx,cy,r):
    rosto_base(s,cx,cy,r,(130,180,255),(180,200,255))
    olhos(s,cx,cy,r,(40,40,120))
    pygame.draw.line(s,(40,40,120),(int(cx-r*.44),int(cy-r*.28)),(int(cx-r*.16),int(cy-r*.38)),3)
    pygame.draw.line(s,(40,40,120),(int(cx+r*.16),int(cy-r*.38)),(int(cx+r*.44),int(cy-r*.28)),3)
    pygame.draw.arc(s,(40,40,120),pygame.Rect(int(cx-r*.35),int(cy+r*.25),int(r*.70),int(r*.40)),0,math.pi,4)
    el(s,(100,160,255),cx-r*.30,cy+r*.10,r*.06,r*.12)
    el(s,(100,160,255),cx+r*.30,cy+r*.10,r*.06,r*.12)

def draw_bravo(s,cx,cy,r):
    rosto_base(s,cx,cy,r,(255,100,80),(255,60,50))
    olhos(s,cx,cy,r,(80,20,10))
    pygame.draw.line(s,(80,20,10),(int(cx-r*.44),int(cy-r*.28)),(int(cx-r*.16),int(cy-r*.42)),4)
    pygame.draw.line(s,(80,20,10),(int(cx+r*.16),int(cy-r*.42)),(int(cx+r*.44),int(cy-r*.28)),4)
    pygame.draw.line(s,(80,20,10),(int(cx-r*.32),int(cy+r*.30)),(int(cx+r*.32),int(cy+r*.30)),4)

def draw_medo(s,cx,cy,r):
    rosto_base(s,cx,cy,r,(200,170,230),(220,180,240))
    el(s,WHITE,cx-r*.30,cy-r*.15,r*.20,r*.24); el(s,WHITE,cx+r*.30,cy-r*.15,r*.20,r*.24)
    c(s,(50,30,80),cx-r*.30,cy-r*.15,r*.11); c(s,(50,30,80),cx+r*.30,cy-r*.15,r*.11)
    c(s,WHITE,cx-r*.25,cy-r*.20,r*.04); c(s,WHITE,cx+r*.35,cy-r*.20,r*.04)
    pygame.draw.line(s,(60,40,100),(int(cx-r*.44),int(cy-r*.44)),(int(cx-r*.16),int(cy-r*.48)),3)
    pygame.draw.line(s,(60,40,100),(int(cx+r*.16),int(cy-r*.48)),(int(cx+r*.44),int(cy-r*.44)),3)
    el(s,(60,30,10),cx,cy+r*.32,r*.20,r*.14); el(s,WHITE,cx,cy+r*.32,r*.14,r*.08)

def draw_surpreso(s,cx,cy,r):
    rosto_base(s,cx,cy,r,(255,200,120),(255,160,100))
    el(s,WHITE,cx-r*.30,cy-r*.15,r*.18,r*.22); el(s,WHITE,cx+r*.30,cy-r*.15,r*.18,r*.22)
    c(s,(50,30,80),cx-r*.30,cy-r*.12,r*.10); c(s,(50,30,80),cx+r*.30,cy-r*.12,r*.10)
    c(s,WHITE,cx-r*.25,cy-r*.17,r*.04); c(s,WHITE,cx+r*.35,cy-r*.17,r*.04)
    sobranc(s,cx,cy,r,-r*.10,-r*.10)
    el(s,(60,30,10),cx,cy+r*.32,r*.18,r*.22); el(s,WHITE,cx,cy+r*.32,r*.11,r*.14)

def draw_animado(s,cx,cy,r):
    rosto_base(s,cx,cy,r,(255,180,50),(255,140,30))
    for dx in [-r*.30,r*.30]:
        for ang in range(0,360,45):
            a=math.radians(ang); rl=r*.18 if ang%90==0 else r*.10
            pygame.draw.line(s,(255,200,0),(int(cx+dx),int(cy-r*.15)),(int(cx+dx+math.cos(a)*rl),int(cy-r*.15+math.sin(a)*rl)),3)
        c(s,(255,220,0),cx+dx,cy-r*.15,r*.07)
    sobranc(s,cx,cy,r,-r*.08,-r*.08)
    pygame.draw.arc(s,(60,30,10),pygame.Rect(int(cx-r*.46),int(cy+r*.02),int(r*.92),int(r*.58)),math.pi,2*math.pi,5)
    el(s,WHITE,cx,cy+r*.36,r*.28,r*.12)

def draw_envergonhado(s,cx,cy,r):
    rosto_base(s,cx,cy,r,(255,160,170),(255,80,100))
    el(s,(255,80,100),cx-r*.42,cy+r*.15,r*.26,r*.16)
    el(s,(255,80,100),cx+r*.42,cy+r*.15,r*.26,r*.16)
    olhos(s,cx,cy,r)
    pygame.draw.line(s,(50,30,80),(int(cx-r*.46),int(cy-r*.15)),(int(cx-r*.14),int(cy-r*.15)),3)
    pygame.draw.line(s,(50,30,80),(int(cx+r*.14),int(cy-r*.15)),(int(cx+r*.46),int(cy-r*.15)),3)
    sobranc(s,cx,cy,r)
    pygame.draw.arc(s,(60,30,10),pygame.Rect(int(cx-r*.20),int(cy+r*.18),int(r*.40),int(r*.28)),math.pi,2*math.pi,3)

def draw_calmo(s,cx,cy,r):
    rosto_base(s,cx,cy,r,(140,210,140),(100,180,100))
    el(s,WHITE,cx-r*.30,cy-r*.15,r*.16,r*.14); el(s,WHITE,cx+r*.30,cy-r*.15,r*.16,r*.14)
    c(s,(30,80,30),cx-r*.30,cy-r*.13,r*.08); c(s,(30,80,30),cx+r*.30,cy-r*.13,r*.08)
    pygame.draw.line(s,(30,80,30),(int(cx-r*.46),int(cy-r*.22)),(int(cx-r*.14),int(cy-r*.22)),3)
    pygame.draw.line(s,(30,80,30),(int(cx+r*.14),int(cy-r*.22)),(int(cx+r*.46),int(cy-r*.22)),3)
    sobranc(s,cx,cy,r)
    pygame.draw.arc(s,(30,80,30),pygame.Rect(int(cx-r*.30),int(cy+r*.10),int(r*.60),int(r*.35)),math.pi,2*math.pi,3)

EMOCOES = [
    {"nome":"Feliz",        "draw":draw_feliz,        "cor":(255,230,80),  "cor2":(230,200,50),  "fala":"Feliz!"},
    {"nome":"Triste",       "draw":draw_triste,       "cor":(130,180,255), "cor2":(100,150,230), "fala":"Triste!"},
    {"nome":"Bravo",        "draw":draw_bravo,        "cor":(255,120,100), "cor2":(230,90,70),   "fala":"Bravo!"},
    {"nome":"Com medo",     "draw":draw_medo,         "cor":(200,170,230), "cor2":(170,140,210), "fala":"Com medo!"},
    {"nome":"Surpreso",     "draw":draw_surpreso,     "cor":(255,210,130), "cor2":(230,180,100), "fala":"Surpreso!"},
    {"nome":"Animado",      "draw":draw_animado,      "cor":(255,190,60),  "cor2":(230,160,30),  "fala":"Animado!"},
    {"nome":"Envergonhado", "draw":draw_envergonhado, "cor":(255,180,190), "cor2":(230,150,160), "fala":"Envergonhado!"},
    {"nome":"Calmo",        "draw":draw_calmo,        "cor":(150,220,150), "cor2":(120,190,120), "fala":"Calmo!"},
]

# ══════════════════════════════════════════════════════════════════
# CENAS DO DIA A DIA (Fonoaudióloga)
# ══════════════════════════════════════════════════════════════════
CENAS = [
    {"texto": "João ganhou um presente\nde aniversário surpresa!",       "emocao": "Surpreso"},
    {"texto": "Maria brincou com seus\namigos no recreio hoje.",          "emocao": "Feliz"},
    {"texto": "Pedro perdeu seu\nbrinquedo favorito.",                    "emocao": "Triste"},
    {"texto": "Ana viu um cachorro\ngrande correndo para ela.",           "emocao": "Com medo"},
    {"texto": "Lucas ficou sem sobremesa\npor não comer a sopa.",         "emocao": "Bravo"},
    {"texto": "Sofia esqueceu a lição\ne a professora chamou atenção.",   "emocao": "Envergonhado"},
    {"texto": "Tomás vai viajar amanhã\nnas férias com a família!",       "emocao": "Animado"},
    {"texto": "Bia ouviu música suave\ne descansou no sofá.",             "emocao": "Calmo"},
    {"texto": "Miguel ganhou o primeiro\nlugar na gincana da escola!",    "emocao": "Animado"},
    {"texto": "Clara viu seu filme\nfavorito pela primeira vez.",         "emocao": "Feliz"},
    {"texto": "Rafael caiu da bicicleta\ne machucou o joelho.",           "emocao": "Triste"},
    {"texto": "Lara ouviu um barulho\nesquisito no quarto escuro.",       "emocao": "Com medo"},
]

# ══════════════════════════════════════════════════════════════════
# HELPERS VISUAIS
# ══════════════════════════════════════════════════════════════════
def draw_logo(surf,cx,cy,sz=28):
    s=sz; ox,oy=cx-s-1,cy-s-1
    cols=[(100,160,255),(50,180,100),(216,90,48),(127,77,220)]
    pieces=[
        [(0,0),(s,0),(s,s*.6),(s*.6,s*.6),(s*.6,s),(0,s)],
        [(s+3,0),(s*2+3,0),(s*2+3,s),(s+3+s*.4,s),(s+3+s*.4,s*.6),(s+3,s*.6)],
        [(0,s+3),(s*.6,s+3),(s*.6,s+3+s*.4),(s,s+3+s*.4),(s,s*2+3),(0,s*2+3)],
        [(s+3+s*.4,s+3),(s*2+3,s+3),(s*2+3,s*2+3),(s+3,s*2+3),(s+3,s+3+s*.4),(s+3+s*.4,s+3+s*.4)],
    ]
    for i,poly in enumerate(pieces):
        pts=[(int(ox+px),int(oy+py)) for px,py in poly]
        pygame.draw.polygon(surf,cols[i],pts)
        pygame.draw.polygon(surf,WHITE,pts,2)

def btn_draw(surf,txt,rect,col,hover):
    bg=tuple(min(255,x+25) for x in col) if hover else col
    pygame.draw.rect(surf,SHADOW,pygame.Rect(rect.x+4,rect.y+5,rect.w,rect.h),border_radius=16)
    pygame.draw.rect(surf,bg,rect,border_radius=16)
    pygame.draw.rect(surf,WHITE,rect,2,border_radius=16)
    t=fnt_menu.render(txt,True,WHITE)
    surf.blit(t,t.get_rect(center=rect.center))

def star_draw(surf,cx,cy,r,cor):
    pts=[]
    for i in range(10):
        a=math.pi/5*i-math.pi/2; rl=r if i%2==0 else r*.44
        pts.append((cx+math.cos(a)*rl,cy+math.sin(a)*rl))
    pygame.draw.polygon(surf,cor,[(int(x),int(y)) for x,y in pts])

def wrap_text(surf, text, font, color, cx, y, max_w):
    for line in text.split("\n"):
        t = font.render(line, True, color)
        surf.blit(t, t.get_rect(centerx=cx, top=y))
        y += font.get_height() + 4
    return y

parts=[]
def spawn(cx,cy,cor):
    for _ in range(30):
        parts.append({"x":cx,"y":cy,"vx":random.uniform(-200,200),
            "vy":random.uniform(-300,-60),"cor":cor,"r":random.randint(5,12),"life":1.0})
def upd_p(dt):
    for p in parts:
        p["x"]+=p["vx"]*dt; p["y"]+=p["vy"]*dt; p["vy"]+=400*dt; p["life"]-=dt*1.1
    parts[:] = [p for p in parts if p["life"]>0]
def draw_p(surf):
    for p in parts:
        r=int(p["r"]); ss=pygame.Surface((r*2,r*2),pygame.SRCALPHA)
        pygame.draw.circle(ss,(*p["cor"],int(p["life"]*255)),(r,r),r)
        surf.blit(ss,(int(p["x"]-r),int(p["y"]-r)))

def face_surf(em, size):
    s = pygame.Surface((size,size), pygame.SRCALPHA)
    em["draw"](s, size//2, size//2, int(size*.44))
    return s

def progress_bar(surf, cx, y, w, val, total):
    bx = cx - w//2
    pygame.draw.rect(surf,(210,200,235),(bx,y,w,10),border_radius=5)
    fill = int(w * val / total)
    if fill > 0:
        pygame.draw.rect(surf,(110,80,200),(bx,y,fill,10),border_radius=5)

# ══════════════════════════════════════════════════════════════════
# CLASSE DE BOTÃO DE EMOÇÃO
# ══════════════════════════════════════════════════════════════════
class BotaoEm:
    BW,BH = 185,165
    def __init__(self,em,rect, label_custom=None):
        self.em=em; self.rect=rect; self.estado="normal"; self.anim=0.0
        self.label_custom = label_custom
    def update(self,dt):
        if self.estado=="certo": self.anim+=dt*3
    @property
    def scale(self):
        return 1.0+0.09*abs(math.sin(self.anim*math.pi)) if self.estado=="certo" else 1.0
    def draw(self,surf,hover=False):
        r=self.rect; sc=self.scale
        cw,ch=int(r.width*sc),int(r.height*sc); cx,cy=r.centerx,r.centery
        if   self.estado=="certo":  bg=GREEN;           borda=(20,140,60)
        elif self.estado=="errado": bg=RED;             borda=(160,30,30)
        elif hover:                 bg=self.em["cor2"]; borda=(100,80,180)
        else:                       bg=self.em["cor"];  borda=(160,140,210)
        pygame.draw.rect(surf,SHADOW,pygame.Rect(cx-cw//2+5,cy-ch//2+7,cw,ch),border_radius=20)
        box=pygame.Rect(cx-cw//2,cy-ch//2,cw,ch)
        pygame.draw.rect(surf,bg,box,border_radius=20)
        pygame.draw.rect(surf,borda,box,3,border_radius=20)
        fs=face_surf(self.em,108)
        surf.blit(fs,fs.get_rect(centerx=cx,centery=cy-12))
        
        texto_exibir = self.label_custom if self.label_custom else self.em["nome"]
        t=fnt_nome.render(texto_exibir,True,DARK)
        surf.blit(t,t.get_rect(centerx=cx,centery=cy+66))

# ══════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO DE ESTADOS E MENUS
# ══════════════════════════════════════════════════════════════════
MENU="menu"; FIM="fim"
MODE_LIVRE="livre"; MODE_FONO="fono"; MODE_PSI="psi"

state=MENU; mode=None
rodada=acertos=0; TOTAL=8
alvo=None; botoes=[]; bloq=False
t_prox=flash_t=0.0; flash_msg=""; flash_cor=GREEN; estrelas=0
cena_atual=None

# Parâmetros de Intensidade (Exclusivo Modo Psiquiatra)
intensidade_alvo = None # "Pouco", "Médio", "Muito"

# Distribuição harmônica dos 3 botões de modo na tela (W=920)
BTN_LIVRE = pygame.Rect(55,  310, 245, 64)
BTN_FONO  = pygame.Rect(335, 310, 245, 64)
BTN_PSI   = pygame.Rect(615, 310, 245, 64)

BTN_MENU   = pygame.Rect(28, H-56, 138, 42)
BTN_REPLAY = pygame.Rect(W//2-130, H-78, 260, 52)

# ── Gerar Nova Rodada ─────────────────────────────────────────────
def nova_rodada():
    global alvo, botoes, bloq, cena_atual, intensidade_alvo
    bloq=False; parts.clear()
    
    if mode == MODE_LIVRE:
        escolhidas = random.sample(EMOCOES, 4)
        alvo = random.choice(escolhidas)
        cena_atual = None
        bw,bh = BotaoEm.BW, BotaoEm.BH
        gx=W//2-bw-22; gy=210
        pos=[pygame.Rect(gx,gy,bw,bh), pygame.Rect(gx+bw+44,gy,bw,bh),
             pygame.Rect(gx,gy+bh+18,bw,bh), pygame.Rect(gx+bw+44,gy+bh+18,bw,bh)]
        random.shuffle(pos)
        botoes=[BotaoEm(e,p) for e,p in zip(escolhidas,pos)]

    elif mode == MODE_FONO:
        escolhidas = random.sample(EMOCOES, 4)
        cenas_filtradas = [cn for cn in CENAS if cn["emocao"] in [e["nome"] for e in escolhidas]]
        if not cenas_filtradas:
            escolhidas = random.sample(EMOCOES, 4)
            cenas_filtradas = [cn for cn in CENAS if cn["emocao"] in [e["nome"] for e in escolhidas]]
        cena_atual = random.choice(cenas_filtradas)
        alvo = next(e for e in escolhidas if e["nome"]==cena_atual["emocao"])
        
        bw,bh = BotaoEm.BW, BotaoEm.BH
        gx=W//2-bw-22; gy=245
        pos=[pygame.Rect(gx,gy,bw,bh), pygame.Rect(gx+bw+44,gy,bw,bh),
             pygame.Rect(gx,gy+bh+18,bw,bh), pygame.Rect(gx+bw+44,gy+bh+18,bw,bh)]
        random.shuffle(pos)
        botoes=[BotaoEm(e,p) for e,p in zip(escolhidas,pos)]

    elif mode == MODE_PSI:
        # Psiquiatra: focado em Intensidades da Expressão (Pouco, Médio, Muito)
        alvo = random.choice(EMOCOES)
        intensidade_alvo = random.choice(["Pouco", "Médio", "Muito"])
        cena_atual = None
        
        # Botões fixos com as 3 intensidades possíveis para a emoção alvo
        bw,bh = BotaoEm.BW, BotaoEm.BH
        gx=W//2 - int(bw*1.5) - 30; gy=340
        pos=[pygame.Rect(gx, gy, bw, bh), 
             pygame.Rect(gx + bw + 30, gy, bw, bh), 
             pygame.Rect(gx + (bw + 30)*2, gy, bw, bh)]
             
        botoes = [
            BotaoEm(alvo, pos[0], "Pouco " + alvo["nome"]),
            BotaoEm(alvo, pos[1], "Médio " + alvo["nome"]),
            BotaoEm(alvo, pos[2], "Muito " + alvo["nome"])
        ]

def start(m):
    global rodada,acertos,state,mode,estrelas
    rodada=acertos=estrelas=0; mode=m; state=m
    nova_rodada()

def acertar(btn_cx, btn_cy, cor):
    global acertos, flash_msg, flash_cor, flash_t, t_prox
    acertos+=1; snd_ok.play(); falar(alvo["fala"])
    spawn(btn_cx, btn_cy, cor)
    flash_msg=f"✓  Correto!"; flash_cor=GREEN; flash_t=1.3; t_prox=1.6

def errar(btn_cx, btn_cy):
    global flash_msg, flash_cor, flash_t, t_prox
    snd_err.play()
    if mode == MODE_PSI:
        nome_certo = f"{intensidade_alvo} {alvo['nome']}"
    else:
        nome_certo = alvo["nome"]
    flash_msg=f"Era  {nome_certo}!"; flash_cor=RED; flash_t=1.3; t_prox=1.9

def check_fim():
    global state, estrelas
    if rodada >= TOTAL:
        p = acertos/TOTAL
        estrelas = 3 if p==1 else 2 if p>=.7 else 1 if p>=.4 else 0
        state = FIM

# ══════════════════════════════════════════════════════════════════
# LOOP PRINCIPAL
# ══════════════════════════════════════════════════════════════════
running=True
while running:
    dt=clock.tick(60)/1000.0
    mx,my=pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type==pygame.QUIT: running=False

        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:

            # ── MENU ──────────────────────────────────────────────
            if state==MENU:
                if BTN_LIVRE.collidepoint(mx,my): snd_click.play(); start(MODE_LIVRE)
                if BTN_FONO.collidepoint(mx,my):  snd_click.play(); start(MODE_FONO)
                if BTN_PSI.collidepoint(mx,my):   snd_click.play(); start(MODE_PSI)

            # ── MODO LIVRE ────────────────────────────────────────
            elif state==MODE_LIVRE and not bloq:
                if BTN_MENU.collidepoint(mx,my): snd_click.play(); state=MENU; continue
                for btn in botoes:
                    if btn.rect.collidepoint(mx,my):
                        snd_click.play(); bloq=True; rodada+=1
                        if btn.em["nome"]==alvo["nome"]:
                            btn.estado="certo"; acertar(btn.rect.centerx,btn.rect.centery,alvo["cor"])
                        else:
                            btn.estado="errado"
                            for b in botoes:
                                if b.em["nome"]==alvo["nome"]: b.estado="certo"
                            errar(btn.rect.centerx,btn.rect.centery)
                        break

            # ── MODO FONOAUDIÓLOGA ────────────────────────────────
            elif state==MODE_FONO and not bloq:
                if BTN_MENU.collidepoint(mx,my): snd_click.play(); state=MENU; continue
                for btn in botoes:
                    if btn.rect.collidepoint(mx,my):
                        snd_click.play(); bloq=True; rodada+=1
                        if btn.em["nome"]==alvo["nome"]:
                            btn.estado="certo"; acertar(btn.rect.centerx,btn.rect.centery,alvo["cor"])
                        else:
                            btn.estado="errado"
                            for b in botoes:
                                if b.em["nome"]==alvo["nome"]: b.estado="certo"
                            errar(btn.rect.centerx,btn.rect.centery)
                        break

            # ── MODO PSIQUIATRA ───────────────────────────────────
            elif state==MODE_PSI and not bloq:
                if BTN_MENU.collidepoint(mx,my): snd_click.play(); state=MENU; continue
                for btn in botoes:
                    if btn.rect.collidepoint(mx,my):
                        snd_click.play(); bloq=True; rodada+=1
                        # O texto do botão deve coincidir com a intensidade correta
                        texto_esperado = f"{intensidade_alvo} {alvo['nome']}"
                        if btn.label_custom == texto_esperado:
                            btn.estado="certo"; acertar(btn.rect.centerx,btn.rect.centery,alvo["cor"])
                        else:
                            btn.estado="errado"
                            for b in botoes:
                                if b.label_custom == texto_esperado: b.estado="certo"
                            errar(btn.rect.centerx,btn.rect.centery)
                        break

            # ── FIM ───────────────────────────────────────────────
            elif state==FIM:
                if BTN_REPLAY.collidepoint(mx,my): snd_click.play(); start(mode)
                if BTN_MENU.collidepoint(mx,my):   snd_click.play(); state=MENU

    # Update
    for b in botoes: b.update(dt)
    upd_p(dt)
    if flash_t>0: flash_t-=dt
    if t_prox>0:
        t_prox-=dt
        if t_prox<=0:
            check_fim()
            if state not in (FIM,MENU):
                nova_rodada()

    # ══════════════════════════════════════════════════════════════
    # RENDER
    # ══════════════════════════════════════════════════════════════
    screen.fill(BG)
    for i in range(0,W,55):
        for j in range(0,H,55):
            pygame.draw.circle(screen,(230,222,248),(i,j),4)

    # ── MENU PRINCIPAL ────────────────────────────────────────────
    if state==MENU:
        draw_logo(screen,W//2,82,34)
        t=fnt_titulo.render("Jogo das Emoções — TEA",True,DARK)
        screen.blit(t,t.get_rect(centerx=W//2,top=136))
        t2=fnt_small.render("Escolha o modo de jogo adaptado:",True,(120,100,160))
        screen.blit(t2,t2.get_rect(centerx=W//2,top=198))

        # Preview de rostos no centro do menu
        for i,em in enumerate(EMOCOES[:4]):
            fx=W//2-195+i*130; fy=230
            screen.blit(face_surf(em,80),(fx,fy))

        # Configurações de renderização dos três modos
        modos=[
            (BTN_LIVRE, "🎭 Modo Livre", (110,80,200), "Rostos e Nomes"),
            (BTN_FONO,  "🧩 Fonoaudióloga", (60,140,180), "Cenas e Diálogos"),
            (BTN_PSI,   "⚕️ Psiquiatra", (220,100,140), "Intensidade Emocional")
        ]
        for rect,lbl,col,sub in modos:
            hover=rect.collidepoint(mx,my)
            btn_draw(screen,lbl,rect,col,hover)
            ts=fnt_small.render(sub,True,(140,120,170))
            screen.blit(ts,ts.get_rect(centerx=rect.centerx,top=rect.bottom+6))

        tip=fnt_small.render("Feedback de voz ativo  •  "+str(TOTAL)+" rodadas em cada modo",True,(160,140,190))
        screen.blit(tip,tip.get_rect(centerx=W//2,bottom=H-16))

    # ── MODO LIVRE ────────────────────────────────────────────────
    elif state==MODE_LIVRE:
        draw_logo(screen,48,28,16)
        prog=fnt_small.render(f"Rodada {min(rodada+1,TOTAL)} de {TOTAL}   Acertos: {acertos}",True,(120,100,160))
        screen.blit(prog,prog.get_rect(centerx=W//2,top=8))
        progress_bar(screen,W//2,32,500,rodada,TOTAL)
        
        perg=fnt_perg.render(f"Qual rosto é  →  {alvo['nome'].upper()}?",True,DARK)
        screen.blit(perg,perg.get_rect(centerx=W//2,top=52))
        
        for b in botoes: b.draw(screen,b.rect.collidepoint(mx,my) and not bloq)
        draw_p(screen)
        if flash_t>0:
            fm=fnt_perg.render(flash_msg,True,flash_cor)
            screen.blit(fm,fm.get_rect(centerx=W//2,bottom=H-16))
        btn_draw(screen,"← Menu",BTN_MENU,(140,100,200),BTN_MENU.collidepoint(mx,my))

    # ── MODO FONOAUDIÓLOGA ────────────────────────────────────────
    elif state==MODE_FONO:
        draw_logo(screen,48,28,16)
        prog=fnt_small.render(f"Rodada {min(rodada+1,TOTAL)} de {TOTAL}   Acertos: {acertos}",True,(120,100,160))
        screen.blit(prog,prog.get_rect(centerx=W//2,top=8))
        progress_bar(screen,W//2,32,500,rodada,TOTAL)

        # Caixa de diálogo da cena
        caixa=pygame.Rect(W//2-280,50,560,110)
        pygame.draw.rect(screen,(230,220,255),caixa,border_radius=18)
        pygame.draw.rect(screen,(160,140,210),caixa,2,border_radius=18)
        t_ic=fnt_small.render("🧩  O que essa pessoa está sentindo?",True,(100,80,160))
        screen.blit(t_ic,t_ic.get_rect(centerx=W//2,top=58))
        if cena_atual:
           wrap_text(screen, cena_atual["texto"], fnt_cena, (60,40,100), W//2, 82, W - 120)

        for b in botoes: b.draw(screen,b.rect.collidepoint(mx,my) and not bloq)
        draw_p(screen)
        if flash_t>0:
            fm=fnt_perg.render(flash_msg,True,flash_cor)
            screen.blit(fm,fm.get_rect(centerx=W//2,bottom=H-16))
        btn_draw(screen,"← Menu",BTN_MENU,(140,100,200),BTN_MENU.collidepoint(mx,my))

    # ── MODO PSIQUIATRA (NOVO!) ───────────────────────────────────
    elif state==MODE_PSI:
        draw_logo(screen,48,28,16)
        prog=fnt_small.render(f"Rodada {min(rodada+1,TOTAL)} de {TOTAL}   Acertos: {acertos}",True,(120,100,160))
        screen.blit(prog,prog.get_rect(centerx=W//2,top=8))
        progress_bar(screen,W//2,32,500,rodada,TOTAL)

        # Pergunta no topo
        t_inst = fnt_intens.render(f"Como está o nível de sentimento deste rosto?", True, DARK)
        screen.blit(t_inst, t_inst.get_rect(centerx=W//2, top=55))

        # Relação de proporção do rosto principal baseada na Intensidade sorteada
        f_scale = 125
        if intensidade_alvo == "Pouco":
            f_scale = 80    # Menor / contido
        elif intensidade_alvo == "Médio":
            f_scale = 125   # Escala padrão
        elif intensidade_alvo == "Muito":
            f_scale = 165   # Maior / expressivo

        # Renderização do Rosto Central que o jogador deve julgar
        r_surf = face_surf(alvo, f_scale)
        screen.blit(r_surf, r_surf.get_rect(centerx=W//2, centery=220))

        # Indicações auxiliares
        txt_aux = fnt_small.render(f"Preste atenção no tamanho e na expressão do rosto!", True, (110,90,170))
        screen.blit(txt_aux, txt_aux.get_rect(centerx=W//2, top=295))

        for b in botoes: b.draw(screen,b.rect.collidepoint(mx,my) and not bloq)
        draw_p(screen)
        if flash_t>0:
            fm=fnt_perg.render(flash_msg,True,flash_cor)
            screen.blit(fm,fm.get_rect(centerx=W//2,bottom=H-16))
        btn_draw(screen,"← Menu",BTN_MENU,(140,100,200),BTN_MENU.collidepoint(mx,my))

    # ── TELA DE FIM DE JOGO ────────────────────────────────────────
    elif state==FIM:
        draw_logo(screen,W//2,82,28)
        nomes_modo={"livre":"Modo Livre", "fono":"Fonoaudióloga", "psi":"Psiquiatra"}
        t=fnt_titulo.render(f"Fim — {nomes_modo.get(mode,'')}",True,DARK)
        screen.blit(t,t.get_rect(centerx=W//2,top=140))
        msgs=["Vamos tentar de novo!","Bom trabalho!","Muito bem!","Perfeito!"]
        t2=fnt_perg.render(msgs[estrelas],True,(80,60,130))
        screen.blit(t2,t2.get_rect(centerx=W//2,top=200))
        t3=fnt_small.render(f"Você acertou {acertos} de {TOTAL}!",True,(120,100,160))
        screen.blit(t3,t3.get_rect(centerx=W//2,top=256))
        for i in range(3):
            star_draw(screen,W//2-60+i*60,310,22,(255,200,0) if i<estrelas else (210,200,230))
        for i,em in enumerate(EMOCOES[:4]):
            fx=W//2-195+i*130; fy=360
            screen.blit(face_surf(em,72),(fx,fy))
        btn_draw(screen,"▶  Jogar de novo",BTN_REPLAY,(110,80,200),BTN_REPLAY.collidepoint(mx,my))
        btn_draw(screen,"← Menu",BTN_MENU,(140,100,200),BTN_MENU.collidepoint(mx,my))

    pygame.display.flip()

pygame.quit()
sys.exit()