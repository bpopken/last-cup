# Seeds realistic plan + logs into localStorage. The growth nudges and milestone backfill are switched off
# (snoozed, msInit) so older tests see the nudge order they were written for; test_growth.py covers them. Use: await page.evaluate(SEED, "easy"|"mid"|"hard")
SEED="""(mode)=>{
  const pad=n=>String(n).padStart(2,'0');const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
  const s=new Date();s.setDate(s.getDate()-8);
  const logs={};const sev=mode==='hard'?[0,1,2,3,2,1,1]:mode==='easy'?[0,0,1,0,1,0,0]:[0,2,3,3,2,1,1];
  for(let i=0;i<8;i++){const d=new Date(s);d.setDate(d.getDate()+i);const f=Math.round((90-90/35*(i+1))/5)*5;logs[iso(d)]={fill:mode==='over'?90:f,mugs:2,sx:{head:sev[i%7],focus:Math.max(0,sev[i%7]-1),mood:1,tired:sev[i%7]}}}
  localStorage.setItem('lastcup.v1',JSON.stringify({setup:{mugOz:12,fill:90,mugs:2,mg8:95,start:iso(s)},logs,msInit:true,nudge:{rem:'2099-12-31',inst:'2099-12-31',sens:'2099-12-31',why:'2099-12-31',bk:'2099-12-31'}}));}"""
