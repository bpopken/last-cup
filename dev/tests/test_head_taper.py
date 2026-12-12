"""Headaches following cuts: Today nudge, adjust-taper sheet, past-first-finish warning.
Scenario: 12 oz mug, 2 mugs at 90%, on plan for 12 days with a drop each day. Headaches rated on chosen days.
Usage: python3 test_head_taper.py [outdir] [width height]"""
import asyncio,os,sys,json
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/lastcup_headtaper"
W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (402,874)
from playwright.async_api import async_playwright
SEED="""()=>{
  const pad=n=>String(n).padStart(2,'0');const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
  const s=new Date();s.setDate(s.getDate()-12);
  localStorage.setItem('lastcup.v1',JSON.stringify({setup:{mugOz:12,fill:90,mugs:2,mg8:95,start:iso(s)},logs:{},onboarded:true,checkins:{0:{title:'ok',applied:false}},rtNudge:false,notePrompt:false}));}"""
# heads: {daysAgo: severity}; today (0) is logged too so the done screen shows
LOGS="""(o)=>{const su=state.setup,t=todayIso();state.logs={};
  for(let i=0;i<=12;i++){const d=addDays(t,-i),p=planFor(su,diff(su.start,d));state.logs[d]={fill:p.fill,mugs:p.mugs,sx:{head:o.heads[i]??0}}}
  if(o.origMugs){state.orig={setup:Object.assign({},su,{mugs:o.origMugs}),date:su.start}}
  delete state.headAskUntil;delete state.headSlowed;state.adj=[];_pc={k:null};
  save();viewDate=null;draft=null;tab='today';closeSheet();render()}"""
fails=[]
def check(c,msg):
    print(("PASS " if c else "FAIL ")+msg)
    if not c:fails.append(msg)
