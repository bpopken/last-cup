# Break-glass sheet: decaf is the first, lowest-caffeine choice, and the sheet with five choices
# fits above the tab bar at the three phone sizes (Log button reachable without scrolling), no text under 10 px,
# and logging decaf records about 7 mg.
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
from test_nav_fit import SMALL,NAV,U,CHROME,SIZES
from playwright.async_api import async_playwright
PREP="""()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.bg={};const t=new Date(),p=n=>String(n).padStart(2,'0');delete s.logs[t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate())];localStorage.setItem('lastcup.v1',JSON.stringify(s))}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[];fails=[]
        for vw,vh in SIZES+[(375,553)]:
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.evaluate(PREP);await pg.reload();await pg.wait_for_timeout(1200)
            await pg.evaluate("pastCutoff=()=>false;openBreakGlass(0)");await pg.wait_for_timeout(400)
            r=await pg.evaluate("""()=>{const sh=$('#sheet'),nav=document.querySelector('.tabbar').getBoundingClientRect(),lb=$('#bgLog').getBoundingClientRect(),o=[...document.querySelectorAll('.bgopt')].map(b=>b.textContent);return {opts:o,scroll:sh.scrollHeight-sh.clientHeight,logBottom:Math.round(lb.bottom),navTop:Math.round(nav.top),sel:document.querySelector('.bgopt[aria-checked=true]').textContent}}""")
            sm=await pg.evaluate(SMALL);nav=await pg.evaluate(NAV)
            fit=r["logBottom"]<=r["navTop"]
            print(vw,vh,f"{len(r['opts'])} choices, first '{r['opts'][0]}', sheet scroll {r['scroll']}px, Log button bottom {r['logBottom']} vs tabs {r['navTop']}, nav {nav}, small {sm}")
            if len(r["opts"])!=5 or not r["opts"][0].startswith("Decaf"):fails.append(f"{vw} opts {r['opts']}")
            if nav!="ok" or sm:fails.append(f"{vw} nav {nav} small {sm}")
            if not fit:fails.append(f"{vw}x{vh} Log button below the tabs")
            cov=await pg.evaluate("()=>{const r=$('#bgLog').getBoundingClientRect();return $('#bgLog').contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))}")
            if not cov:fails.append(f"{vw} Log button covered")
            await pg.screenshot(path=f"/tmp/bgopen_{vw}x{vh}.png")
            await pg.click("#bgLog");await pg.wait_for_timeout(300)
            bg=await pg.evaluate("Object.values(state.bg)[0]")
            print("  logged",bg);
            if not bg or bg["mg"]!=7 or not bg["n"].startswith("Decaf"):fails.append(f"{vw} logged {bg}")
            await pg.screenshot(path=f"/tmp/bg_{vw}x{vh}.png")
            await pg.close()
        print("FAILS",fails);print("errs",errs)
asyncio.run(main())
