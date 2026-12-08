# "Why cut back now?": onboarding step fits for every pick, is saved, and shows on Help, the urge-surf start and Menu > You.
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
from test_onboarding_story import ORPH,CLIP
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        for vw,vh in [(402,874),(375,667),(440,956)]:
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.wait_for_timeout(1200)
            n=await pg.evaluate("OB_INTRO.length")
            bad=[]
            for k in ["","health","sleep","depend","anxious","doctor","other"]:
                await pg.evaluate(f"ob.installSeen=true;ob.qw={{k:'{k}',own:'I want to wake up rested'}};ob.step={n+6};renderOnboarding()");await pg.wait_for_timeout(200)
                fits=await pg.evaluate("(()=>{const b=document.querySelector('.ob-body');return b.scrollHeight<=b.clientHeight+1})()")
                o=await pg.evaluate(ORPH);c=await pg.evaluate(CLIP)
                if not fits or o or c:bad.append((k or "none",fits,o,c))
            await pg.evaluate(f"ob.step={n+7};renderOnboarding()");await pg.wait_for_timeout(200)
            f8=await pg.evaluate("(()=>{const b=document.querySelector('.ob-body');return b.scrollHeight<=b.clientHeight+1})()")
            print(vw,"why step problems:",bad,"| next step fits:",f8,"| eyebrow:",await pg.evaluate("document.querySelector('.ob-body .eyebrow').textContent"))
            # finish onboarding
            await pg.evaluate(f"ob.step={n+6};ob.qw={{k:''}};renderOnboarding()");await pg.click("[data-qw='sleep']");await pg.fill("#qwOwn","I want to wake up rested")
            await pg.evaluate(f"ob.step=OB_STEPS-1;renderOnboarding()");await pg.click("#obNext");await pg.wait_for_timeout(800)
            print(vw,"saved:",await pg.evaluate("JSON.stringify(state.quitWhy)"))
            await pg.evaluate(SEED,"mid")
            await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.surfIntro=true;s.quitWhy={k:'sleep',own:'I want to wake up rested'};localStorage.setItem('lastcup.v1',JSON.stringify(s))}");await pg.reload();await pg.wait_for_timeout(900)
            print(vw,"today overflow:",await pg.evaluate("document.documentElement.scrollHeight-innerHeight"))
            await pg.evaluate("tab='help';render()");await pg.wait_for_timeout(200)
            print(vw,"help row:",await pg.evaluate("$('#hWhy')&&$('#hWhy').innerText.replace(/\\n/g,' | ')"),"clipped:",await pg.evaluate(CLIP.replace(".ob *","#app *")))
            await pg.click("#hWhy");await pg.wait_for_timeout(200)
            print(vw,"sheet:",await pg.evaluate("$('#sheetTitle').textContent"),"at top:",await pg.evaluate("$('#sheet').scrollTop"))
            await pg.click("[data-qw='depend']");await pg.fill("#qwOwn","");await pg.click("#qwSave");await pg.wait_for_timeout(200)
            print(vw,"after change:",await pg.evaluate("$('#hWhy').innerText.replace(/\\n/g,' | ')"))
            await pg.click("#hSurf");await pg.wait_for_timeout(300)
            print(vw,"surf start why:",await pg.evaluate("document.querySelector('.sxwhy')&&document.querySelector('.sxwhy').innerText.replace(/\\n/g,' | ')"))
            await pg.close()
        print("errs",errs);await b.close()
asyncio.run(main())
