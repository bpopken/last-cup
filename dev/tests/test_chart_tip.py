# Progress chart: tapping any day shows the whole tooltip inside the screen.
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        for vw,vh in [(402,874),(375,667),(440,956)]:
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid")
            await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;localStorage.setItem('lastcup.v1',JSON.stringify(s))}");await pg.reload();await pg.wait_for_timeout(900)
            await pg.evaluate("tab='progress';render();document.querySelector('#chartbox').scrollIntoView({block:'center'})");await pg.wait_for_timeout(300)
            bx=await pg.evaluate("(()=>{const r=document.querySelector('#chartbox svg').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
            bad=[]
            for f in [0.03,0.1,0.3,0.5,0.7,0.9,0.97]:
                await pg.mouse.click(bx[0]+bx[2]*f,bx[1]+bx[3]*0.5);await pg.wait_for_timeout(50)
                r=await pg.evaluate("(()=>{const t=$('#tip').getBoundingClientRect(),c=$('#chartbox').getBoundingClientRect();return [t.left,t.right,t.top,c.top]})()")
                if r[0]<0 or r[1]>vw or r[2]<r[3]-1:bad.append((f,[round(v) for v in r]))
            print(vw,"tooltip fully visible:",not bad,bad)
            await pg.close()
        print("errs",errs);await b.close()
asyncio.run(main())
