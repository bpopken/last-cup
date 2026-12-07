# Catch-up after missed days, and the check-in fixes from the new-user review.
# - 3+ days with nothing logged: Today asks what you drink now (fits, no scroll, tab bar visible, no text under 10 px).
# - Restart: the plan starts from that amount and never cuts more than 25% of it a week; missed check-ins are closed.
# - "I kept to the plan" keeps the plan and goes back to the normal Log screen.
# - Check-in with 0 logs: "No logs" instead of 0 / 0 mg, offers the catch-up; symptom rows never overlap; no default-blue links.
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
from test_nav_fit import NAV,SMALL,SIZES
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
GAP="""(n)=>{const p=x=>String(x).padStart(2,'0');const d=new Date();d.setDate(d.getDate()-n);localStorage.setItem('lastcup.v1',JSON.stringify({setup:{mugOz:12,fill:90,mugs:2,mg8:95,start:d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())},logs:{},onboarded:true,surfIntro:true}))}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[];fails=[]
        def chk(ok,msg):
            if not ok:fails.append(msg)
        async def fresh(vw,vh,gap):
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(GAP,gap);await pg.reload();await pg.wait_for_timeout(1400);return pg
        for vw,vh in SIZES+[(375,553)]:
            pg=await fresh(vw,vh,15)
            r=await pg.evaluate("""()=>({cu:!!$('#cuGo'),ov:document.documentElement.scrollHeight-innerHeight,gap:Math.round(document.querySelector('.tabbar').getBoundingClientRect().top-$('#cuKeep').getBoundingClientRect().bottom)})""")
            nav=await pg.evaluate(NAV);sm=await pg.evaluate(SMALL)
            print(vw,vh,f"catch-up shown {r['cu']}, scroll {r['ov']}px, last link {r['gap']}px above tabs, nav {nav}, small text {sm}")
            chk(r["cu"] and r["ov"]<=0 and r["gap"]>=0 and nav=="ok" and not sm,f"{vw}x{vh} catch-up fit {r} {nav} {sm}")
            await pg.close()
        # 2 days missed: no catch-up yet
        pg=await fresh(402,874,2);cu=await pg.evaluate("!!$('#cuGo')");print("2 days in, catch-up shown (expect False):",cu);chk(not cu,"catch-up too early");await pg.close()
        # restart from 1 mug at 100%
        pg=await fresh(402,874,15)
        await pg.evaluate("()=>{const r=$('#cuIn');r.value=100;r.dispatchEvent(new Event('input'))}");await pg.click("#cuMinus");await pg.click("#cuMinus")
        await pg.click("#cuGo");await pg.wait_for_timeout(400)
        r=await pg.evaluate("""()=>{const su=state.setup,ti=diff(su.start,todayIso()),mg=d=>planFor(su,d).mg,s=state.catchup.mg;let worst=0;for(let d=ti;d+7<phases(su).total;d++)worst=Math.max(worst,(mg(d)-mg(d+7))/s);return {start:s,today:Math.round(mg(ti)),worst:Math.round(worst*1000)/10,cis:Object.keys(state.checkins).length,cu:!!$('#cuGo'),log:!!$('#logBtn'),sw:!!document.querySelector('.switch')}}""")
        print("restart:",r);chk(r["worst"]<=25.5 and r["today"]<=r["start"] and r["cis"]==2 and not r["cu"] and r["log"] and not r["sw"],f"restart {r}")
        await pg.close()
        # restart above the original amount still works and still caps at 25% a week
        pg=await fresh(402,874,15)
        await pg.evaluate("()=>{const r=$('#cuIn');r.value=100;r.dispatchEvent(new Event('input'))}");await pg.click("#cuPlus");await pg.click("#cuPlus")
        await pg.click("#cuGo");await pg.wait_for_timeout(400)
        r=await pg.evaluate("""()=>{const su=state.setup,ti=diff(su.start,todayIso()),mg=d=>planFor(su,d).mg,s=state.catchup.mg;let worst=0;for(let d=ti;d+7<phases(su).total;d++)worst=Math.max(worst,(mg(d)-mg(d+7))/s);return {start:s,today:Math.round(mg(ti)),worst:Math.round(worst*1000)/10}}""")
        print("restart above start:",r);chk(r["worst"]<=25.5 and r["today"]>=0.9*r["start"],f"restart high {r}");await pg.close()
        # keep the plan
        pg=await fresh(402,874,15);await pg.click("#cuKeep");await pg.wait_for_timeout(300)
        r=await pg.evaluate("({cu:!!$('#cuGo'),log:!!$('#logBtn')})");print("kept plan:",r);chk(not r["cu"] and r["log"],f"keep {r}");await pg.close()
        # check-in with 0 logs, then with real data
        for vw,vh in SIZES:
            pg=await fresh(vw,vh,15);await pg.evaluate("openCheckin(1)");await pg.wait_for_timeout(300)
            r=await pg.evaluate("""()=>({avg:document.querySelector('.ci-grid div+div b').textContent,title:document.querySelector('.verdict h3').textContent,opts:[...document.querySelectorAll('[data-opt]')].map(b=>b.textContent)})""")
            print(vw,"0 logs check-in:",r);chk(r["avg"]=="No logs" and "Keep going" not in r["title"] and any("drink now" in o for o in r["opts"]),f"{vw} ci0 {r}")
            await pg.close()
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.reload();await pg.wait_for_timeout(1200);await pg.evaluate("openCheckin(0)");await pg.wait_for_timeout(300)
            r=await pg.evaluate("""()=>{const R=[...document.querySelectorAll('.cisx')].map(e=>e.getBoundingClientRect());let ov=0;for(let i=1;i<R.length;i++)if(R[i].top<R[i-1].bottom-0.5)ov++;const blue=[...document.querySelectorAll('#sheet a')].filter(a=>getComputedStyle(a).color==='rgb(0, 0, 238)').length;return {rows:R.length,h:R.map(r=>Math.round(r.height)),overlaps:ov,blue}}""")
            print(vw,"symptom rows:",r);chk(r["rows"]==4 and r["overlaps"]==0 and r["blue"]==0 and min(r["h"])>=18,f"{vw} rows {r}")
            await pg.close()
        print("fails",fails);print("errs",errs)
asyncio.run(main())
