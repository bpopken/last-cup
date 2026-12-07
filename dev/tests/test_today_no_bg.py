# Today never mentions break glass, even on a break-glass day, and still fits without scrolling
# at the three phone sizes. Break glass stays reachable from Help (Hard day) and Progress.
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
from test_nav_fit import SMALL,NAV,U,CHROME,SIZES
from playwright.async_api import async_playwright
PREP="""()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;const t=new Date(),p=n=>String(n).padStart(2,'0'),k=t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate());delete s.logs[k];s.bg={[k]:{n:'Decaf, 8 oz',mg:7}};localStorage.setItem('lastcup.v1',JSON.stringify(s))}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[];fails=[]
        for vw,vh in SIZES:
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.evaluate(PREP);await pg.reload();await pg.wait_for_timeout(1200)
            txt=await pg.evaluate("document.querySelector('#app').innerText.toLowerCase()")
            sc=await pg.evaluate("document.scrollingElement.scrollHeight-innerHeight")
            sm=await pg.evaluate(SMALL);nav=await pg.evaluate(NAV)
            hit="break" in txt and "glass" in txt
            await pg.screenshot(path=f"/tmp/today_bg_{vw}x{vh}.png")
            # logged: done view
            await pg.click("#logBtn");await pg.wait_for_timeout(500)
            txt2=await pg.evaluate("document.querySelector('#app').innerText.toLowerCase()")
            hit2="break-glass" in txt2 or "break glass" in txt2
            await pg.screenshot(path=f"/tmp/today_bg_done_{vw}x{vh}.png")
            # still reachable: Progress card and Help hard day
            await pg.evaluate("tab='progress';render()");await pg.wait_for_timeout(300)
            prog=await pg.evaluate("!!document.querySelector('.bgday')")
            await pg.evaluate("tab='help';render()");await pg.wait_for_timeout(300)
            helpt=await pg.evaluate("document.querySelector('#app').innerText")
            print(vw,vh,f"Today mentions break glass: {hit}, after log: {hit2}, page scroll {sc}px, nav {nav}, small {sm}, Progress card {prog}, Help has Hard day {'Hard day' in helpt or 'hard day' in helpt.lower()}")
            if hit or hit2:fails.append(f"{vw} Today mentions break glass")
            if sc>0:fails.append(f"{vw} Today scrolls {sc}")
            if nav!="ok" or sm:fails.append(f"{vw} nav {nav} small {sm}")
            if not prog:fails.append(f"{vw} no break-glass card on Progress")
            await pg.close()
        print("FAILS",fails);print("errs",errs)
asyncio.run(main())
