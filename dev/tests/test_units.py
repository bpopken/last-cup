# Tap any amount: cycles mg -> oz -> ml -> mg everywhere, remembered, Today never scrolls, nothing clipped.
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
CLIP="""()=>{const out=[];document.querySelectorAll('#app *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&e.children.length===0&&(r.left<-1||r.right>innerWidth+1)&&!e.closest('#chartbox'))out.push(e.tagName+':'+e.textContent.slice(0,20))});return out}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        for vw,vh in [(402,874),(375,667),(440,956)]:
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid")
            await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;delete s.logs[todayIso()];localStorage.setItem('lastcup.v1',JSON.stringify(s))}");await pg.reload();await pg.wait_for_timeout(900)
            seen=[]
            for i in range(3):
                t=await pg.evaluate("$('#app .amt').textContent")
                over=await pg.evaluate("document.documentElement.scrollHeight-innerHeight")
                seen.append((t,over))
                await pg.click("#app .amt");await pg.wait_for_timeout(150)
            print(vw,"today cycle (text, overflow):",seen,"back to mg:",await pg.evaluate("$('#app .amt').textContent"))
            await pg.click("#app .amt");await pg.wait_for_timeout(100)
            await pg.reload();await pg.wait_for_timeout(900)
            print(vw,"remembered after reload:",await pg.evaluate("state.amt"),await pg.evaluate("$('#app .amt').textContent"))
            await pg.evaluate("tab='progress';render()");await pg.wait_for_timeout(200)
            print(vw,"progress title:",await pg.evaluate("$('#chartH').textContent"),"| ticks:",await pg.evaluate("[...document.querySelectorAll('#chartbox svg text')].slice(0,3).map(t=>t.textContent)"),"| clipped:",await pg.evaluate(CLIP))
            print(vw,"fill row unchanged (expect 85% or the day's fill, never mg):",await pg.evaluate("[...document.querySelectorAll('#chartbox svg text.num')].map(t=>t.textContent).join(' ')"))
            print(vw,"plan row:",await pg.evaluate("[...document.querySelectorAll('#app .amt')].map(e=>e.textContent).filter(t=>t.includes(' to '))[0]"))
            await pg.evaluate("document.querySelector('#chartbox').scrollIntoView({block:'center'})")
            bx=await pg.evaluate("(()=>{const r=document.querySelector('#chartbox svg').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
            await pg.mouse.click(bx[0]+bx[2]*0.1,bx[1]+bx[3]*0.5);await pg.wait_for_timeout(50)
            print(vw,"tooltip:",await pg.evaluate("$('#tip').textContent"))
            await pg.click(".amtunit");await pg.wait_for_timeout(150)
            print(vw,"unit label tap ->",await pg.evaluate("state.amt"),await pg.evaluate("$('#chartH').textContent"))
            await pg.close()
        print("errs",errs);await b.close()
asyncio.run(main())
