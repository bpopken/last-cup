# Log (Today before logging) fits with no scrolling, the tab bar is never hidden or covered, and no text is drawn under 10 px.
# Part 1: Today in every state (units, break-glass day, check-in due or not, a past day) at the three phone sizes and 375 x 553.
# Part 2: every button on every tab, every menu row, the urge surf, reaction check, fridge chart, edit plan,
#         intro replay and the days before a plan starts: the tab bar must be on screen, on top, and tappable.
# Part 3: tapping a tab while something is open closes it and goes to that tab.
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
SIZES=[(402,874),(375,667),(440,956)]
PREP="""(v)=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;s.surfIntro=true;const t=new Date(),p=n=>String(n).padStart(2,'0');const T=t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate());delete s.logs[T];
 if(v.unit)s.unit=v.unit; if(v.bg){s.bg={};s.bg[T]={n:'Black tea, small',mg:47}} if(v.checked)s.checkins={0:{title:'x',applied:true}};
 if(v.future){const f=new Date();f.setDate(f.getDate()+2);s.setup.start=f.getFullYear()+'-'+p(f.getMonth()+1)+'-'+p(f.getDate());s.logs={}}
 localStorage.setItem('lastcup.v1',JSON.stringify(s))}"""
# The tab bar is there, inside the screen, and each tab is the top element at its centre (nothing covers it).
NAV="""()=>{const n=document.querySelector('.tabbar');if(!n)return 'missing';const bad=[...n.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();if(r.height<44||r.bottom>innerHeight+1||r.top<0)return true;const e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !b.contains(e)});return bad.length?'covered '+bad.map(b=>b.dataset.tab).join(','):'ok'}"""
# Smallest text on screen, in CSS px. SVG text is scaled by its drawing.
SMALL="""()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.data.trim())continue;const el=n.parentElement;if(!el||el.closest('#launch,#fridgePage,.sr'))continue;const cs=getComputedStyle(el);if(cs.visibility==='hidden'||cs.display==='none')continue;const r=el.getBoundingClientRect();if(!r.width||!r.height)continue;let hid=false;for(let a=el;a;a=a.parentElement){const c=getComputedStyle(a);if(c.display==='none'||c.opacity==='0'){hid=true;break}}if(hid)continue;let px=parseFloat(cs.fontSize);if(el instanceof SVGElement&&el.getScreenCTM){const m=el.getScreenCTM();if(m)px*=Math.hypot(m.a,m.b)}if(px<9.95)out.push(px.toFixed(1)+'px:'+n.data.trim().slice(0,24))}return [...new Set(out)].slice(0,6)}"""
async def fresh(b,vw,vh,v={}):
    pg=await b.new_page(viewport={"width":vw,"height":vh})
    await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.evaluate(PREP,v)
    await pg.reload();await pg.wait_for_timeout(1500)
    return pg
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[];fails=[]
        def chk(ok,msg):
            if not ok:fails.append(msg)
        # Part 1: Log fits, also on a small iPhone with Safari's bars showing (375 x 553)
        for vw,vh in SIZES+[(375,553)]:
            for name,v in [("pct",{}),("oz",{"unit":"oz"}),("ml",{"unit":"ml"}),("cups",{"unit":"cup"}),("break-glass",{"bg":1}),("no check-in",{"checked":1}),("past day",{"past":1})]:
                pg=await fresh(b,vw,vh,v);pg.on("pageerror",lambda e:errs.append(str(e)))
                if v.get("past"):await pg.click("#prev");await pg.wait_for_timeout(200)
                r=await pg.evaluate("""()=>{const nav=document.querySelector('.tabbar').getBoundingClientRect(),lb=$('#logBtn').getBoundingClientRect(),m=$('#mug').getBoundingClientRect();return {ov:document.documentElement.scrollHeight-innerHeight,gap:Math.round(nav.top-lb.bottom),mug:Math.round(m.height)}}""")
                sm=await pg.evaluate(SMALL)
                print(vw,vh,f"log {name}: scroll {r['ov']}px, Log button {r['gap']}px above tabs, mug {r['mug']}px, small text {sm}")
                chk(r["ov"]<=0 and r["gap"]>=0 and not sm,f"{vw} log {name} {r} {sm}")
                await pg.close()
        # Part 2: nav on every screen
        for vw,vh in SIZES:
            pg=await fresh(b,vw,vh);pg.on("pageerror",lambda e:errs.append(str(e)))
            seen=0;small=set()
            async def look(label):
                nonlocal seen;seen+=1
                s=await pg.evaluate(NAV);sm=await pg.evaluate(SMALL)
                for x in sm:small.add(label+" > "+x)
                chk(s=="ok",f"{vw} {label}: nav {s}")
            for t in ["today","progress","help","learn"]:
                await pg.evaluate(f"closeOverlays();tab='{t}';editToday=false;render()");await pg.wait_for_timeout(150)
                await look(t)
                ids=await pg.evaluate("""()=>[...document.querySelectorAll('#app button, #app a[href^="#"], #app [role=button]')].filter(b=>!b.closest('.tabbar')&&b.offsetParent).map((b,i)=>i)""")
                for i in ids:
                    await pg.evaluate(f"closeOverlays();tab='{t}';editToday=false;setupDraft=null;render()");await pg.wait_for_timeout(120)
                    lab=await pg.evaluate(f"""()=>{{const b=[...document.querySelectorAll('#app button, #app a[href^="#"], #app [role=button]')].filter(b=>!b.closest('.tabbar')&&b.offsetParent)[{i}];if(!b)return null;const l=(b.getAttribute('aria-label')||b.textContent||'').trim().slice(0,28);if(/reset|start over/i.test(l))return null;b.click();return l}}""")
                    if lab is None:continue
                    await pg.wait_for_timeout(350);await look(f"{t} > {lab}")
            # every menu row
            await pg.evaluate("closeOverlays();tab='today';render()")
            rows=await pg.evaluate("openMenu(),[...document.querySelectorAll('#sheet [data-m]')].map(b=>b.dataset.m)")
            for m in rows:
                if m in("reset","backup"):continue
                await pg.evaluate(f"closeOverlays();setupDraft=null;tab='today';render();openMenu();document.querySelector('#sheet [data-m={m}]').click()");await pg.wait_for_timeout(400)
                await look(f"menu > {m}")
            # takeovers mid-flow
            await pg.evaluate("closeOverlays();render();openSurf()");await pg.wait_for_timeout(300);await look("urge surf start")
            await pg.evaluate("closeOverlays();openRT();$('#rtGo').click()");await pg.wait_for_timeout(2500);await look("reaction check running")
            await pg.evaluate("closeOverlays();openFridge()");await pg.wait_for_timeout(300);await look("fridge chart")
            await pg.evaluate("closeOverlays();setupDraft={...state.setup};render()");await pg.wait_for_timeout(200);await look("edit plan")
            # Part 3: tapping a tab closes what's open
            for opener,label in [("openMenu()","menu"),("openSurf()","urge surf"),("openRT();$('#rtGo').click()","reaction check"),("openFridge()","fridge chart"),("setupDraft={...state.setup};render()","edit plan")]:
                await pg.evaluate(f"closeOverlays();setupDraft=null;tab='today';render();{opener}");await pg.wait_for_timeout(400)
                await pg.click(".tabbar [data-tab=progress]");await pg.wait_for_timeout(300)
                st=await pg.evaluate("""()=>({tab,sheet:$('#sheet').classList.contains('open'),surf:!!($('#surfx')&&$('#surfx').classList.contains('open')),rt:!!($('#rtx')&&$('#rtx').classList.contains('open')),fridge:$('#fridge').classList.contains('open'),setup:!!setupDraft})""")
                ok=st["tab"]=="progress" and not any(st[k] for k in ["sheet","surf","rt","fridge","setup"])
                print(vw,f"tap Progress from {label}:","closed and switched" if ok else st);chk(ok,f"{vw} tab from {label} {st}")
            # intro replay keeps the tab bar, and every intro step still fits above it
            await pg.evaluate("closeOverlays();tab='today';render();openMenu();document.querySelector('#sheet [data-m=intro]').click()");await pg.wait_for_timeout(300)
            nfit=[]
            for st in range(0,await pg.evaluate('OB_STEPS')):
                ok=await pg.evaluate(f"(()=>{{if(!ob.preview)return null;ob.installSeen=true;ob.step={st};try{{renderOnboarding()}}catch(e){{return null}}const b=document.querySelector('.ob-body');return b?b.scrollHeight<=b.clientHeight+1:true}})()")
                if ok is None:break
                await pg.wait_for_timeout(120);await look(f"intro step {st}")
                if not ok:nfit.append(st)
                if await pg.evaluate("!document.querySelector('.ob')"):break
            print(vw,"intro replay steps that need scrolling:",nfit);chk(not nfit,f"{vw} intro steps scroll {nfit}")
            print(vw,f"nav checked on {seen} screens; text under 10 px: {sorted(small) or 'none'}");chk(not small,f"{vw} small text")
            await pg.close()
            # before day 1: every tab
            pg=await fresh(b,vw,vh,{"future":1});pg.on("pageerror",lambda e:errs.append(str(e)))
            for t in ["today","progress","help","learn"]:
                await pg.evaluate(f"tab='{t}';render()");await pg.wait_for_timeout(200)
                s=await pg.evaluate(NAV);print(vw,f"before day 1, {t}: nav {s}");chk(s=="ok",f"{vw} pre {t} {s}")
            await pg.close()
        print("fails",fails)
        print("errs",errs)
if __name__=="__main__":asyncio.run(main())
