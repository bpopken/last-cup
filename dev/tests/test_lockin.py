import asyncio
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
U=U
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        pg=await b.new_page(viewport={"width":402,"height":874},device_scale_factor=2);pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.evaluate(SEED,"easy")
        await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.checkins={0:{}};localStorage.setItem('lastcup.v1',JSON.stringify(s))}")
        await pg.reload();await pg.wait_for_timeout(1000)
        await pg.evaluate("()=>{const su=state.setup,t=todayIso();for(let i=0;i<3;i++){const d=addDays(t,-i),p=planFor(su,diff(su.start,d));state.logs[d]={fill:Math.max(5,p.fill-15),mugs:p.mugs,sx:{}};delete (state.bg||{})[d]}save();render()}")
        await pg.wait_for_timeout(300);print("lock nudge:",await pg.is_visible("#dnLock"),"overflow",await pg.evaluate("document.documentElement.scrollHeight-innerHeight"))
        await pg.screenshot(path="/tmp/lastcup_l1.png")
        t0=await pg.evaluate("phases(state.setup).total")
        await pg.click("#dnLock");await pg.wait_for_timeout(300);await pg.screenshot(path="/tmp/lastcup_l2.png")
        print("sheet:",(await pg.inner_text(".lkstats")).replace("\n"," | "))
        await pg.click("#lkYes");await pg.wait_for_timeout(300)
        t1=await pg.evaluate("phases(state.setup).total");print("total",t0,"->",t1,"nudge gone:",not await pg.query_selector("#dnLock"))
        print("tomorrow line:",await pg.inner_text("#tmBtn"))
        await pg.evaluate("()=>{tab='progress';render()}");await pg.wait_for_timeout(2600)
        el=await pg.query_selector("#chartbox");await el.scroll_into_view_if_needed();await pg.screenshot(path="/tmp/lastcup_l3.png")
        print("lockrow:",(await pg.inner_text(".lockrow")).replace("\n"," | "))
        # add a hold after lock, then revert keeps hold
        await pg.evaluate("()=>{const N=planNow();applyAdj({start:rawFill(N.su,N.ti),hold:2,rate:N.rate},N.ti);_pc={k:null};save();render()}")
        await pg.click("#lkBack");await pg.wait_for_timeout(300);await pg.screenshot(path="/tmp/lastcup_l4.png")
        await pg.click("#rvGo");await pg.wait_for_timeout(300)
        print("after revert total:",await pg.evaluate("phases(state.setup).total"),"holding:",await pg.evaluate("planNow().holding"),"stack:",await pg.evaluate("(state.lockStack||[]).length"),"lockrow:",bool(await pg.query_selector(".lockrow")))
        print("asked again today:",await pg.evaluate("!!lockCheck()"))
        # menu goal link absent now
        print("errs",errs);await b.close()
asyncio.run(main())
