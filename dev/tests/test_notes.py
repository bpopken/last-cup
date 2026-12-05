import asyncio
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
LOG="()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.checkins={0:{}};const p=n=>String(n).padStart(2,'0'),d=new Date();s.logs[d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())]={fill:65,mugs:2,sx:{}};localStorage.setItem('lastcup.v1',JSON.stringify(s))}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        pg=await b.new_page(viewport={"width":402,"height":874},device_scale_factor=2);pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.add_init_script("Date.prototype.getHours=function(){return 18}")
        await pg.goto(U);await pg.evaluate(SEED,"easy");await pg.evaluate(LOG);await pg.reload();await pg.wait_for_timeout(1300)
        print("note nudge:",await pg.is_visible("#dnNote"),"overflow",await pg.evaluate("document.documentElement.scrollHeight-innerHeight"))
        await pg.screenshot(path="/tmp/lastcup_n1.png")
        await pg.click("#dnNote");await pg.wait_for_timeout(200)
        await pg.fill("#ntText","Rough 3 pm slump, walked it off");await pg.click("[data-ns='2']");await pg.wait_for_timeout(100)
        print("text:",await pg.input_value("#ntText"),"|",await pg.inner_text("#ntCount"))
        await pg.screenshot(path="/tmp/lastcup_n2.png")
        await pg.click("#ntSave");await pg.wait_for_timeout(300)
        print("nudge after save (expect RT):",await pg.is_visible("#dnNote"),await pg.is_visible("#dnRT"))
        # older note
        await pg.evaluate("()=>{state.notes[addDays(todayIso(),-2)]={text:'Headache all afternoon. Held my level <b>x</b>.',ts:1};state.logs[addDays(todayIso(),-2)].hk='throb';save()}")
        await pg.click("#menuBtn");await pg.click("[data-m='notes']");await pg.wait_for_timeout(200);await pg.screenshot(path="/tmp/lastcup_n3.png")
        print("list:",(await pg.inner_text(".notelist"))[:200].replace("\n"," | "))
        await pg.click("#nlPrompt");await pg.wait_for_timeout(200);print("prompt:",await pg.inner_text("#nlPrompt small"))
        await pg.click("[data-nd]");await pg.wait_for_timeout(200);print("edit has delete:",await pg.is_visible("#ntDel"))
        await pg.click("#ntBack");await pg.click("#nlBack");await pg.wait_for_timeout(200);print("menu row:",await pg.inner_text("[data-m='notes']"))
        print("errs",errs);await b.close()
asyncio.run(main())
