"""Clinical review fixes: meds screener, headache red flags, Strong headache, 911, mug-drop lock-in after 3 days,
optional hold before zero, new safety sources. Usage: python3 test_clinical.py [outdir]"""
import asyncio,os,sys
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/lastcup_clinical"
from playwright.async_api import async_playwright
SEED="""(back)=>{const pad=n=>String(n).padStart(2,'0');const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
  const s=new Date();s.setDate(s.getDate()-back);
  localStorage.setItem('lastcup.v1',JSON.stringify({setup:{mugOz:12,fill:90,mugs:2,mg8:95,start:iso(s)},logs:{},onboarded:true,checkins:{0:{title:'ok',applied:false},1:{title:'ok',applied:false},2:{title:'ok',applied:false},3:{title:'ok',applied:false},4:{title:'ok',applied:false}},rtNudge:false,notePrompt:false}));}"""
fails=[]
def check(c,msg):
    print(("PASS " if c else "FAIL ")+msg)
    if not c: fails.append(msg)
async def fresh(b,back,W=402,H=874):
    pg=await b.new_page(viewport={"width":W,"height":H},device_scale_factor=1);errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    await pg.goto(U);await pg.evaluate(SEED,back);await pg.reload();await pg.wait_for_timeout(900);return pg,errs
async def main():
    os.makedirs(OUT,exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME)
        # 1. screener result with meds = yes
        pg,errs=await fresh(b,10)
        html=await pg.evaluate("sensResultHTML(sensScore({jit:'rarely',sleep:'rarely',anx:'no',meds:'yes'}))")
        check("lithium" in html and "song2024" not in html and "200 mg" in html,"screener result names lithium/clozapine and the 200 mg pregnancy advice")
        mini=await pg.evaluate("sensResultMini(sensScore({jit:'rarely',sleep:'rarely',anx:'no',meds:'yes'}))")
        check("check this plan with your doctor" in mini,"onboarding mini result flags medicine or pregnancy")
        q=await pg.evaluate("SENS_Q.find(q=>q.k==='meds').q");check("lithium, clozapine" in q,"meds question lists lithium and clozapine")
        # 2. headache screens all carry red flags
        for k in [None,"fuzzy","throb","eyes"]:
            await pg.evaluate(f"openHeadache({'null' if k is None else repr(k)},false)");await pg.wait_for_timeout(200)
            t=await pg.inner_text("#sheet")
            check("worst of your life" in t and "stiff neck" in t,f"headache screen {k or 'picker'} has red flags")
            if k=="eyes":
                check("Strong, after a big cut" in t and "glaucoma" in t,"Strong screen renamed and warns about eye pain")
                await pg.screenshot(path=f"{OUT}/strong.png")
            if k=="throb": check("both sides" not in t.lower() and "within 7 days" in t,"throbbing intro is timing-based"); check("20 weeks of pregnancy" in t,"pain reliever cautions shown")
        check("911" in await pg.evaluate("SYMPTOMS.find(x=>x.k==='wired').r.map(r=>r.p).join(' ')"),"too wired: chest pain says call 911")
        # 3. research page counts and links
        n=await pg.evaluate("Object.keys(SRC).length");grp=await pg.evaluate("SRC_GROUPS.reduce((a,g)=>a+Object.keys(g[2]).filter(k=>SRC[k]).length,0)")
        check(n==grp,f"every source is grouped ({n} sources, {grp} grouped)")
        bad=await pg.evaluate("Object.keys(SRC).filter(k=>/webmdchoc|hpsens|dga2020|dailycoffeenews|news-medical|healthpartners/.test(k+SRC[k].u))")
        check(bad==[],f"secondhand sources swapped out: {bad}")
        miss=await pg.evaluate("(()=>{const h=document.documentElement.outerHTML;return [...h.matchAll(/srcLinks\\(\\[([^\\]]*)\\]/g)].flatMap(m=>m[1].split(',').map(x=>x.trim().replace(/[\\\"']/g,''))).filter(k=>k&&!/^[a-z]$/.test(k)&&!SRC[k])})()")
        check(miss==[],f"no citation points at a missing source: {miss}")
        await pg.close()
        # 4. mug drop: 2 days at 1 mug -> no offer; 3 days -> offer
        for days,want in [(2,False),(3,True)]:
            pg,errs=await fresh(b,12)
            await pg.evaluate(f"""()=>{{const su=state.setup,t=todayIso();
              for(let i=0;i<=12;i++){{const d=addDays(t,-i),p=planFor(su,diff(su.start,d));state.logs[d]=i<{days}?{{fill:90,mugs:1,sx:{{}}}}:{{fill:p.fill,mugs:p.mugs,sx:{{}}}}}}
              save();viewDate=null;draft=null;render()}}""");await pg.wait_for_timeout(300)
            el=await pg.query_selector("#dnLock");txt=(await el.inner_text()) if el else ""
            check(("Down to one mug" in txt)==want,f"mug drop after {days} days: offer shown={bool(el)} '{txt.replace(chr(10),' ')}'")
            if want: await pg.screenshot(path=f"{OUT}/drop-3days.png")
            await pg.close()
        # 5. last step before zero
        for W,H in [(402,874),(375,667),(440,956)]:
            pg,errs=await fresh(b,0,W,H)
            P=await pg.evaluate("phases(state.setup).total")
            await pg.evaluate(SEED,P-1);await pg.reload();await pg.wait_for_timeout(2500)
            await pg.evaluate("""()=>{const su=state.setup,t=todayIso();for(let i=0;i<=diff(su.start,t);i++){const d=addDays(t,-i),p=planFor(su,diff(su.start,d));state.logs[d]={fill:p.fill,mugs:p.mugs,sx:{}}}save();viewDate=null;draft=null;render()}""");await pg.wait_for_timeout(300)
            el=await pg.query_selector("#dnLast");check(bool(el),f"{W}x{H}: last-step nudge shows the day before zero")
            ov=await pg.evaluate("document.documentElement.scrollHeight-innerHeight");check(ov<=0,f"{W}x{H}: Today does not scroll (overflow {ov})")
            await pg.screenshot(path=f"{OUT}/last-{W}.png")
            if el and W==402:
                before=await pg.evaluate("(()=>{const su=state.setup,ti=diff(su.start,todayIso());return [planFor(su,ti).fill,planFor(su,ti+1).fill,phases(su).total]})()")
                await el.click();await pg.wait_for_timeout(300);await pg.screenshot(path=f"{OUT}/last-sheet.png")
                await pg.click("#lhYes");await pg.wait_for_timeout(300)
                after=await pg.evaluate("(()=>{const su=state.setup,ti=diff(su.start,todayIso());return [planFor(su,ti).fill,planFor(su,ti+1).fill,planFor(su,ti+3).fill,planFor(su,ti+4).fill,phases(su).total]})()")
                print("before [today,tomorrow,total]",before,"after [today,+1,+3,+4,total]",after)
                check(after[1]==before[0] and after[2]==before[0] and after[4]>before[2],"hold keeps today's level 3 more days and moves the finish out")
                check(await pg.query_selector("#dnLast") is None,"nudge does not come back after answering")
            check(errs==[],f"{W}x{H}: no page errors {errs}")
            await pg.close()
        await b.close()
    print("fails",fails)
asyncio.run(main())
