import asyncio, sys, time
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kd_launch import launch
from playwright.async_api import async_playwright
N=int(sys.argv[1]) if len(sys.argv)>1 else 20
NOISE=float(sys.argv[2]) if len(sys.argv)>2 else 0.03
MAPS=sys.argv[3].split(',') if len(sys.argv)>3 else ['kul','buz','kanyon','firtina']
SEEDK=int(sys.argv[4]) if len(sys.argv)>4 else 13
ELS=['fire','water','earth','air']
async def main():
    async with async_playwright() as p:
        b=await launch(p,["--no-sandbox"])
        pages=[]
        for k in range(6):
            pg=await b.new_page(viewport={"width":400,"height":300})
            await pg.goto("http://127.0.0.1:8765/game.html");await pg.wait_for_timeout(300)
            await pg.add_script_tag(content=open("sim_bot2.js").read());pages.append(pg)
        pairs=[(a,c) for a in ELS for c in ELS if a<c]
        t0=time.time();tot={e:[0,0] for e in ELS};turns=[];allstats={}
        for mp in MAPS:
            async def runpair(pg,a,c):
                out=await pg.evaluate(f"(()=>{{const r=[];for(let s=1;s<={N};s++)r.push(runMatch('{a}','{c}',s*{SEEDK}+101,{{noise:{NOISE},map:'{mp}'}}));return r}})()")
                return (a,c),out
            rs=await asyncio.gather(*[runpair(pages[i],a,c) for i,(a,c) in enumerate(pairs)])
            w={e:[0,0] for e in ELS};lines=[]
            for (a,c),out in rs:
                wa=sum(1 for o in out if o['winner']==0);wb=len(out)-wa
                w[a][0]+=wa;w[a][1]+=len(out);w[c][0]+=wb;w[c][1]+=len(out);tot[a][0]+=wa;tot[a][1]+=len(out);tot[c][0]+=wb;tot[c][1]+=len(out)
                turns+=[o['turns'] for o in out];lines.append(f"    {a:5} vs {c:5}: {wa/len(out)*100:3.0f}% / {wb/len(out)*100:3.0f}%")
                for o in out:
                    for k,v in o['stats']['react'].items(): allstats[mp+':'+k]=allstats.get(mp+':'+k,0)+v
            print(f"[{mp}] "+"  ".join(f"{e}:{w[e][0]/w[e][1]*100:.0f}%" for e in ELS))
            print("\n".join(lines))
        print(f"OVERALL N={N} noise={NOISE}: "+"  ".join(f"{e}:{tot[e][0]/tot[e][1]*100:.0f}%" for e in ELS), f" avg turns {sum(turns)/len(turns):.1f}  {time.time()-t0:.0f}s")
        if len(sys.argv)>5: print(sorted(allstats.items()))
        await b.close()
asyncio.run(main())
