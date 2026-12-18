#!/usr/bin/env python3
"""Gera as artes 1080x1350 do AuraComex com Pillow, no mesmo padrao do gerar_arte.py.
Use quando nao houver navegador (Playwright/Chromium) na maquina.
Uso: python3 gerar_arte_pillow.py posts.json pasta_saida [Ubuntu-Bold.ttf]
Mesmo formato de posts.json: date, pilar, title, lines (<span> = ciano, max 2), blocks (3 a 4), source, caption.
Gera AAAA-MM-DD.png e AAAA-MM-DD.jpg (qualidade 92) e imprime as verificacoes de encaixe."""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
CYAN = (34, 211, 238); WHITE = (255, 255, 255); BODY = (214, 228, 239); SRC = (127, 155, 178)
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
WM_SIZE = 40
SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NB = '\u00a0'

def nb(t): return t.replace('US$ ', 'US$' + NB).replace(' bi', NB + 'bi')

def baseline(font, size, lh, top):
    a, d = font.getmetrics()
    return top + (size * lh - (a + d)) / 2 + a

def draw_spaced(dr, x, y, text, font, fill, ls):
    """Desenha texto com letter-spacing mantendo o kerning. Retorna x final."""
    prev = ''
    for ch in text:
        adv = font.getlength(prev + ch) - font.getlength(prev) if prev else font.getlength(ch)
        dr.text((x, y), ch, font=font, fill=fill, anchor='ls')
        x += adv + ls
        prev = ch
    return x

def width_spaced(text, font, ls):
    return font.getlength(text) + ls * len(text)

def segments(line):
    out = []
    for part in re.split(r'(<span>.*?</span>)', line):
        if not part: continue
        if part.startswith('<span>'): out.append((part[6:-7], CYAN))
        else: out.append((part, WHITE))
    return out

def wrap(text, font, maxw):
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def render(p, ubuntu, out):
    img = Image.new('RGB', (W, H))
    dr = ImageDraw.Draw(img)
    c0, c1 = (7, 26, 51), (10, 44, 75)
    for y in range(H):
        t = y / (H - 1)
        dr.line([(0, y), (W, y)], fill=tuple(round(c0[i] + (c1[i] - c0[i]) * t) for i in range(3)))
    dr.rectangle([90, 100, 90 + 64 - 1, 100 + 6 - 1], fill=CYAN)
    fb = ImageFont.truetype(ubuntu, WM_SIZE)
    y = baseline(fb, WM_SIZE, 1.0, 150)
    x = 90 + fb.getlength('Aura')
    dr.text((90, y), 'Aura', font=fb, fill=WHITE, anchor='ls')
    dr.text((x, y), 'Comex', font=fb, fill=CYAN, anchor='ls')
    # titulo
    f1 = ImageFont.truetype(SANS_B, 72)
    top, maxw = 330, 0
    for i, line in enumerate(p['lines']):
        by = baseline(f1, 72, 1.1, top + i * 72 * 1.1)
        x = 90
        for txt, col in segments(nb(line)):
            x = draw_spaced(dr, x, by, txt, f1, col, -1.5)
        maxw = max(maxw, x - 90)
    h1h = len(p['lines']) * 72 * 1.1
    # topicos
    fl = ImageFont.truetype(SANS, 33)
    y = top + h1h + 56
    lh = 33 * 1.42
    for b in p['blocks']:
        ls = wrap(nb(b), fl, 900 - 5 - 28)
        boxh = len(ls) * lh + 4
        dr.rectangle([90, y, 90 + 5 - 1, y + boxh - 1], fill=CYAN)
        for j, l in enumerate(ls):
            dr.text((90 + 5 + 28, baseline(fl, 33, 1.42, y + 2 + j * lh)), l, font=fl, fill=BODY, anchor='ls')
        y += boxh + 34
    ulb = y - 34
    # rodape
    fs = ImageFont.truetype(SANS_B, 32)
    foot = 1172
    draw_spaced(dr, 90, baseline(fs, 32, 1.1, foot), 'QUEM MOVE O COMEX, MOVE COM AURA.', fs, WHITE, 2)
    fsrc = ImageFont.truetype(SANS, 20)
    srcl = wrap(p['source'], fsrc, 900)
    st = foot + 32 * 1.1 + 22
    for j, l in enumerate(srcl):
        dr.text((90, baseline(fsrc, 20, 1.4, st + j * 28)), l, font=fsrc, fill=SRC, anchor='ls')
    srcb = st + len(srcl) * 28
    m = {'h1h': round(h1h), 'h1w': round(maxw), 'ulb': round(ulb), 'foot': foot, 'src': round(srcb)}
    prob = []
    if len(p['lines']) > 2: prob.append('titulo com mais de 2 linhas')
    if maxw > 900: prob.append('titulo mais largo que a area: %d px' % maxw)
    if ulb > foot - 40: prob.append('texto encosta no rodape')
    if srcb > 1300: prob.append('fonte fora da arte')
    img.save(os.path.join(out, p['date'] + '.png'))
    img.save(os.path.join(out, p['date'] + '.jpg'), quality=92)
    return m, prob

def main(posts_json, out, ubuntu):
    os.makedirs(out, exist_ok=True)
    posts = json.load(open(posts_json, encoding='utf-8'))
    problemas = []
    for p in posts:
        m, prob = render(p, ubuntu, out)
        print(p['date'], m)
        problemas += [(p['date'], x) for x in prob]
    print('PROBLEMAS:', problemas or 'nenhum')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'Ubuntu-Bold.ttf')
