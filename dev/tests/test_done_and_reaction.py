import asyncio
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
U=U
LOG="()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.checkins={0:{}};s.ms={start:'2000-01-01',cut25:'2000-01-01',half:'2000-01-01'};const p=n=>String(n).padStart(2,'0'),d=new Date();s.logs[d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())]={fill:65,mugs:2,sx:{}};localStorage.setItem('lastcup.v1',JSON.stringify(s))}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        for w,h in [(402,874),(375,667),(440,956)]:
            pg=await b.new_page(viewport={"width":w,"height":h},device_scale_factor=2);pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"easy");await pg.evaluate(LOG);await pg.reload();await pg.wait_for_timeout(1300)
            print(w,h,"scroll overflow:",await pg.evaluate("document.documentElement.scrollHeight-innerHeight"),"done:",await pg.is_visible("#doneH"))
            await pg.screenshot(path=f"/tmp/d_{w}.png")
            await pg.close()
        pg=await b.new_page(viewport={"width":402,"height":874},device_scale_factor=2);pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("Date.prototype.getHours=function(){return 12}")  # before 5 pm, so the reaction nudge shows
        await pg.goto(U);await pg.evaluate(SEED,"easy");await pg.evaluate(LOG);await pg.reload();await pg.wait_for_timeout(1200)
        await pg.click("#tmBtn");await pg.wait_for_timeout(200);print("tomorrow sheet:",(await pg.inner_text("#sheet .tmrw"))[:60].replace("\n"," "));await pg.click("#closeSheet")
        await pg.click("#editLog");await pg.wait_for_timeout(200);print("edit view logBtn:",await pg.inner_text("#logBtn"))
        await pg.click("#logBtn");await pg.wait_for_timeout(300)
        if await pg.is_visible("#feelSave"): await pg.click("#feelSkip")
        print("back to done:",await pg.is_visible("#doneH"))
        # RT run (simulate taps)
        await pg.click("#dnRT");await pg.wait_for_timeout(200);await pg.screenshot(path="/tmp/lastcup_r1.png")
        await pg.click("#rtGo");await pg.wait_for_timeout(300)
        await pg.mouse.click(200,400);await pg.wait_for_timeout(100);print("false start msg:",await pg.inner_text("#rtMsg"))
        await pg.evaluate("()=>{RTS.dur=22000}")
        shot=False
        for i in range(400):
            on=await pg.evaluate("!!(RTS&&RTS.on)")
            if on:
                if not shot: await pg.screenshot(path="/tmp/lastcup_r2.png");shot=True
                await pg.wait_for_timeout(250);await pg.mouse.click(200,400)
            if await pg.evaluate("$('#rtx').classList.contains('res')"):break
            await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(200);await pg.screenshot(path="/tmp/lastcup_r3.png")
        await pg.click("[data-rc='before']");await pg.click("#rtExp");await pg.wait_for_timeout(300)
        print("saved rt:",await pg.evaluate("JSON.stringify(state.rt.map(x=>[x.med,x.n,x.ctx]))"))
        # seed experiment data
        await pg.evaluate("()=>{const s=state.setup.start;const mk=(d,m,c)=>({ts:0,date:addDays(s,d),med:m,n:8,slow:0,fs:0,ctx:c,taps:[]});state.rt=[mk(1,331,'before'),mk(2,284,'after'),mk(9,318,'before'),mk(9,283,'after'),mk(15,300,'before'),mk(16,285,'after'),mk(23,289,'before'),mk(23,286,'after')];save();openFocusTest()}")
        await pg.wait_for_timeout(300);await pg.screenshot(path="/tmp/lastcup_r4.png")
        print("exp lede:",await pg.inner_text(".rtexp .why"))
        await pg.click("#closeSheet")
        # menu toggle
        await pg.click("#menuBtn");await pg.click("[data-m='rtnudge']");await pg.wait_for_timeout(200);print("toggle:",await pg.inner_text("[data-m='rtnudge'] small"));await pg.click("#closeSheet")
        print("nudge gone:",not await pg.query_selector("#dnRT"))
        # headache nudge + progress cards
        await pg.evaluate("()=>{state.logs[todayIso()].sx={head:2};state.logs[todayIso()].hk='eyes';state.bg={[todayIso()]:{n:'Green tea, 12 oz',mg:37}};save();render()}");await pg.wait_for_timeout(200)
        await pg.screenshot(path="/tmp/lastcup_d_head.png");print("head nudge:",await pg.is_visible("#dnHead"))
        await pg.evaluate("()=>{tab='progress';render()}");await pg.wait_for_timeout(300)
        print("bgday after chart:",await pg.evaluate("(()=>{const c=document.querySelector('#chartbox'),g=document.querySelector('.bgday');return !!(c&&g&&(c.compareDocumentPosition(g)&4))})()"))
        # cut user at level: kg nudge
        await pg.evaluate("()=>{state.setup.goal={type:'cut',mg:100};const tot=phases(state.setup).total;state.setup.start=addDays(todayIso(),-tot-2);state.checkins={0:{},1:{},2:{},3:{},4:{},5:{}};_pc={k:null};save();tab='today';render()}");await pg.wait_for_timeout(300)
        print("kg nudge:",await pg.is_visible("#kgYes"));await pg.screenshot(path="/tmp/lastcup_d_kg.png")
        print("errs",errs);await b.close()
asyncio.run(main())
