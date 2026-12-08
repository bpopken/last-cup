"""Growth features (Dec 2026): shorter onboarding, one-slot nudges (reminder, install, screener, why, backup),
milestones and share cards, skipped-caffeine line, life after the plan, and the fridge chart link.
Usage: python3 test_growth.py [outdir] [width height]"""
import asyncio,os,sys
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/lastcup_growth"
W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (402,874)
from playwright.async_api import async_playwright
def seed(days_ago,extra="{}"):
    return """()=>{const pad=n=>String(n).padStart(2,'0');const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
  const s=new Date();s.setDate(s.getDate()-%d);
  localStorage.setItem('lastcup.v1',JSON.stringify(Object.assign({setup:{mugOz:12,fill:90,mugs:2,mg8:95,start:iso(s)},logs:{},onboarded:true,rtNudge:false,notePrompt:false},%s)));}"""%(days_ago,extra)
FILL="""(n)=>{const su=state.setup,t=todayIso();for(let i=1;i<=n;i++){const d=addDays(t,-i);if(d<su.start)break;const p=planFor(su,diff(su.start,d));state.logs[d]={fill:p.fill,mugs:p.mugs,sx:{}}}
  state.msInit=false;state.ms={};save();viewDate=null;draft=null;checkins=null;render()}"""
async def shot(pg,name):
    os.makedirs(OUT,exist_ok=True);await pg.wait_for_timeout(250);await pg.screenshot(path=f"{OUT}/{name}.png")
async def over(pg):return await pg.evaluate("document.documentElement.scrollHeight-innerHeight")
async def nudge(pg):
    el=await pg.query_selector("[id^=dn_],#dnHead,#dnLock,#dnNote,#dnRT")
    return (await el.get_attribute("id"),(await el.inner_text()).replace("\n"," ")) if el else None
