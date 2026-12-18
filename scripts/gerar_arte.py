#!/usr/bin/env python3
"""Gera as artes (1080x1350) do AuraComex no padrão aprovado.
Uso: python3 gerar_arte.py posts.json saida_dir
Cada post: lines (2 linhas de título, <span> = ciano), blocks (3 a 4), source.
Requer: playwright (chromium), fonte DM Sans instalada (senão usa DejaVu Sans) e Ubuntu Bold
(baixada via `npm pack @fontsource/ubuntu`, arquivo ubuntu-latin-700-normal.woff2)."""
import base64, json, os, subprocess, sys, tempfile, glob, html
from playwright.sync_api import sync_playwright

def ubuntu_b64():
    for p in glob.glob('**/ubuntu-latin-700-normal.woff2', recursive=True):
        return base64.b64encode(open(p,'rb').read()).decode()
    d = tempfile.mkdtemp()
    subprocess.run(['npm','pack','@fontsource/ubuntu'], cwd=d, check=True, capture_output=True)
    subprocess.run('tar xzf *.tgz', shell=True, cwd=d, check=True)
    return base64.b64encode(open(glob.glob(d+'/package/files/ubuntu-latin-700-normal.woff2')[0],'rb').read()).decode()

NB='\u00a0'
def nb(t): return t.replace('US$ ','US$'+NB).replace(' bi',NB+'bi')

def page(p, B64):
    lis=''.join('<li>'+nb(html.escape(b))+'</li>' for b in p['blocks'])
    lines='<br>'.join(nb(l) for l in p['lines'])
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>
@font-face{{font-family:'UbuntuB';src:url(data:font/woff2;base64,{B64}) format('woff2');font-weight:700}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;background:linear-gradient(180deg,#071a33 0%,#0a2c4b 100%);color:#fff;font-family:'DM Sans','DejaVu Sans',Arial,sans-serif;position:relative;overflow:hidden}}
.line{{position:absolute;left:90px;top:100px;width:64px;height:6px;background:#22d3ee}}
.brand{{position:absolute;left:90px;top:150px;font-family:'UbuntuB';font-weight:700;font-size:40px;line-height:1}}
.brand i{{font-style:normal;color:#22d3ee}}
.main{{position:absolute;left:90px;right:90px;top:330px}}
h1{{font-size:72px;line-height:1.1;font-weight:700;letter-spacing:-1.5px;white-space:nowrap}}
h1 span{{color:#22d3ee}}
ul{{list-style:none;margin-top:56px}}
li{{border-left:5px solid #22d3ee;padding:2px 0 2px 28px;margin-bottom:34px;font-size:33px;line-height:1.42;color:#d6e4ef}}
.foot{{position:absolute;left:90px;right:90px;top:1172px}}
.slogan{{font-size:32px;font-weight:700;line-height:1.1;letter-spacing:2px;text-transform:uppercase}}
.src{{margin-top:22px;font-size:20px;line-height:1.4;color:#7f9bb2}}
</style></head><body>
<div class="line"></div><div class="brand">Aura<i>Comex</i></div>
<div class="main"><h1>{lines}</h1><ul>{lis}</ul></div>
<div class="foot"><div class="slogan">Quem move o comex, move com Aura.</div><div class="src">{html.escape(p['source'])}</div></div>
</body></html>"""

def main(posts_json, out):
    os.makedirs(out, exist_ok=True)
    posts=json.load(open(posts_json,encoding='utf-8')); B64=ubuntu_b64(); problemas=[]
    with sync_playwright() as pw:
        br=pw.chromium.launch()
        for p in posts:
            f=os.path.join(out,p['date']+'.html'); open(f,'w',encoding='utf-8').write(page(p,B64))
            pg=br.new_page(viewport={'width':1080,'height':1350}); pg.goto('file://'+os.path.abspath(f)); pg.wait_for_timeout(500)
            m=pg.evaluate("""()=>{const h=document.querySelector('h1');const r=document.createRange();r.selectNodeContents(h);
              const w=Math.max(...[...r.getClientRects()].map(x=>x.right))-h.getBoundingClientRect().left;
              return {h1h:h.getBoundingClientRect().height,h1w:w,ulb:document.querySelector('ul').getBoundingClientRect().bottom,foot:document.querySelector('.foot').getBoundingClientRect().top,src:document.querySelector('.src').getBoundingClientRect().bottom}}""")
            if m['h1h']>170: problemas.append((p['date'],'titulo com mais de 2 linhas'))
            if m['h1w']>900: problemas.append((p['date'],'titulo mais largo que a area: %d px'%m['h1w']))
            if m['ulb']>m['foot']-40: problemas.append((p['date'],'texto encosta no rodape'))
            if m['src']>1300: problemas.append((p['date'],'fonte fora da arte'))
            pg.screenshot(path=os.path.join(out,p['date']+'.png'))
            pg.screenshot(path=os.path.join(out,p['date']+'.jpg'),type='jpeg',quality=92)
            print(p['date'],m)
    print('PROBLEMAS:',problemas or 'nenhum')

if __name__=='__main__': main(sys.argv[1], sys.argv[2])
