# Progress > Headaches chart: the caffeine line, its dots and its start/end values never touch the
# CAFFEINE / HEADACHE labels or each other, stay inside the chart, and no text is under 10 px.
# Runs 7 data shapes (falling, rising, a late drop, zigzag, flat low, a gap, the shared seed) at 3 sizes.
# Usage: python test_head_chart.py [out_dir]
import asyncio,os,sys,json
sys.path.insert(0,os.path.dirname(__file__))
from seed import SEED
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
OUT=sys.argv[1] if len(sys.argv)>1 else None
from playwright.async_api import async_playwright
# fill % for the last 14 days (None = no log), mugs a day (16 oz mug, 95 mg per 8 oz)
SC={"seed-mid":None,
 "high-start":([90,85,80,75,70,65,60,55,50,45,40,35,30,25],2),
 "drop-end":([60]*12+[90,10],2),
 "rise-end":([60,55,50,45,40,35,30,25,20,15,10,10,5,90],2),
 "zigzag":([90,10]*7,3),
 "low-flat":([10]*14,1),
 "big-gap":([None]*10+[90,80,70,5],3)}
SEEDJS="""([fills,mugs])=>{const pad=n=>String(n).padStart(2,'0');const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
 const s=new Date();s.setDate(s.getDate()-13);const logs={};const hs=[0,1,2,3,2,1,0,1,3,2,0,1,2,1];const ks=['fuzzy','throb','eyes'];
 fills.forEach((f,i)=>{if(f==null)return;const d=new Date(s);d.setDate(s.getDate()+i);logs[iso(d)]={fill:f,mugs,sx:{head:hs[i],focus:1,mood:1,tired:1},hk:hs[i]?ks[i%3]:undefined}});
 localStorage.setItem('lastcup.v1',JSON.stringify({setup:{mugOz:16,fill:90,mugs,mg8:95,start:iso(s)},logs,onboarded:true}))}"""
CHK="""()=>{const svg=document.querySelector('svg.hkch');if(!svg)return{none:true};
 const k=svg.getBoundingClientRect().width/svg.viewBox.baseVal.width,vb=svg.viewBox.baseVal;
 const T=[...svg.querySelectorAll('text')].map(e=>{const b=e.getBBox();return{n:e.textContent,x0:b.x,x1:b.x+b.width,y0:b.y,y1:b.y+b.height,px:parseFloat(getComputedStyle(e).fontSize)*k}});
 const pl=svg.querySelector('polyline'),P=pl?pl.getAttribute('points').trim().split(/\\s+/).map(s=>s.split(',').map(Number)):[];
 const dots=[...svg.querySelectorAll(':scope>circle')].map(c=>[+c.getAttribute('cx'),+c.getAttribute('cy'),+c.getAttribute('r')]);
 const hits=[],pad=1,inBox=(x,y,t)=>x>t.x0-pad&&x<t.x1+pad&&y>t.y0-pad&&y<t.y1+pad;
 T.forEach(t=>{for(let i=1;i<P.length;i++){const[a,b]=P[i-1],[c,d]=P[i];for(let s=0;s<=40;s++)if(inBox(a+(c-a)*s/40,b+(d-b)*s/40,t)){hits.push('line/'+t.n);return}}
  dots.forEach(([x,y,r])=>{if(x+r>t.x0-pad&&x-r<t.x1+pad&&y+r>t.y0-pad&&y-r<t.y1+pad)hits.push('dot/'+t.n)})});
 for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i],c=T[j];if(a.x0<c.x1&&c.x0<a.x1&&a.y0<c.y1&&c.y0<a.y1)hits.push(a.n+'/'+c.n)}
 return{hits:[...new Set(hits)],out:T.filter(t=>t.x0<-1||t.x1>vb.width+1||t.y0<-1||t.y1>vb.height+1).map(t=>t.n),
  small:T.filter(t=>t.px<10).map(t=>t.n+':'+t.px.toFixed(1)),vals:svg.querySelectorAll('.hkv').length}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[];ok=True
        for vw,vh in [(402,874),(375,667),(440,956)]:
            for name,sc in SC.items():
                pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
                await pg.goto(U)
                if sc is None:
                    await pg.evaluate(SEED,"mid");await pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('lastcup.v1'));s.onboarded=true;localStorage.setItem('lastcup.v1',JSON.stringify(s))}")
                else: await pg.evaluate(SEEDJS,list(sc))
                await pg.reload();await pg.wait_for_timeout(500);await pg.evaluate("tab='progress';render()");await pg.wait_for_timeout(250)
                r=await pg.evaluate(CHK);c=not r.get("none") and not r["hits"] and not r["out"] and not r["small"] and r["vals"]==2
                ok&=c;print(vw,name,"line and labels clear, 2 values, >=10 px:",c,json.dumps(r))
                if OUT:
                    await pg.evaluate("document.querySelector('.hkstat').scrollIntoView({block:'start'})");await pg.wait_for_timeout(1400)
                    bx=await pg.evaluate("(()=>{const r=document.querySelector('svg.hkch').getBoundingClientRect();return [r.top,r.height]})()")
                    await pg.screenshot(path=f"{OUT}/head-chart-{name}-{vw}.png",clip={"x":0,"y":max(0,bx[0]-90),"width":vw,"height":bx[1]+100})
                await pg.close()
        print("ALL OK" if ok else "FAIL");print("errs",errs)
asyncio.run(main())
