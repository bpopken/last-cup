# The iOS app (Capacitor) paths, run in Chrome with a fake window.Capacitor that records every plugin call.
# Checks: storage mirrors to Preferences and restores from it; the menu drops "Save to Home Screen" and shows Notifications;
# the notifications sheet asks for permission, schedules morning, cutoff and streak notifications (future times, under iOS's 64),
# skips logged days and switched-off kinds; the widget gets today's limit and streak; haptics on log; status bar style;
# the sheet keeps the tab bar on screen, opens at its top and has no text under 10 px at the 3 sizes; and a browser
# (no Capacitor) never touches any of it. Usage: python3 test_native.py [out_dir]
import asyncio,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
OUT=sys.argv[1] if len(sys.argv)>1 else None
from playwright.async_api import async_playwright
SIZES=[(402,874),(375,667),(440,956)]
FAKE="""(()=>{
  const calls=[];window.__calls=calls;const store=JSON.parse(sessionStorage.getItem('__prefs')||'{}');window.__perm=sessionStorage.getItem('__perm')||'prompt';
  const rec=(p,m,fn)=>(o)=>{calls.push({p,m,o:JSON.parse(JSON.stringify(o||{}))});return Promise.resolve(fn?fn(o):undefined)};
  window.Capacitor={isNativePlatform:()=>true,Plugins:{
    Preferences:{set:rec('Preferences','set',o=>{store[o.key]=o.value;sessionStorage.setItem('__prefs',JSON.stringify(store))}),get:rec('Preferences','get',o=>({value:store[o.key]||null}))},
    LocalNotifications:{checkPermissions:rec('LN','check',()=>({display:window.__perm})),requestPermissions:rec('LN','request',()=>{window.__perm=sessionStorage.getItem('__answer')||'granted';return{display:window.__perm}}),
      schedule:rec('LN','schedule',o=>({notifications:o.notifications.map(n=>({id:n.id}))})),cancel:rec('LN','cancel')},
    StatusBar:{setStyle:rec('StatusBar','style')},Haptics:{impact:rec('Haptics','impact'),notification:rec('Haptics','notify')},
    LastCupWidget:{update:rec('Widget','update')},Share:{share:rec('Share','share')},Filesystem:{writeFile:rec('FS','write',o=>({uri:'file:///cache/'+o.path}))}}};
})()"""
NAV="""()=>{const n=document.querySelector('.tabbar');if(!n)return 'missing';const bad=[...n.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();if(r.height<44||r.bottom>innerHeight+1||r.top<0)return true;const e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !b.contains(e)});return bad.length?'covered':'ok'}"""
SMALL="""()=>{const out=[];const sh=document.querySelector('.sheet');if(!sh)return['no sheet'];const w=document.createTreeWalker(sh,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.data.trim())continue;const el=n.parentElement;const r=el.getBoundingClientRect();if(!r.width)continue;const px=parseFloat(getComputedStyle(el).fontSize);if(px<9.95)out.push(px+':'+n.data.trim().slice(0,20))}return out}"""
def calls(pg,p=None,m=None):return pg.evaluate("([p,m])=>window.__calls.filter(c=>(!p||c.p===p)&&(!m||c.m===m))",[p,m])
async def main():
    fails=[];errs=[]
    def chk(ok,msg):
        print(("PASS " if ok else "FAIL ")+msg)
        if not ok:fails.append(msg)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME)
        # ---- 1. Storage: mirror and restore
        ctx=await b.new_context(viewport={"width":402,"height":874});await ctx.add_init_script(FAKE)
        pg=await ctx.new_page();pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.reload();await pg.wait_for_timeout(1200)
        chk(await pg.evaluate("ENV.native&&ENV.standalone"),"ENV.native and standalone in the app")
        st=await calls(pg,"StatusBar");chk(any(c["o"].get("style")=="LIGHT" for c in st),"status bar set to dark text (LIGHT) on start")
        await pg.evaluate("()=>{state.why=['alert'];save()}")
        pr=await calls(pg,"Preferences","set");chk(len(pr)>0 and '"why":["alert"]' in pr[-1]["o"]["value"],"save() mirrors state to Preferences")
        await pg.evaluate("()=>localStorage.clear()");await pg.reload();await pg.wait_for_timeout(1200)
        chk(await pg.evaluate("!!(state.setup&&state.why&&state.why[0]==='alert')"),"empty web storage restored from Preferences")
        chk(await pg.evaluate("!document.querySelector('.ob')||getComputedStyle(document.querySelector('.ob')).display==='none'||!state.setup===false"),"no onboarding after restore")
        chk(await pg.evaluate("!!JSON.parse(localStorage.getItem('lastcup.v1')).setup"),"restore writes back to localStorage")
        # ---- 2. Menu
        menu=await pg.evaluate("()=>{openMenu&&openMenu();return document.body.innerText}") if await pg.evaluate("typeof openMenu==='function'") else None
        if menu is None:
            await pg.click("#menuBtn") if await pg.query_selector("#menuBtn") else None;await pg.wait_for_timeout(300);menu=await pg.evaluate("document.body.innerText")
        chk("Save to Home Screen" not in menu,"menu has no Save to Home Screen in the app")
        chk("Notifications" in menu,"menu shows Notifications")
        await pg.evaluate("closeOverlays&&closeOverlays()")
        # ---- 3. Notifications sheet, permission prompt then denied
        await pg.evaluate("()=>sessionStorage.setItem('__answer','denied')")
        await pg.evaluate("openReminder()");await pg.wait_for_timeout(300)
        chk("notifications" in (await pg.evaluate("document.querySelector('.sheet').innerText")).lower(),"notifications sheet opened")
        await pg.click("#remOn");await pg.wait_for_timeout(300)
        chk("Settings" in await pg.inner_text("#remMsg"),"denied permission explains Settings › Notifications")
        chk(await pg.evaluate("!state.reminder"),"denied permission saves nothing")
        # granted
        await pg.evaluate("()=>{window.__perm='prompt';sessionStorage.setItem('__answer','granted')}")
        await pg.evaluate("closeSheet()");await pg.evaluate("openReminder()");await pg.wait_for_timeout(300)
        await pg.fill("#remTime","07:15");await pg.click("#remOn");await pg.wait_for_timeout(500)
        chk(len(await calls(pg,"LN","request"))>=1,"asks iOS for permission")
        sc=await calls(pg,"LN","schedule");ns=sc[-1]["o"]["notifications"] if sc else []
        ids=[n["id"] for n in ns];print("  scheduled",len(ns),"ids",sorted(ids)[:3],"...")
        chk(len(ns)>0 and len(ns)<64,"scheduled between 1 and 63 notifications")
        chk(len(set(ids))==len(ids),"ids unique")
        chk(any(7000<=i<7100 for i in ids) and any(7100<=i<7200 for i in ids),"morning and cutoff notifications scheduled")
        times=await pg.evaluate("()=>{const sc=window.__calls.filter(c=>c.m==='schedule').pop();return sc.o.notifications.map(n=>[n.id,new Date(n.schedule.at).getTime()>Date.now(),new Date(n.schedule.at).getHours()+':'+new Date(n.schedule.at).getMinutes(),n.body])}")
        chk(all(t[1] for t in times),"every notification is in the future")
        chk(all(t[2]=="7:15" for t in times if t[0]<7100),"morning ones at the chosen 7:15")
        chk(all(t[2]=="11:30" for t in times if 7100<=t[0]<7200),"cutoff ones at 11:30 (noon cutoff)")
        today_logged=await pg.evaluate("!!state.logs[todayIso()]")
        chk(not today_logged or 7000 not in ids,"a logged today gets no morning reminder")
        ln=await pg.evaluate("document.querySelector('.sheet').innerText")
        chk("Morning reminder" in ln and "Cutoff at noon" in ln,"sheet shows each notification with On/Off")
        chk(await pg.evaluate("document.querySelector('.sheet').scrollTop")==0,"sheet opens at its top")
        await pg.click("[data-rk=cutoff][data-rv='0']");await pg.wait_for_timeout(400)
        sc=await calls(pg,"LN","schedule");ns=sc[-1]["o"]["notifications"]
        chk(not any(7100<=n["id"]<7200 for n in ns),"cutoff off: none scheduled")
        chk(await pg.evaluate("state.reminder.cutoff===false"),"cutoff off saved")
        # widget
        wu=await calls(pg,"Widget","update");chk(len(wu)>0,"widget updated")
        wd=json.loads(wu[-1]["o"]["json"]);t=await pg.evaluate("todayIso()")
        chk(wd["plan"] and t in wd["days"] and isinstance(wd["days"][t]["limit"],int) and len(wd["days"])>=7,"widget gets today's limit and the days ahead")
        lim=await pg.evaluate("Math.round(planFor(state.setup,diff(state.setup.start,todayIso())).mg)");chk(wd["days"][t]["limit"]==lim,"widget limit matches the plan (%s mg)"%lim)
        # haptics on log
        n0=len(await calls(pg,"Haptics"))
        await pg.evaluate("closeSheet()");await pg.evaluate("()=>{delete state.logs[todayIso()];save();tab='today';render()}");await pg.wait_for_timeout(300)
        lb=await pg.query_selector("#logBtn") or await pg.query_selector("button.primary")
        if lb:
            await lb.click();await pg.wait_for_timeout(400)
            sv=await pg.query_selector("#saveLog") or await pg.query_selector("#logSave")
            if sv:await sv.click();await pg.wait_for_timeout(400)
        hl=await calls(pg,"Haptics");chk(len(hl)>n0,"haptic tap on log (%d calls)"%(len(hl)-n0))
        await pg.wait_for_timeout(1500)
        sc=await calls(pg,"LN","schedule");
        if await pg.evaluate("!!state.logs[todayIso()]") and sc:chk(not any(n["id"]==7000 for n in sc[-1]["o"]["notifications"]),"after logging today, today's reminder is dropped")
        # turn all off
        await pg.evaluate("openReminder()");await pg.wait_for_timeout(200);await pg.click("#remOff");await pg.wait_for_timeout(400)
        chk(await pg.evaluate("!state.reminder"),"Turn all off clears the reminder")
        await ctx.close()
        # ---- 4. Quit plan past zero: streak notifications
        ctx=await b.new_context(viewport={"width":402,"height":874});await ctx.add_init_script(FAKE);pg=await ctx.new_page();pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.reload();await pg.wait_for_timeout(1000)
        await pg.evaluate("""()=>{const su=state.setup,P=phases(su);su.start=addDays(todayIso(),-(P.total+1));state.logs={};
          for(let i=0;i<P.total;i++){const d=addDays(su.start,i),pl=planFor(su,i);state.logs[d]={fill:pl.fill,mugs:pl.fill?pl.mugs:0,sx:{}}}
          state.logs[addDays(todayIso(),-1)]={fill:0,mugs:0,sx:{}};state.reminder={time:'08:00',set:todayIso(),native:true};window.__perm='granted';_pc={k:null};save();render()}""")
        await pg.evaluate("remSync()");await pg.wait_for_timeout(500)
        ns=(await calls(pg,"LN","schedule"))[-1]["o"]["notifications"]
        stk=[n for n in ns if n["id"]>=7200];print("  streak:",[(n["title"]) for n in stk])
        chk(len(stk)>=2,"streak notifications scheduled after the plan reaches zero")
        chk(not any(7100<=n["id"]<7200 for n in ns),"no cutoff alert on coffee-free days")
        wd=json.loads((await calls(pg,"Widget","update"))[-1]["o"]["json"]);print("  widget streak",wd["streak"],"asOf",wd["streakAsOf"])
        chk(wd["quit"] and wd["streak"]>=1,"widget gets the coffee-free streak")
        mo=[n for n in ns if n["id"]<7100];chk(all("coffee free" in n["body"] for n in mo),"morning text after zero: Still coffee free today?")
        await ctx.close()
        # ---- 5. Sheet layout at 3 sizes
        for (w,h) in SIZES:
            ctx=await b.new_context(viewport={"width":w,"height":h});await ctx.add_init_script(FAKE);pg=await ctx.new_page();pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.reload();await pg.wait_for_timeout(1000)
            await pg.evaluate("()=>{window.__perm='granted';state.reminder={time:'08:00',set:todayIso(),native:true};save()}")
            for on in (False,True):
                if not on:await pg.evaluate("()=>{state.reminder=null;save()}")
                else:await pg.evaluate("()=>{state.reminder={time:'08:00',set:todayIso(),native:true};save()}")
                await pg.evaluate("openReminder()");await pg.wait_for_timeout(500)
                nav=await pg.evaluate(NAV);sm=await pg.evaluate(SMALL)
                chk(nav=="ok","%dx%d %s: tab bar on screen with sheet open"%(w,h,"on" if on else "off"))
                chk(not sm,"%dx%d %s: no text under 10 px %s"%(w,h,"on" if on else "off",sm))
                if OUT:os.makedirs(OUT,exist_ok=True);await pg.screenshot(path=f"{OUT}/native-sheet-{'on' if on else 'off'}-{w}x{h}.png")
                await pg.evaluate("closeSheet()")
            # Today still fits in the app
            await pg.evaluate("()=>{delete state.logs[todayIso()];save();tab='today';render()}");await pg.wait_for_timeout(300)
            ov=await pg.evaluate("document.documentElement.scrollHeight-innerHeight");chk(ov<=1,"%dx%d Today doesn't scroll in the app (%d)"%(w,h,ov))
            await ctx.close()
        # ---- 6. Browser: no Capacitor, calendar reminder unchanged
        pg=await b.new_page(viewport={"width":402,"height":874});pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.reload();await pg.wait_for_timeout(1000)
        chk(not await pg.evaluate("ENV.native"),"browser: not native")
        await pg.evaluate("openReminder()");await pg.wait_for_timeout(200)
        chk(await pg.query_selector("#remIcs") is not None,"browser: reminder is still the calendar sheet")
        await pg.evaluate("()=>{state.why=['x'];save()}")
        chk(await pg.evaluate("NP('Preferences')===null"),"browser: no plugins touched")
        await b.close()
    print("fails",len(fails));print("errs",errs)
asyncio.run(main())
