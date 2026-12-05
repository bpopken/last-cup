import asyncio
from playwright.async_api import async_playwright
F="/tmp/fonts/package/files/"
FONT="".join(f"@font-face{{font-family:Archivo;font-weight:{w};src:url('file://{F}archivo-latin-{w}-normal.woff2')}}" for w in (400,700,800,900))
W,H=900,1020            # 3.0 x 3.4 in at 300 dpi
MM=300/25.4             # px per mm
INK="#111111";ORANGE="#e8480c";HALO="#ffffff"

# Provisional fill positions until a calibration mug is measured:
# assumes the print area starts ~10 mm above the base, the inside floor is ~2 mm above that,
# and a straight inner wall (~73 mm across), so 25 ml (10%) rises ~5.9 mm.
BOTTOM_MM=2.0; MM_PER_10=5.9
def y_of(p): return H-(BOTTOM_MM+MM_PER_10*p/10)*MM

def halo(el): # black mark with a white keyline so it reads over dark coffee and over clear glass
    return el.replace('class="m"','stroke="'+HALO+'" stroke-width="18" stroke-linejoin="round" paint-order="stroke"')

def front():
    g=[]
    for p in range(5,101,5):
        y=y_of(p);major=p%10==0
        x2=620 if major else 420
        sw=8 if major else 5
        col=INK
        g.append(f'<line x1="210" x2="{x2}" y1="{y:.1f}" y2="{y:.1f}" stroke="{HALO}" stroke-width="{sw+14}" stroke-linecap="round"/>')
        g.append(f'<line x1="210" x2="{x2}" y1="{y:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>')
        if major:
            g.append(f'<text x="188" y="{y+19:.1f}" text-anchor="end" font-size="56" font-weight="800" fill="{INK}" stroke="{HALO}" stroke-width="14" paint-order="stroke">{p}</text>')
    yt=y_of(100)
    g.append(f'<text x="640" y="{yt+17:.1f}" font-size="44" font-weight="900" letter-spacing="3" fill="{ORANGE}" stroke="{HALO}" stroke-width="12" paint-order="stroke">FULL</text>')
    top=yt-150
    g.append(f'<text x="60" y="{top:.1f}" font-size="70" font-weight="900" fill="{INK}" stroke="{HALO}" stroke-width="14" paint-order="stroke">LAST<tspan fill="{ORANGE}">/</tspan>CUP</text>')
    g.append(f'<text x="62" y="{top+52:.1f}" font-size="30" font-weight="700" letter-spacing="5" fill="{INK}" stroke="{HALO}" stroke-width="10" paint-order="stroke">FILL TO TODAY\'S LINE</text>')
    return "".join(g)

def back():
    return (f'<text x="{W/2}" y="520" text-anchor="middle" font-size="210" font-weight="900" letter-spacing="-4" fill="{INK}" stroke="{HALO}" stroke-width="16" paint-order="stroke">LAST</text>'
            f'<text x="{W/2}" y="720" text-anchor="middle" font-size="210" font-weight="900" letter-spacing="-4" fill="{INK}" stroke="{HALO}" stroke-width="16" paint-order="stroke"><tspan fill="{ORANGE}">/</tspan>CUP</text>'
            f'<text x="{W/2}" y="800" text-anchor="middle" font-size="30" font-weight="700" letter-spacing="8" fill="{INK}" stroke="{HALO}" stroke-width="10" paint-order="stroke">A LITTLE LESS EACH DAY</text>')

def calib():
    g=[]
    n=int(H/MM)
    for mm in range(0,n+1):
        y=H-mm*MM
        L=520 if mm%10==0 else 360 if mm%5==0 else 260
        sw=6 if mm%10==0 else 4 if mm%5==0 else 2.5
        g.append(f'<line x1="200" x2="{L}" y1="{y:.1f}" y2="{y:.1f}" stroke="{HALO}" stroke-width="{sw+8}"/><line x1="200" x2="{L}" y1="{y:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="{sw}"/>')
        if mm%10==0 and 0<mm<n:
            g.append(f'<text x="180" y="{y+16:.1f}" text-anchor="end" font-size="48" font-weight="800" fill="{INK}" stroke="{HALO}" stroke-width="10" paint-order="stroke">{mm}</text>')
    g.append(f'<line x1="200" x2="200" y1="0" y2="{H}" stroke="{INK}" stroke-width="4"/>')
    g.append(f'<text x="560" y="120" font-size="34" font-weight="900" fill="{ORANGE}" stroke="{HALO}" stroke-width="10" paint-order="stroke">TEST MUG</text><text x="560" y="165" font-size="28" font-weight="700" fill="{INK}" stroke="{HALO}" stroke-width="8" paint-order="stroke">mm from bottom</text><text x="560" y="203" font-size="28" font-weight="700" fill="{INK}" stroke="{HALO}" stroke-width="8" paint-order="stroke">of print area</text>')
    return "".join(g)

def page(svg_body,w=W,h=H):
    return f'<!DOCTYPE html><html><head><style>{FONT}html,body{{margin:0;background:transparent}}svg{{display:block}}</style></head><body><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Archivo">{svg_body}</svg></body></html>'

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg=await b.new_page(viewport={"width":W,"height":H})
        for name,body in [("lastcup-mug-front-fill-lines",front()),("lastcup-mug-back-wordmark",back()),("lastcup-mug-test-ruler",calib())]:
            open(f"{name}.html","w").write(page(body))
            await pg.goto(f"file:///home/claude/mug/{name}.html");await pg.wait_for_timeout(300)
            await pg.screenshot(path=f"{name}.png",omit_background=True,clip={"x":0,"y":0,"width":W,"height":H})
        await b.close()
asyncio.run(main())
