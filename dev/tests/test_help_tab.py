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
        for w,h in [(402,874),(375,667)]:
            pg=await b.new_page(viewport={"width":w,"height":h},device_scale_factor=2);pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid")
            await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.checkins={0:{}};s.surfIntro=true;localStorage.setItem('lastcup.v1',JSON.stringify(s))}");await pg.reload();await pg.wait_for_timeout(1300)
            print("tabs:",await pg.evaluate("[...document.querySelectorAll('.tabbar button')].map(b=>b.innerText.trim())"))
            await pg.click("[data-tab='help']");await pg.wait_for_timeout(300);await pg.screenshot(path=f"/tmp/h_{w}.png")
            print(w,"help overflow:",await pg.evaluate("document.documentElement.scrollHeight-innerHeight"),"cravings tile:",await pg.evaluate("[...document.querySelectorAll('.hitem')].some(t=>/Cravings/.test(t.innerText))"),"items:",await pg.evaluate("document.querySelectorAll('#app .hitem').length"))
            if w==402:
                await pg.click("[data-sym='0']");await pg.wait_for_timeout(200);await pg.click("#hkHelp");await pg.wait_for_timeout(200)
                print("back to help tab:",await pg.evaluate("tab"),"sheet open:",await pg.evaluate("$('#sheet').classList.contains('open')"))
                await pg.click("[data-hard='0']");await pg.wait_for_timeout(200);await pg.click("#hardBack");await pg.wait_for_timeout(200);print("hard back:",await pg.evaluate("tab"))
                await pg.click("#hSurf");await pg.wait_for_timeout(300);print("surf open:",await pg.evaluate("$('#surfx').classList.contains('open')"));await pg.screenshot(path="/tmp/lastcup_h_surf.png")
                await pg.evaluate("surfClose()");await pg.evaluate("()=>{tab='help';render()}")
                await pg.click("[data-tab='surf']");await pg.wait_for_timeout(300);print("surf tab opens takeover:",await pg.evaluate("$('#surfx').classList.contains('open')"),"current:",await pg.evaluate("document.querySelector('.tabbar [aria-current]').dataset.tab"))
                await pg.click("#sxJust");await pg.wait_for_timeout(300);print("log only details:",await pg.evaluate("SRF&&SRF.logOnly"),await pg.evaluate("$('#surfx').innerText.slice(0,60)"))
                await pg.evaluate("surfClose()")
            await pg.close()
        print("errs",errs);await b.close()
asyncio.run(main())
