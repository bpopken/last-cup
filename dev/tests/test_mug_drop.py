"""Down to fewer mugs than the plan: the plan should follow.
Scenario: 12 oz mug, 2 mugs at 90%. On plan through day 8, then 3 days running (2 days ago, yesterday, today) at 1 mug at 90%. The offer waits for day 3.
Usage: python3 test_mug_drop.py [outdir] [width height]"""
import asyncio,os,sys
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
OUT=sys.argv[1] if len(sys.argv)>1 else "/tmp/lastcup_drop"
W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (402,874)
from playwright.async_api import async_playwright
SEED="""()=>{
  const pad=n=>String(n).padStart(2,'0');const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
  const s=new Date();s.setDate(s.getDate()-10);
  localStorage.setItem('lastcup.v1',JSON.stringify({setup:{mugOz:12,fill:90,mugs:2,mg8:95,start:iso(s)},logs:{},onboarded:true,checkins:{0:{title:'ok',applied:false}},rtNudge:false,notePrompt:false}));}"""
LOGS="""()=>{const su=state.setup,t=todayIso();
  for(let i=1;i<=10;i++){const d=addDays(t,-i),p=planFor(su,diff(su.start,d));state.logs[d]=i<=2?{fill:90,mugs:1,sx:{}}:{fill:p.fill,mugs:p.mugs,sx:{}}}
  save();viewDate=null;draft=null;render()}"""
async def shot(pg,name):
    os.makedirs(OUT,exist_ok=True);await pg.wait_for_timeout(250);await pg.screenshot(path=f"{OUT}/{name}.png")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        pg=await b.new_page(viewport={"width":W,"height":H},device_scale_factor=2);pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.evaluate(SEED);await pg.reload();await pg.wait_for_timeout(1500)
        await pg.evaluate(LOGS);await shot(pg,"1-today-before-log")
        print("today says:",await pg.inner_text(".instruction"))
        # log 1 mug at 90%
        await pg.evaluate("()=>{draft.fill=90;draft.mugs=1}");await pg.click("#logBtn");await pg.wait_for_timeout(400)
        if await pg.is_visible("#sheet.open"):
            await pg.click("#closeSheet")
        await shot(pg,"2-done-after-log")
        print("tomorrow:",await pg.inner_text("#tmBtn"))
        has=await pg.query_selector("#dnLock")
        print("lock offer:",(await has.inner_text()).replace("\n"," ") if has else None)
        print("overflow",await pg.evaluate("document.documentElement.scrollHeight-innerHeight"))
        if has:
            await pg.click("#dnLock");await shot(pg,"3-offer-sheet")
            print("sheet:",(await pg.inner_text("#sheetTitle")),"|",(await pg.inner_text(".lkstats")).replace("\n"," | "))
            print("sheet button visible:",await pg.is_visible("#lkYes"))
            await pg.click("#lkYes");await pg.wait_for_timeout(400);await shot(pg,"4-done-after-accept")
            print("tomorrow after:",await pg.inner_text("#tmBtn"))
            # tomorrow's Today
            nxt=await pg.evaluate("(()=>{const su=state.setup,ti=diff(su.start,todayIso());const a=planFor(su,ti+1),z=planFor(su,ti+8),w=(planFor(su,ti).mg-z.mg)/planFor(su,ti).mg;return {a,z,wkCutPctOfStart:Math.round((planFor(su,ti+1).mg-z.mg)/baseMg(su)*100)}})()")
            print("tomorrow plan:",nxt)
        await pg.wait_for_timeout(3200)
        # menu: set your level
        await pg.click("#menuBtn") if await pg.query_selector("#menuBtn") else None
        lv=await pg.query_selector("[data-m=level]")
        print("menu level row:",bool(lv))
        if lv:
            await lv.scroll_into_view_if_needed();await shot(pg,"5-menu")
            await lv.click();await pg.wait_for_timeout(400);await shot(pg,"6-set-level")
            print("level screen:",await pg.inner_text("#cuH"),"| overflow",await pg.evaluate("document.documentElement.scrollHeight-innerHeight"),"| tabbar",await pg.is_visible(".tabbar"))
            await pg.evaluate("()=>{cuDraft.fill=80;cuDraft.mugs=1}");await pg.click("#cuGo");await pg.wait_for_timeout(400)
            print("after set level: tomorrow",await pg.evaluate("(()=>{const su=state.setup,ti=diff(su.start,todayIso());return planFor(su,ti+1)})()"),"today log kept:",await pg.evaluate("!!state.logs[todayIso()]"))
            await shot(pg,"7-after-set-level")
        print("errs",errs);await b.close()
asyncio.run(main())