async def shot(pg,name):
    os.makedirs(OUT,exist_ok=True);await pg.wait_for_timeout(300);await pg.screenshot(path=f"{OUT}/{name}.png")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        pg=await b.new_page(viewport={"width":W,"height":H},device_scale_factor=2);pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.evaluate(SEED);await pg.reload();await pg.wait_for_timeout(1500)
        # 2 moderate headaches: no nudge
        await pg.evaluate(LOGS,{"heads":{1:2,4:2}})
        check(not await pg.query_selector("#dnTaper"),"2 moderate headaches: no nudge")
        # 3 mild headaches: no nudge
        await pg.evaluate(LOGS,{"heads":{1:1,3:1,5:1}})
        check(not await pg.query_selector("#dnTaper"),"3 mild headaches: no nudge")
        # 3 moderate or worse: nudge
        await pg.evaluate(LOGS,{"heads":{0:2,2:3,5:2}})
        nd=await pg.query_selector("#dnTaper")
        check(bool(nd),"3 moderate+ headaches after cuts: nudge on Today")
        if nd:print("  nudge:",(await nd.inner_text()).replace("\n"," / "))
        ov=await pg.evaluate("document.documentElement.scrollHeight-innerHeight")
        check(ov<=0,f"Today does not scroll (overflow {ov})")
        await shot(pg,"1-today-nudge")
        await pg.click("#dnTaper");await pg.wait_for_timeout(300)
        check(await pg.is_visible("#sheet.open"),"nudge opens the adjust sheet")
        print("  title:",await pg.inner_text("#sheetTitle"))
        print("  choices:",(await pg.inner_text(".tachoices")).replace("\n"," | "))
        await shot(pg,"2-adjust-small")
        await pg.click("[data-ta=hold]");await pg.wait_for_timeout(200)
        check(await pg.get_attribute("[data-ta=hold]","aria-checked")=="true","hold option selectable")
        await shot(pg,"3-adjust-hold")
        await pg.click("[data-ta=small]");await pg.wait_for_timeout(200)
        before=await pg.evaluate("JSON.stringify(state.adj)")
        await pg.click("#taGo");await pg.wait_for_timeout(300)
        t=await pg.inner_text("#sheetTitle")
        check("past your first finish" in t,"slowing past the first finish shows a warning")
        check(await pg.evaluate("JSON.stringify(state.adj)")==before,"warning does not change the plan yet")
        print("  warning:",(await pg.inner_text(".why")))
        await shot(pg,"4-warning")
        await pg.click("#taBack");await pg.wait_for_timeout(200)
        check("Headaches" in await pg.inner_text("#sheetTitle"),"Back returns to the adjust sheet")
        await pg.click("#taGo");await pg.wait_for_timeout(200)
        end0=await pg.evaluate("phases(state.setup).total")
        await pg.click("#taGo");await pg.wait_for_timeout(400)
        st=await pg.evaluate("({adj:state.adj,hs:state.headSlowed,t:todayIso(),total:phases(state.setup).total,open:$('#sheet').classList.contains('open')})")
        check(st["total"]>end0 and st["hs"]==st["t"] and not st["open"],f"confirm applies smaller steps (total {end0} -> {st['total']}), headSlowed set")
        check(not await pg.query_selector("#dnTaper"),"nudge gone after slowing (only new headaches count)")
        await shot(pg,"5-today-after")
        # Keep my plan snoozes 7 days
        await pg.evaluate(LOGS,{"heads":{0:2,2:3,5:2}})
        await pg.click("#dnTaper");await pg.click("#taNo");await pg.wait_for_timeout(300)
        su=await pg.evaluate("state.headAskUntil")
        check(su and not await pg.query_selector("#dnTaper"),f"Keep my plan snoozes until {su}")
        # No warning when the new finish stays before the first plan's finish
        await pg.evaluate(LOGS,{"heads":{0:2,2:3,5:2}})
        # a lock-in put this plan well ahead of the first one
        await pg.evaluate("()=>{const su=state.setup,ti=diff(su.start,todayIso());state.adj=[{day:ti,fill:20,rate:90/35,lock:true}];_pc={k:null};save();render()}")
        await pg.click("#dnTaper");await pg.wait_for_timeout(200)
        await pg.click("#taGo");await pg.wait_for_timeout(400)
        st=await pg.evaluate("({adj:(state.adj||[]).length,open:$('#sheet').classList.contains('open')})")
        check(st["adj"]>0 and not st["open"],"within the first finish date: applies with no warning")
        # Progress suggestion opens the same sheet
        await pg.evaluate(LOGS,{"heads":{0:2,2:3,5:2}})
        await pg.evaluate("()=>{tab='progress';render()}");await pg.wait_for_timeout(400)
        y=await pg.query_selector("#hkYes")
        check(bool(y),"Progress shows the suggestion")
        if y:
            print("  progress:",(await pg.inner_text(".hkstat .foryou")).replace("\n"," | "))
            await y.scroll_into_view_if_needed();await shot(pg,"6-progress-suggestion")
            await y.click();await pg.wait_for_timeout(300)
            check("Headaches" in await pg.inner_text("#sheetTitle"),"Progress button opens the adjust sheet")
        # small text / off-screen check on the sheets
        await pg.evaluate(LOGS,{"heads":{0:2,2:3,5:2}});await pg.click("#dnTaper");await pg.wait_for_timeout(300)
        for nm in ["adjust","warn"]:
            if nm=="warn":await pg.click("#taGo");await pg.wait_for_timeout(300)
            bad=await pg.evaluate("""()=>{const o=[];document.querySelectorAll('#sheet *').forEach(e=>{if(!e.childNodes.length)return;const tx=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());if(!tx)return;const r=e.getBoundingClientRect();if(!r.width)return;const fs=parseFloat(getComputedStyle(e).fontSize);
              const sv=e.closest('svg');let eff=fs;if(sv){const k=sv.getBoundingClientRect().width/sv.viewBox.baseVal.width;eff=fs*k}
              if(eff<9.95)o.push('small:'+e.textContent.slice(0,30)+' '+eff.toFixed(1));if(r.left<-1||r.right>innerWidth+1)o.push('off:'+e.textContent.slice(0,30))});return o}""")
            check(not bad,f"{nm} sheet: no text under 10 px or off screen {bad}")
            sh=await pg.evaluate("({sh:$('#sheet').scrollHeight,ch:$('#sheet').clientHeight})")
            print(f"  {nm} sheet scroll {sh['sh']}/{sh['ch']}")
        await shot(pg,"7-warning-final")
        print("errs",errs);await b.close()
        if fails or errs:sys.exit(1)
asyncio.run(main())
