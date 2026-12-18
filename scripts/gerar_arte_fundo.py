"""Gera arte AuraComex com imagem de fundo.
Uso: AURA_LOGO=logo-branco.png python3 -I gerar_arte_fundo.py posts.json pasta_saida pasta_fundos Roboto-Bold.ttf
(Roboto-Regular.ttf na mesma pasta da fonte bold vira a fonte do texto.)
Cada post no posts.json precisa do campo "fundo" (ex.: "fundo-01.png")."""
import json, os, sys, importlib.util
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('base', os.path.join(here, 'gerar_arte_pillow.py'))
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
W, H = base.W, base.H
NAVY = (7, 26, 51)

def fundo(path):
    im = Image.open(path).convert('RGB')
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    ov = Image.new('L', (W, H))
    d = ImageDraw.Draw(ov)
    for y in range(H):
        r = y / (H - 1)
        pts = [(0, .30), (.15, .55), (.62, .55), (.78, .25), (.86, .55), (1, .80)]
        for (x0, a0), (x1, a1) in zip(pts, pts[1:]):
            if x0 <= r <= x1: a = a0 + (a1 - a0) * (r - x0) / (x1 - x0); break
        d.line([(0, y), (W, y)], fill=round(255 * a))
    return Image.composite(Image.new('RGB', (W, H), NAVY), im, ov)

class Fake:
    pass

def render(p, ubuntu, out, fundos):
    bg = fundo(os.path.join(fundos, p['fundo']))
    orig_new = base.Image.new
    def new(mode, size, *a):
        if size == (W, H) and not a: return bg.copy()
        return orig_new(mode, size, *a)
    # desenha sem o degradê: troca ImageDraw.line do degradê por no-op nas primeiras H linhas
    base.Image.new = new
    od = base.ImageDraw.Draw
    def draw(img):
        dr = od(img); ol = dr.line; cnt = [0]
        def line(xy, fill=None, **k):
            if cnt[0] < H: cnt[0] += 1; return
            return ol(xy, fill=fill, **k)
        dr.line = line
        return dr
    base.ImageDraw.Draw = draw
    base.SANS_B = ubuntu
    base.WM_SIZE = int(os.environ.get('AURA_WM', '80'))
    reg = os.path.join(os.path.dirname(ubuntu), 'Roboto-Regular.ttf')
    if os.path.exists(reg): base.SANS = reg
    try:
        r = base.render(p, ubuntu, out)
        logo = os.environ.get('AURA_LOGO')
        if logo and os.path.exists(logo):
            for ext in ('png', 'jpg'):
                f = os.path.join(out, p['date'] + '.' + ext)
                if not os.path.exists(f): continue
                im = Image.open(f).convert('RGB')
                lg = Image.open(logo).convert('RGBA'); lg.thumbnail((170, 170), Image.LANCZOS)
                im.paste(lg, (W - 90 - lg.width, 55), lg)
                im.save(f, quality=92) if ext == 'jpg' else im.save(f)
        return r
    finally:
        base.Image.new = orig_new; base.ImageDraw.Draw = od

def main(pj, out, fundos, ubuntu):
    os.makedirs(out, exist_ok=True)
    probs = []
    for p in json.load(open(pj, encoding='utf-8')):
        m, pr = render(p, ubuntu, out, fundos); print(p['date'], p['fundo'], m)
        probs += [(p['date'], x) for x in pr]
    print('PROBLEMAS:', probs or 'nenhum')

if __name__ == '__main__':
    main(*sys.argv[1:5])
