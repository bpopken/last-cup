# Past days: add or fix a log for a day you missed.
# - Entry points: done screen link ("Add yesterday" when yesterday is empty, else "Past days"), the date on Today,
#   Progress under the chart, Menu > Your plan > Past days, the catch-up "I kept to the plan" link, and the weekly check-in.
# - The list shows plan days before today, newest first, with "Not logged" for empty days; the editor saves fill and mugs,
#   keeps symptoms on an update, never touches today or the plan, and goes back to the list.
# - Sheets fit at the three sizes: tab bar visible, no text under 10 px, rows and buttons at least 44 px.
# Usage: python3 test_past_days.py [shots_dir]
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
from test_nav_fit import NAV,SMALL,SIZES
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
OUT=sys.argv[1] if len(sys.argv)>1 else None
from playwright.async_api import async_playwright
# mid seed: plan started 8 days ago, days 0..7 logged. Drop 2 days ago and yesterday, log today.
PREP="""(v)=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.surfIntro=true;const p=n=>String(n).padStart(2,'0'),iso=d=>d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()),ago=n=>{const d=new Date();d.setDate(d.getDate()-n);return iso(d)};
 delete s.logs[ago(1)];delete s.logs[ago(3)];if(v.today)s.logs[ago(0)]={fill:60,mugs:2,sx:{}};else delete s.logs[ago(0)];s.checkins={0:{title:'x',applied:true}};localStorage.setItem('lastcup.v1',JSON.stringify(s))}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[];fails=[]
        def chk(ok,msg):
            if not ok:fails.append(msg)
        async def fresh(vw,vh,v={}):
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.evaluate(PREP,v);await pg.reload();await pg.wait_for_timeout(1300);return pg
        FIT="""()=>{const sh=$('#sheet'),r=sh.getBoundingClientRect(),nav=document.querySelector('.tabbar').getBoundingClientRect();const small=[...sh.querySelectorAll('button')].filter(e=>{const q=e.getBoundingClientRect();return q.width&&q.height<44&&!e.classList.contains('linkbtn')&&!e.classList.contains('backlink')&&!e.classList.contains('close')&&!e.classList.contains('amt')}).map(e=>e.id||e.textContent.trim().slice(0,20));return {bottom:Math.round(r.bottom),navTop:Math.round(nav.top),small,title:$('#sheetTitle').textContent}}"""
        for vw,vh in SIZES:
            tag=f"{vw}x{vh}"
            # done screen link says Add yesterday and opens the editor for yesterday
            pg=await fresh(vw,vh,{"today":1})
            r=await pg.evaluate("""()=>({lbl:$('#pdBtn')&&$('#pdBtn').textContent.replace(/\u00a0/g,' '),ov:document.documentElement.scrollHeight-innerHeight,wrap:(()=>{const bs=[...document.querySelectorAll('.donelinks button')].map(b=>Math.round(b.getBoundingClientRect().top));return new Set(bs).size})()})""")
            print(tag,"done screen:",r);chk(r["lbl"]=="Add yesterday" and r["ov"]<=0 and r["wrap"]==1,f"{tag} done {r}")
            if OUT:await pg.wait_for_timeout(900);await pg.screenshot(path=f"{OUT}/{tag}-1-done.png")
            await pg.click("#pdBtn");await pg.wait_for_timeout(250)
            f=await pg.evaluate(FIT);nav=await pg.evaluate(NAV);sm=await pg.evaluate(SMALL)
            print(tag,"editor:",f,nav,sm);chk("yesterday" in f["title"] and f["bottom"]<=f["navTop"]+2 and not f["small"] and nav=="ok" and not sm,f"{tag} editor {f} {nav} {sm}")
            sc=await pg.evaluate("$('#sheet').scrollHeight-$('#sheet').clientHeight");print(tag,"editor sheet scroll:",sc)
            if OUT:await pg.screenshot(path=f"{OUT}/{tag}-2-editor.png")
            await pg.evaluate("()=>{const r=$('#pdIn');r.value=50;r.dispatchEvent(new Event('input'))}");await pg.click("#pdMinus")
            before=await pg.evaluate("JSON.stringify([state.adj||[],state.logs[todayIso()]])")
            await pg.click("#pdSave");await pg.wait_for_timeout(300)
            r=await pg.evaluate("""()=>({y:state.logs[addDays(todayIso(),-1)],same:JSON.stringify([state.adj||[],state.logs[todayIso()]]),title:$('#sheetTitle').textContent,miss:[...document.querySelectorAll('.pdmiss')].length,lbl:$('#pdBtn').textContent.replace(/\u00a0/g,' ')})""")
            print(tag,"saved:",r["y"],"back to",r["title"],"missing left",r["miss"],"done link now",r["lbl"])
            chk(r["y"]["fill"]==50 and r["y"]["mugs"]==1.5 and r["same"]==before and r["title"]=="Past days" and r["miss"]==1 and r["lbl"]=="Past days",f"{tag} save {r}")
            f=await pg.evaluate(FIT);nav=await pg.evaluate(NAV);sm=await pg.evaluate(SMALL)
            rows=await pg.evaluate("[...document.querySelectorAll('.pdlist button')].map(b=>Math.round(b.getBoundingClientRect().height))")
            print(tag,"list:",f,nav,sm,"rows",len(rows),"min h",min(rows));chk(f["bottom"]<=f["navTop"]+2 and nav=="ok" and not sm and min(rows)>=44 and len(rows)==8,f"{tag} list {f} {rows}")
            if OUT:await pg.screenshot(path=f"{OUT}/{tag}-3-list.png")
            # update an old logged day keeps its symptoms
            d=await pg.evaluate("addDays(todayIso(),-5)");sx0=await pg.evaluate(f"JSON.stringify(state.logs['{d}'].sx)")
            await pg.click(f"[data-pd='{d}']");await pg.wait_for_timeout(200)
            lbl=await pg.evaluate("$('#pdSave').textContent");await pg.click("#pdPlus");await pg.click("#pdSave");await pg.wait_for_timeout(200)
            sx1=await pg.evaluate(f"JSON.stringify(state.logs['{d}'].sx)");print(tag,"update button:",lbl,"symptoms kept",sx0==sx1);chk(lbl.startswith("Update") and sx0==sx1,f"{tag} update {lbl}")
            await pg.close()
            # Today (not logged): date opens the list; Log still fits
            pg=await fresh(vw,vh)
            r=await pg.evaluate("""()=>({ov:document.documentElement.scrollHeight-innerHeight,gap:Math.round(document.querySelector('.tabbar').getBoundingClientRect().top-$('#logBtn').getBoundingClientRect().bottom),h:(()=>{const q=$('#pdNav').getBoundingClientRect();const s=getComputedStyle($('#pdNav'),'::before');return Math.round(q.height+2*parseFloat(s.top)*-1)})()})""")
            sm=await pg.evaluate(SMALL);print(tag,"Today unlogged:",r,sm);chk(r["ov"]<=0 and r["gap"]>=0 and not sm and r["h"]>=44,f"{tag} today {r} {sm}")
            await pg.click("#pdNav");await pg.wait_for_timeout(200);t=await pg.evaluate("$('#sheetTitle').textContent");chk(t=="Past days",f"{tag} date link {t}")
            await pg.close()
        # Progress link, menu row, check-in fill-in, catch-up keep
        pg=await fresh(402,874)
        await pg.click("[data-tab=progress]");await pg.wait_for_timeout(300)
        l=await pg.evaluate("$('#pdProg').textContent");await pg.click("#pdProg");await pg.wait_for_timeout(200);t=await pg.evaluate("$('#sheetTitle').textContent")
        print("Progress link:",l,"->",t);chk("Missed a day" in l and t=="Past days","progress link")
        if OUT:
            await pg.evaluate("closeSheet()");await pg.wait_for_timeout(300);await pg.evaluate("$('#pdProg').scrollIntoView({block:'center'})");await pg.screenshot(path=f"{OUT}/402-4-progress.png")
        await pg.evaluate("openMenu()");await pg.wait_for_timeout(200)
        m=await pg.evaluate("$('[data-m=past]').textContent");await pg.click("[data-m=past]");await pg.wait_for_timeout(200);t=await pg.evaluate("$('#sheetTitle').textContent")
        print("Menu row:",m,"->",t);chk("Past days" in m and "not logged" in m and t=="Past days","menu row")
        await pg.evaluate("openCheckin(0)");await pg.wait_for_timeout(300)
        has=await pg.evaluate("!!$('#ciFill')");chk(has,"check-in fill link")
        if OUT:await pg.screenshot(path=f"{OUT}/402-5-checkin.png")
        await pg.click("#ciFill");await pg.wait_for_timeout(200)
        r=await pg.evaluate("({t:$('#sheetTitle').textContent,n:document.querySelectorAll('.pdlist button').length,back:$('#pdBack').textContent})");print("Check-in fill in:",r);chk(r["t"]=="Past days" and r["n"]==7 and "check-in" in r["back"],f"ci list {r}")
        d=await pg.evaluate("document.querySelector('.pdlist .pdmiss').closest('button').dataset.pd");await pg.click(f"[data-pd='{d}']");await pg.click("#pdSave");await pg.wait_for_timeout(200);await pg.click("#pdBack");await pg.wait_for_timeout(300)
        r=await pg.evaluate("({t:$('#sheetTitle').textContent,n:document.querySelector('.ci-grid b').textContent,fill:!!$('#ciFill')})");print("Back in check-in:",r);chk(r["t"]=="Week 1" and r["n"]=="7/7" and not r["fill"],f"ci back {r}")
        await pg.close()
        GAP="""(n)=>{const p=x=>String(x).padStart(2,'0');const d=new Date();d.setDate(d.getDate()-n);localStorage.setItem('lastcup.v1',JSON.stringify({setup:{mugOz:12,fill:90,mugs:2,mg8:95,start:d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())},logs:{},onboarded:true,surfIntro:true}))}"""
        pg=await b.new_page(viewport={"width":402,"height":874});pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.evaluate(GAP,5);await pg.reload();await pg.wait_for_timeout(1200)
        await pg.click("#cuKeep");await pg.wait_for_timeout(300)
        r=await pg.evaluate("({t:$('#sheetTitle')&&$('#sheetTitle').textContent,miss:document.querySelectorAll('.pdmiss').length,log:!!$('#logBtn')})");print("Catch-up keep:",r);chk(r["t"]=="Past days" and r["miss"]==5 and r["log"],f"cu keep {r}")
        await pg.close()
        print("fails",fails);print("errs",errs)
asyncio.run(main())
