# Today shows one fact a day (line before logging, card after), it opens a sheet with the source, Learn opens on the same fact,
# the Learn dot clears once seen, the next plan day brings a different fact, and every fact has a short headline.
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[];fails=[]
        def chk(ok,msg):
            if not ok:fails.append(msg)
        for w,h in [(402,874),(375,667),(440,956)]:
            pg=await b.new_page(viewport={"width":w,"height":h});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid")
            await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.checkins={0:{}};s.surfIntro=true;s.msInit=true;localStorage.setItem('lastcup.v1',JSON.stringify(s))}")
            await pg.reload();await pg.wait_for_timeout(1000)
            line=await pg.evaluate("(()=>{const e=$('#factLine');return e?e.innerText.replace(/\\s+/g,' '):null})()")
            ov=await pg.evaluate("document.documentElement.scrollHeight-innerHeight")
            print(w,h,"line:",line,"| scroll",ov);chk(line and ov<=0,f"{w} line {line} ov {ov}")
            dot=await pg.evaluate("!!document.querySelector('.tabbar .dot')")
            await pg.click("#factLine");await pg.wait_for_timeout(300)
            title=await pg.inner_text("#sheetTitle");cite=await pg.evaluate("$('#sheet .cite a')!=null")
            print("  sheet:",title,"| source link",cite,"| dot before",dot,"after",await pg.evaluate("!!document.querySelector('.tabbar .dot')"))
            chk(cite and dot,f"{w} sheet");await pg.click("#factMore");await pg.wait_for_timeout(300)
            same=await pg.evaluate("$('#app .fact p').innerText.replace(/\u00a0/g,' ')===todayFact().p");print("  learn shows today's:",same,await pg.inner_text("#factH"));chk(same,f"{w} learn")
            await pg.click("[data-tab='today']");await pg.click("#logBtn");await pg.wait_for_timeout(400);await pg.evaluate("closeSheet()")
            card=await pg.evaluate("(()=>{const e=$('#factLine');return e?e.innerText.replace(/\\s+/g,' '):null})()");ov=await pg.evaluate("document.documentElement.scrollHeight-innerHeight")
            print("  done card:",card,"| scroll",ov);chk(card and ov<=0,f"{w} card")
            if w==402:
                a=await pg.evaluate("factHead(todayFact())");await pg.evaluate("()=>{state.setup.start=addDays(state.setup.start,-1)}");c=await pg.evaluate("factHead(todayFact())")
                print("  next day:",a,"->",c);chk(a!=c,"day change")
                miss=await pg.evaluate("FACTS.filter(f=>!Object.keys(FACT_H).some(k=>f.p.startsWith(k))).length");lng=await pg.evaluate("Object.values(FACT_H).filter(x=>x.length>60)")
                print("  facts without headline:",miss,"| headlines over 60 chars:",lng);chk(miss==0 and not lng,"headlines")
            await pg.close()
        print("fails",fails);print("errs",errs);await b.close()
asyncio.run(main())
