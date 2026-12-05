# Onboarding story cards: every step fits without scrolling, no clipped text, no 1-2 word last lines.
import asyncio,os
U="file://"+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..","index.html"))
CHROME=os.environ.get("CHROME","/usr/bin/google-chrome")
from playwright.async_api import async_playwright
ORPH="""()=>{const bad=[];document.querySelectorAll('.ob-body h1,.ob-body p,.ob-body .cite').forEach(el=>{const words=[];const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const re=/\\S+/g;let m;while(m=re.exec(n.data)){const r=document.createRange();r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);const q=r.getClientRects()[0];if(q)words.push(Math.round(q.top))}}
const tops=[...new Set(words)];if(tops.length<2)return;const last=Math.max(...tops);if(words.filter(t=>Math.abs(t-last)<4).length<3)bad.push(el.textContent.slice(-30))});return bad}"""
CLIP="""()=>{const out=[];document.querySelectorAll('.ob *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&(r.left<-1||r.right>innerWidth+1))out.push(e.tagName+':'+e.textContent.slice(0,20))});return out}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME);errs=[]
        for vw,vh in [(402,874),(375,667),(440,956)]:
            pg=await b.new_page(viewport={"width":vw,"height":vh});pg.on("pageerror",lambda e:errs.append(str(e)))
            await pg.goto(U);await pg.wait_for_timeout(1200)
            for st in range(0,7):
                await pg.evaluate(f"ob.installSeen=true;ob.step={st};renderOnboarding()");await pg.wait_for_timeout(300)
                fits=await pg.evaluate("(()=>{const b=document.querySelector('.ob-body');return b.scrollHeight<=b.clientHeight+1})()")
                print(vw,"step",st,"fits:",fits,"orphans:",await pg.evaluate(ORPH),"clipped:",await pg.evaluate(CLIP))
            await pg.close()
        print("errs",errs);await b.close()
if __name__=="__main__":asyncio.run(main())
