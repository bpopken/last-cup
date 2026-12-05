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
        await pg.goto(U);await pg.evaluate(SEED,"hard")
        await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;const ks=Object.keys(s.logs).sort();const kk=[null,'fuzzy','throb','eyes','throb','fuzzy','fuzzy','throb'];ks.forEach((k,i)=>{if(kk[i])s.logs[k].hk=kk[i]});localStorage.setItem('lastcup.v1',JSON.stringify(s))}")
        await pg.reload();await pg.wait_for_timeout(1500)
        if await pg.query_selector("#obCont"): await pg.click("#obCont")
        # help > headache
        await pg.click("[data-tab='help']");await pg.wait_for_timeout(300)
        await pg.click("[data-sym='0']");await pg.wait_for_timeout(300);await pg.screenshot(path="/tmp/lastcup_k1.png")
        print("picker overflow:",await pg.evaluate("$('#sheet').scrollHeight-$('#sheet').clientHeight"))
        for i,k in enumerate(["fuzzy","throb","eyes"]):
            await pg.click(f"[data-hk='{k}']");await pg.wait_for_timeout(300);await pg.screenshot(path=f"/tmp/k{i+2}.png",full_page=False)
            print(k,"overflow:",await pg.evaluate("$('#sheet').scrollHeight-$('#sheet').clientHeight"))
            if k!="eyes": await pg.click("#hkBack");await pg.wait_for_timeout(200)
        # eyes: slower button label, break glass back
        print("slow btn:",await pg.inner_text("[data-hka='slow']") if await pg.query_selector("[data-hka='slow']") else None)
        await pg.click("[data-hka='bg']");await pg.wait_for_timeout(300);print("bg back:",await pg.inner_text("#bgBack"))
        await pg.click("#bgBack");await pg.wait_for_timeout(200);print("back title:",await pg.inner_text("#sheetTitle"))
        tot0=await pg.evaluate("phases(state.setup).total")
        await pg.click("[data-hka='slow']");await pg.wait_for_timeout(400)
        print("total before/after slower:",tot0,await pg.evaluate("phases(state.setup).total"),"adj",await pg.evaluate("JSON.stringify(state.adj)"))
        # throb hold
        await pg.click("[data-tab='help']");await pg.click("[data-sym='0']");await pg.click("[data-hk='throb']");await pg.wait_for_timeout(200)
        has=await pg.query_selector("#hkHold");print("hold btn:",bool(has))
        if has:
            t0=await pg.evaluate("phases(state.setup).total");await pg.click("#hkHold");await pg.wait_for_timeout(300)
            print("hold total",t0,"->",await pg.evaluate("phases(state.setup).total"))
            await pg.click("[data-tab='help']");await pg.click("[data-sym='0']");await pg.click("[data-hk='throb']");await pg.wait_for_timeout(200)
            print("now:",(await pg.inner_text(".hkact"))[:50])
            await pg.click("#closeSheet")
        # progress
        await pg.evaluate("()=>{tab='progress';render()}");await pg.wait_for_timeout(400)
        el=await pg.query_selector(".hkstat");await el.scroll_into_view_if_needed();await el.screenshot(path="/tmp/lastcup_k5.png")
        print("lede:",await pg.inner_text(".hkstat .lede"))
        # feel sheet
        await pg.evaluate("()=>{tab='today';render();openFeel(addDays(todayIso(),-1))}");await pg.wait_for_timeout(300)
        await pg.click("[data-sx='head'][data-v='2']");await pg.wait_for_timeout(150)
        await pg.click("[data-hkc='eyes']");await pg.wait_for_timeout(150);await pg.screenshot(path="/tmp/lastcup_k6.png")
        await pg.click("#feelSave");print("saved hk:",await pg.evaluate("state.logs[addDays(todayIso(),-1)].hk"))
        # narrow
        await pg.set_viewport_size({"width":375,"height":667});await pg.click("[data-tab='help']");await pg.click("[data-sym='0']");await pg.wait_for_timeout(200)
        await pg.screenshot(path="/tmp/lastcup_k7.png")
        print("errs",errs);await b.close()
asyncio.run(main())
