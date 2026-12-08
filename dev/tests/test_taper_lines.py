# Progress chart and weekly check-in: original plan, latest plan and logged caffeine, with direct labels.
# Usage: python test_taper_lines.py [out_dir]
import asyncio,os,sys
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
OUT=sys.argv[1] if len(sys.argv)>1 else None
from playwright.async_api import async_playwright
ONB="()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;localStorage.setItem('lastcup.v1',JSON.stringify(s))}"
# label boxes inside one chart: none may overlap, none may leave the svg, none under 10 px on screen
LAB="""(sel)=>{const svg=document.querySelector(sel+' svg'),sr=svg.getBoundingClientRect();
 const t=[...svg.querySelectorAll('text')].filter(e=>['Original plan','Latest plan','Plan','You'].includes(e.textContent));
 const r=t.map(e=>{const b=e.getBoundingClientRect();return{n:e.textContent,l:b.left,r:b.right,t:b.top,b:b.bottom,px:parseFloat(e.getAttribute('font-size'))*sr.width/svg.viewBox.baseVal.width}});
 const hit=[];for(let i=0;i<r.length;i++)for(let j=i+1;j<r.length;j++){const a=r[i],c=r[j];if(a.l<c.r&&c.l<a.r&&a.t<c.b&&c.t<a.b)hit.push(a.n+'/'+c.n)}
 const bx=svg.parentElement.getBoundingClientRect(),vl=Math.max(sr.left,bx.left),vr=Math.min(sr.right,bx.right);const out=r.filter(a=>a.n!=='You'&&(a.l<vl-1||a.r>vr+1)).map(a=>a.n),small=r.filter(a=>a.px<10).map(a=>a.n+':'+a.px.toFixed(1));
 const ph=[...svg.querySelectorAll('text[letter-spacing]')].map(e=>e.getBoundingClientRect());for(let i=1;i<ph.length;i++)if(ph[i].left<ph[i-1].right)hit.push('week labels '+i);
 return{names:r.map(a=>a.n),hit,out,small,orig:!!svg.querySelector('.origln'),plan:!!svg.querySelector('.planln'),you:!!svg.querySelector('.youln')}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[];ok=True
        for vw,vh in [(402,874),(375,667),(440,956)]:
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.evaluate(SEED,"mid");await pg.evaluate(ONB);await pg.reload();await pg.wait_for_timeout(700)
            # 1. old save with no stored original and no changes: one plan line, labelled "Plan", original backfilled
            await pg.evaluate("tab='progress';render()");await pg.wait_for_timeout(200)
            r=await pg.evaluate(LAB,"#chartbox");bf=await pg.evaluate("!!(state.orig&&state.orig.backfill&&state.orig.setup.fill===90)")
            c1=r["names"]==["Plan","You"] and not r["orig"] and bf and not await pg.evaluate("!!document.querySelector('.legend')")
            print(vw,"no changes: single Plan line, original backfilled, no legend:",c1,r["names"])
            # 2. weekly check-in shows the chart with week 1 shaded
            await pg.evaluate("openCheckin(0)");await pg.wait_for_timeout(400)
            r=await pg.evaluate(LAB,"#ciChart");sh=await pg.evaluate("!!document.querySelector('#ciChart svg rect[fill=\"#f0f0ec\"]')")
            w=await pg.evaluate("(()=>{const s=document.querySelector('#ciChart svg').getBoundingClientRect(),c=document.querySelector('#sheet').getBoundingClientRect();return s.right<=c.right+1&&s.left>=c.left-1})()")
            c2=r["plan"] and r["you"] and sh and w and not r["hit"] and not r["out"] and not r["small"]
            print(vw,"check-in chart: plan+you lines, week shaded, fits sheet, labels clear:",c2,r)
            if OUT:await pg.screenshot(path=f"{OUT}/checkin-before-{vw}.png")
            # 3. apply the recommendation: now the plan changed, so three series show
            await pg.click("[data-opt='0']");await pg.wait_for_timeout(400)
            await pg.evaluate("tab='progress';render();document.querySelector('#chartbox').scrollIntoView({block:'center'})");await pg.wait_for_timeout(300)
            r=await pg.evaluate(LAB,"#chartbox")
            c3=r["orig"] and r["plan"] and r["you"] and set(r["names"])=={"Original plan","Latest plan","You"} and not r["hit"] and not r["out"] and not r["small"]
            print(vw,"after check-in, Progress: original, latest and you, labels clear:",c3,r)
            if OUT:await pg.screenshot(path=f"{OUT}/progress-{vw}.png")
            th=await pg.evaluate("[...document.querySelectorAll('#tbl th')].map(e=>e.textContent).join(',')")
            c4=th=="Date,Original,Latest,Logged";print(vw,"table columns:",c4,th)
            # tooltip mentions the original where the lines differ
            bx=await pg.evaluate("(()=>{const r=document.querySelector('#chartbox svg').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
            await pg.evaluate("document.querySelector('#chartbox').scrollLeft=0")
            tips=[]
            for f in [0.25,0.4,0.55]:
                await pg.mouse.click(bx[0]+min(bx[2],vw-bx[0])*f,bx[1]+bx[3]*0.4);await pg.wait_for_timeout(50);tips.append(await pg.evaluate("$('#tip').textContent"))
            c5=any("Original" in t for t in tips);print(vw,"tooltip shows original:",c5)
            # 4. next week's check-in shows all three in the sheet
            await pg.evaluate("openCheckin(1)");await pg.wait_for_timeout(400)
            r=await pg.evaluate(LAB,"#ciChart");c6=r["orig"] and "Original plan" in r["names"] and "Latest plan" in r["names"] and not r["hit"] and not r["out"] and not r["small"]
            print(vw,"check-in chart after a change: three series, labels clear:",c6,r)
            if OUT:await pg.screenshot(path=f"{OUT}/checkin-after-{vw}.png")
            # 5. stored original survives reload and Edit plan resets it
            await pg.reload();await pg.wait_for_timeout(500)
            keep=await pg.evaluate("state.orig.setup.fill===90&&state.adj.length>0")
            await pg.evaluate("snapOrig()");same=await pg.evaluate("JSON.stringify(state.orig.setup)===JSON.stringify(state.setup)")
            c7=keep and same;print(vw,"original kept on reload, new plan snapshots it:",c7)
            ok=ok and c1 and c2 and c3 and c4 and c5 and c6 and c7
            await pg.close()
        print("ALL",ok);print("errs",errs);await b.close()
asyncio.run(main())
