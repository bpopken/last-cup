import asyncio
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        pg=await b.new_page(viewport={"width":375,"height":667});pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.evaluate(SEED,"mid")
        await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.checkins={0:{}};localStorage.setItem('lastcup.v1',JSON.stringify(s))}");await pg.reload();await pg.wait_for_timeout(1200)
        st="$('#sheet').scrollTop"
        await pg.click("#menuBtn");await pg.evaluate("$('#sheet').scrollTop=9999");print("menu scrolled:",await pg.evaluate(st))
        await pg.click("[data-m='research']") if await pg.query_selector("[data-m='research']") else await pg.evaluate("openResearch()")
        await pg.wait_for_timeout(200);print("research at top:",await pg.evaluate(st))
        await pg.evaluate("$('#sheet').scrollTop=9999");await pg.evaluate("openMenu()");await pg.wait_for_timeout(100);print("menu again at top:",await pg.evaluate(st))
        await pg.evaluate("closeSheet()");await pg.evaluate("openFeel(addDays(todayIso(),-1))");await pg.wait_for_timeout(100)
        await pg.evaluate("$('#sheet').scrollTop=120");y0=await pg.evaluate(st)
        await pg.click("[data-sx='focus'][data-v='1']");await pg.wait_for_timeout(100);print("feel redraw keeps:",y0,await pg.evaluate(st))
        await pg.evaluate("closeSheet();openHelp()");await pg.evaluate("$('#sheet').scrollTop=9999");await pg.click("[data-sym='0']");await pg.wait_for_timeout(100);print("help->headache top:",await pg.evaluate(st))
        print("errs",errs);await b.close()
asyncio.run(main())
