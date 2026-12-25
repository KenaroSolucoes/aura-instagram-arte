# Modelo novo dos posts "por dentro" (aprovado 25/12). Uso, na raiz do repo: python3 -I scripts/gerar_arte_v2.py . <posts.json> <saida>
# Campos por post: date, l1, l2 (titulo em 2 linhas), sub (1 frase), cta, fundo (ex.: fundo-01.png).
import json, sys
from PIL import Image, ImageDraw, ImageFont
ART, PJ, OUT = sys.argv[1:4]
S = 2; W, H = 1080, 1350
NAVY=(7,26,51); DEEP=(4,16,33); CYAN=(34,211,238); WHITE=(255,255,255); SOFT=(214,228,239); MUTE=(127,155,178)
F = lambda w, s: ImageFont.truetype(f'{ART}/scripts/Roboto-{w}.ttf', s*S)
def P(*v): return [x*S for x in v]
def fundo(nome):
    im = Image.open(f'{ART}/fundos/{nome}').convert('RGB')
    k = max(W*S/im.width, H*S/im.height)
    im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS)
    l, t = (im.width-W*S)//2, (im.height-H*S)//2
    im = im.crop((l, t, l+W*S, t+H*S))
    m = Image.new('L', (1, H*S))
    st = [(0,.55),(.20,.72),(.40,.60),(.55,.20),(.74,.20),(.84,.60),(1,.85)]
    for y in range(H*S):
        r = y/(H*S-1)
        for (a,va),(b,vb) in zip(st, st[1:]):
            if a <= r <= b: m.putpixel((0,y), round(255*(va+(vb-va)*(r-a)/(b-a)))); break
    return Image.composite(Image.new('RGB', im.size, NAVY), im, m.resize(im.size)).convert('RGBA')
def wrap(d, s, f, mw):
    out, cur = [], ''
    for w in s.split():
        t = (cur+' '+w).strip()
        if d.textlength(t, font=f) <= mw*S or not cur: cur = t
        else: out.append(cur); cur = w
    return out+[cur]
def marca(im, d, x, y, size):
    f = F('Bold', size); d.text((x*S,y*S), 'Aura', font=f, fill=WHITE, anchor='ls')
    d.text((x*S+d.textlength('Aura', font=f), y*S), 'Comex', font=f, fill=CYAN, anchor='ls')
probs = []
for p in json.load(open(PJ, encoding='utf-8')):
    im = fundo(p['fundo']); d = ImageDraw.Draw(im)
    marca(im, d, 80, 138, 80)
    lg = Image.open(f'{ART}/logos/logo-cor.png').convert('RGBA'); lg.thumbnail((150*S,150*S), Image.LANCZOS)
    im.alpha_composite(lg, ((W-80)*S-lg.width, 40*S))
    f1 = F('Bold', 92)
    for y, s, c in ((322, p['l1'], WHITE), (428, p['l2'], CYAN)):
        if d.textlength(s, font=f1) > 920*S: probs.append((p['date'], 'titulo largo'))
        d.text((80*S, y*S), s, font=f1, fill=c, anchor='ls')
    d.rectangle(P(80, 470, 160, 477), fill=CYAN)
    fs = F('Regular', 44)
    ls = wrap(d, p['sub'], fs, 860)
    if len(ls) > 3: probs.append((p['date'], 'subtitulo longo'))
    for i, l in enumerate(ls): d.text((80*S, (548+i*60)*S), l, font=fs, fill=SOFT, anchor='ls')
    fc = F('Bold', 32); cta = p['cta']
    wcta = d.textlength(cta, font=fc)/S
    d.rounded_rectangle(P(80, 1084, 80+wcta+72, 1160), 38*S, fill=CYAN)
    d.text((116*S, 1122*S), cta, font=fc, fill=NAVY, anchor='lm')
    d.text((80*S, 1204*S), 'auracomex.app', font=F('Regular', 24), fill=SOFT, anchor='ls')
    d.rectangle(P(0,1232,W,H), fill=DEEP); d.rectangle(P(0,1232,W,1235), fill=CYAN)
    marca(im, d, 80, 1304, 34)
    d.text(((W-80)*S, 1302*S), 'Quem move o comex, move com Aura.', font=F('Medium', 27), fill=SOFT, anchor='rs')
    im.convert('RGB').resize((W,H), Image.LANCZOS).save(f"{OUT}/{p['date']}.jpg", quality=94)
print('PROBLEMAS:', probs or 'nenhum')
