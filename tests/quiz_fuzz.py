"""Makes 7,500 quiz questions across random settings: every one must be fair (choices that sound different, a mistake you can hear,
dynamics inside the class's range). Run: python3 tests/quiz_fuzz.py"""
import os,sys,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); threading.Thread(target=srv.serve_forever,daemon=True).start()
JS=r"""()=>{ const bad={}, add=(k,x)=>{ (bad[k]=bad[k]||{n:0,ex:x}).n++; }; let count=0;
 const keys=["stacc","ten","acc","marc","lift","none"];
 for(let t=0;t<1500;t++){
  const p={}; keys.forEach(k=>p[k]=Math.random()<.45); S.pool=p;
  S.artOpt={rests:t%2<1,slurs:t%4<2,ties:t%8<4}; S.dynOpt={rests:t%2<1,slurs:t%4<2,ties:t%8<4};
  const lo=Math.floor(Math.random()*5), hi=Math.min(5,lo+1+Math.floor(Math.random()*5)); S.dynRange=[lo,hi];
  for(const [topic,type] of [["art","name"],["art","spot"],["art","which"],["dyn","spot"],["dyn","which"]]){
   Q.topic=topic;Q.type=type;Q.mode=t%2?"solo":"class"; count++; const ctx={topic,type,pool:keys.filter(k=>p[k]),range:[lo,hi]};
   try{ Quiz.newQuestion(); }catch(e){ add(topic+"/"+type+" crash: "+e.message,ctx); continue; }
   const q=Q.q;
   if(type==="name"&&!q.targets.length) add("name: nothing to answer",ctx);
   if(type==="which"){ if(q.options.length<3) add(topic+" which: only "+q.options.length+" option(s)",ctx);
     const k=q.options.map(v=>JSON.stringify(v.map(n=>[n.art,n.dyn,n.hp]))); if(new Set(k).size!==k.length) add(topic+" which: identical options",ctx); 
     const pl=q.options.map(v=>JSON.stringify(playPlan(v,topic).map(e=>[e.sound,e.decay,e.boost]).concat(topic==="dyn"?Array.from({length:17},(_,b)=>levelFn(v)(b/2).toFixed(2)):[]))); if(new Set(pl).size!==pl.length) add(topic+" which: two options SOUND identical",ctx); }
   if(type==="spot"){ if(JSON.stringify(q.played)===JSON.stringify(q.notes)) add(topic+" spot: nothing changed",ctx);
     const snd=v=>JSON.stringify(playPlan(v,topic).map(e=>[e.sound,e.decay,e.boost]).concat(topic==="dyn"?Array.from({length:17},(_,b)=>levelFn(v)(b/2).toFixed(2)):[])); if(snd(q.played)===snd(q.notes)) add(topic+" spot: mistake is inaudible",ctx); if(!q.wrong.length) add("spot: no right answer",ctx); }
   if(topic==="dyn"){ const w=dynWarnings(q.notes); if(w.length) add("dyn: contradictory marking "+w[0],ctx); q.notes.forEach(n=>{ if(n.dyn!==null&&(n.dyn<lo||n.dyn>hi)) add("dyn: marking outside class range",ctx); }); if(type==="which") q.options.forEach(v=>{ if(v.some(n=>n.dyn!==null&&(n.dyn<lo||n.dyn>hi))) add("dyn which: option outside class range",ctx); }); }
  } } return {count,bad}; }"""
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chromium'); p=b.new_page(); errs=[]; p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html'); p.wait_for_selector('#score svg'); r=p.evaluate(JS); print(r['count'],'questions'); 
    for k,v in r['bad'].items(): print(v['n'],k,json.dumps(v['ex']))
    print('page errors',errs[:3])
sys.exit(1 if r['bad'] or errs else 0)
