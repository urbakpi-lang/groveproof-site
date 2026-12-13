"""Uso: python3 -m http.server 8790 &  poi  python3 tests/contrast_check.py . — soglie WCAG AA (4,5:1; 3:1 testo grande).
   Controllo contrasto testo/sfondo su tutte le pagine, tema chiaro e scuro, larghezza telefono."""
import asyncio, glob, json, os, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1]; BASE = "http://127.0.0.1:8790/"
JS = r"""
() => {
 // mostra tutto ciò che si apre con un clic
 document.querySelectorAll('[hidden]').forEach(e=>{ if(e.closest('#roles')||e.classList.contains('res')) e.hidden=false });
 document.querySelectorAll('details').forEach(d=>d.open=true);
 function rgba(s){const m=s.match(/rgba?\(([^)]+)\)/); if(!m) return null; const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0],p[1],p[2],p.length>3?p[3]:1];}
 function lum(c){const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)}; return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2]);}
 function blend(top,bot){const a=top[3]; return [top[0]*a+bot[0]*(1-a),top[1]*a+bot[1]*(1-a),top[2]*a+bot[2]*(1-a),1];}
 function bg(el){let layers=[]; let hasImg=false; for(let e=el;e;e=e.parentElement){const cs=getComputedStyle(e); if(cs.backgroundImage&&cs.backgroundImage!=='none') hasImg=true; const c=rgba(cs.backgroundColor); if(c&&c[3]>0){layers.push(c); if(c[3]>=1) break;}}
   let b=[255,255,255,1]; const root=rgba(getComputedStyle(document.documentElement).backgroundColor); if(root&&root[3]>0) b=root;
   for(let i=layers.length-1;i>=0;i--) b=blend(layers[i],b); return [b,hasImg];}
 const out=[]; const seen=new Set();
 const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 while(walker.nextNode()){const n=walker.currentNode; const t=n.textContent.trim(); if(t.length<2) continue; const el=n.parentElement; if(!el||seen.has(el)) continue; seen.add(el);
   const cs=getComputedStyle(el); if(cs.visibility==='hidden'||cs.display==='none'||parseFloat(cs.opacity)===0) continue; const r=el.getBoundingClientRect(); if(r.width===0||r.height===0) continue;
   if(el.closest('script,style,noscript,svg')) continue;
   let fg=rgba(cs.color); if(!fg) continue; const [b,img]=bg(el); if(fg[3]<1) fg=blend(fg,b);
   const L1=lum(fg),L2=lum(b); const ratio=(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);
   const size=parseFloat(cs.fontSize), bold=parseInt(cs.fontWeight)>=700; const large=size>=24||(bold&&size>=18.66);
   const need=large?3:4.5;
   if(ratio<need){ let sel=el.tagName.toLowerCase()+(el.id?'#'+el.id:'')+(el.className&&typeof el.className==='string'?'.'+el.className.trim().split(/\s+/).join('.'):'');
     let p=el.parentElement; let path=sel; for(let i=0;i<3&&p&&p!==document.body;i++,p=p.parentElement){path=(p.tagName.toLowerCase()+(p.id?'#'+p.id:'')+(p.className&&typeof p.className==='string'&&p.className.trim()?'.'+p.className.trim().split(/\s+/)[0]:''))+' > '+path;}
     out.push({path, text:t.slice(0,50), ratio:Math.round(ratio*100)/100, need, img, fg:cs.color, bg:'rgb('+b.slice(0,3).map(Math.round).join(',')+')'});}
 }
 return out;
}"""
async def main():
    pages = sorted(p[len(ROOT)+1:] for p in glob.glob(ROOT+"/**/*.html", recursive=True) if "/node_modules/" not in p and "/tests/" not in p and "/tools/" not in p)
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for scheme in ("dark", "light"):
            ctx = await b.new_context(viewport={"width":390,"height":844}, color_scheme=scheme, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1 GPAudit", extra_http_headers={"X-GP-NoTrack":"1"})
            await ctx.route("**/*onrender.com/**", lambda r: r.abort())
            pg = await ctx.new_page()
            for path in pages:
                try:
                    await pg.goto(BASE+path, wait_until="load", timeout=20000); await pg.wait_for_timeout(250)
                    issues = await pg.evaluate(JS)
                except Exception as e:
                    issues=[{"path":"ERRORE","text":str(e)[:80],"ratio":0,"need":0}]
                if issues: res.setdefault(scheme,{})[path]=issues
            await ctx.close()
        await b.close()
    n = sum(len(d) for d in res.values()); print("contrast check:", n, "pagina/e con problemi")
    for scheme, d in res.items():
        print("==", scheme, len(d), "pagine con problemi")
        # raggruppa per selettore
        agg={}
        for page, iss in d.items():
            for i in iss:
                k=i["path"].split(" > ")[-1]+"  |fg "+str(i.get("fg"))+" bg "+str(i.get("bg"))
                agg.setdefault(k,[0,set(),i["text"],i["ratio"]]); agg[k][0]+=1; agg[k][1].add(page)
        for k,(n,ps,t,r) in sorted(agg.items(), key=lambda x:-x[1][0])[:60]:
            print(f"{n:4d} r={r} {k}  «{t}»  es. {sorted(ps)[0]} (+{len(ps)-1})")
asyncio.run(main())