async def log_today(pg):
    await pg.click("#logBtn");await pg.wait_for_timeout(400)
    if await pg.is_visible("#sheet.open"):await pg.click("#closeSheet");await pg.wait_for_timeout(300)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        pg=await b.new_page(viewport={"width":W,"height":H},device_scale_factor=1,user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",has_touch=True);pg.on("pageerror",lambda e:errs.append(str(e)))
        # 1. onboarding: count screens, no install step, no screener
        await pg.goto(U);await pg.evaluate("()=>localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1500)
        await shot(pg,"01-welcome");print("welcome:",(await pg.inner_text(".lede"))[:60],"| overflow",await over(pg))
        n=1;seen=[]
        while True:
            btn=await pg.query_selector("#obNext")
            if not btn:break
            txt=await btn.inner_text();eb=await pg.query_selector(".ob .eyebrow");seen.append((await eb.inner_text()) if eb else "welcome")
            if txt in("Start my plan",):await shot(pg,"02-reveal");print("reveal day 1:",await pg.inner_text(".pre"),"| overflow",await over(pg));await btn.click();break
            await btn.click();await pg.wait_for_timeout(250);n+=1
        print("screens:",n,"|"," / ".join(seen))
        await pg.wait_for_timeout(500);await shot(pg,"03-today-day1");print("today overflow",await over(pg))
        await log_today(pg);await shot(pg,"04-done-day1");print("day1 nudge:",await nudge(pg),"| overflow",await over(pg))
        await pg.click("#dn_rem");await pg.wait_for_timeout(300);await shot(pg,"05-reminder-sheet")
        print("gcal:",(await pg.get_attribute("#remG","href"))[:150])
        print("ics:",(await pg.evaluate("icsText('07:30','2027-02-10')")).replace("\r\n"," | ")[:400])
        await pg.click("#closeSheet")
        # 2. day 2 to 3: install, screener, why nudges in order
        await pg.evaluate(seed(2));await pg.reload();await pg.wait_for_timeout(1300);await pg.evaluate(FILL,2)
        await log_today(pg);print("day3 nudge (rem):",await nudge(pg))
        await pg.evaluate("()=>{state.reminder={time:'08:00',set:todayIso()};save();render()}");print("day3 nudge (next):",await nudge(pg))
        await pg.click("#dn_inst");await pg.wait_for_timeout(300);await shot(pg,"06-install-sheet");await pg.click("#inLater");await pg.wait_for_timeout(300)
        print("after not now:",await nudge(pg))
        await pg.evaluate("()=>{state.sens={level:'typical'};save();render()}");print("then:",await nudge(pg))
        # 3. mid plan: skipped line, milestones, backup nudge, share card
        await pg.evaluate(seed(16,"{reminder:{time:'08:00',set:'2026-01-01'},sens:{level:'typical'},why:['alert']}"));await pg.reload();await pg.wait_for_timeout(1300);await pg.evaluate(FILL,16)
        await shot(pg,"07-today-mid");print("hero:",(await pg.inner_text(".hero-side")).replace("\n"," | "),"| overflow",await over(pg))
        await log_today(pg);await shot(pg,"08-done-mid");print("donebar:",(await pg.inner_text(".donebar")).replace("\n"," | "),"| nudge:",await nudge(pg),"| overflow",await over(pg))
        print("milestones:",await pg.evaluate("JSON.stringify(state.ms)"))
        await pg.click("nav >> text=Progress");await pg.wait_for_timeout(400)
        ms=await pg.query_selector(".mslist");await ms.scroll_into_view_if_needed();await shot(pg,"09-progress-milestones")
        print("progress list:",(await ms.inner_text()).replace("\n"," | "))
        await pg.click("[data-msshare=cut25]");await pg.wait_for_timeout(1500);await shot(pg,"10-share-card")
        img=await pg.query_selector(".shareimg");print("share card shown:",bool(img))
        if img:
            src=await img.get_attribute("src");import base64;open(f"{OUT}/share-card.png","wb").write(base64.b64decode(src.split(",")[1]))
        await pg.click("#closeSheet");await pg.click("#sharePlanBtn");await pg.wait_for_timeout(1500)
        img=await pg.query_selector(".shareimg")
        if img:
            src=await img.get_attribute("src");open(f"{OUT}/plan-card.png","wb").write(base64.b64decode(src.split(",")[1]))
        await pg.click("#closeSheet")
        # 4. after the plan: free screen, yes, slip
        await pg.evaluate(seed(45,"{reminder:{time:'08:00',set:'2026-01-01'},sens:{level:'typical'},why:['alert'],lastBackup:'2099-01-01'}"));await pg.reload();await pg.wait_for_timeout(1300)
        await pg.evaluate("""()=>{const su=state.setup,t=todayIso();for(let i=1;i<=45;i++){const d=addDays(t,-i);const p=planFor(su,diff(su.start,d));state.logs[d]={fill:p.fill,mugs:p.fill?p.mugs:0,sx:{}}}state.checkins={0:{},1:{},2:{},3:{},4:{},5:{}};state.msInit=false;state.ms={};save();render()}""")
        await shot(pg,"11-free");print("free:",(await pg.inner_text("#app .donesec")).replace("\n"," | ")[:300],"| overflow",await over(pg))
        await pg.click("#frYes");await pg.wait_for_timeout(400);await shot(pg,"12-free-yes");print("after yes:",(await pg.inner_text(".donebar")).replace("\n"," | "),"| nudge",await nudge(pg))
        await pg.evaluate("()=>{delete state.logs[todayIso()];save();render()}");await pg.click("#frSome");await pg.wait_for_timeout(300)
        await pg.evaluate("()=>{draft.fill=60;draft.mugs=1}");await log_today(pg);await shot(pg,"13-slip");print("slip nudge:",await nudge(pg))
        await pg.click("#dn_slip");await pg.wait_for_timeout(300);await shot(pg,"14-slip-sheet");await pg.click("#closeSheet")
        # 5. fridge chart has the link
        svg=await pg.evaluate("fridgeSVG(state.setup)");print("fridge link:","Make your own plan" in svg)
        # 6. Learn leads with a quit finding
        await pg.evaluate("()=>{localStorage.clear()}")
        print("first fact tag:",await pg.evaluate("FACTS[0].t"))
        print("errs",errs);await b.close()
asyncio.run(main())
