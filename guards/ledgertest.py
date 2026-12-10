# -*- coding: utf-8 -*-
"""الدفتر: أتنسحب خطةُ سبتمبر على يناير؟

جُهّزت الخطة في سبتمبر، والدفترُ يعرض السنة كلَّها. فالسؤال بسيط:
ماذا يكتب في الشهور التي سبقت وضعَ الخطة؟

  المطلوب: لا شيء — فالدفتر يقول ما كان لا ما صار يُخطَّط له.
  ومن سبتمبر فما بعد: الخطةُ كما وُضعت.

ويُقاس صفَّ بندٍ واحد عبر اثني عشر شهراً، فيُقرأ الفرقُ بالعين.
"""
import io
import os
import re
import json
import time
import subprocess
import _sar  # رمز الريال داخل المبالغ يُنزع من خرج المتصفّح قبل القراءة

CH = os.environ.get("MASROUF_CHROME", '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'http://127.0.0.1:8825'
SRC = os.environ.get('LG_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW,
           'income': {'salary': 14000, 'extra': 0}})
for c in st['cats']:
    c['p'] = 400
    c['at'] = NOW
# شهرٌ واحدٌ فيه عمل: سبتمبر
st['months'] = {'2026-09': {'items': [
    {'id': 'a1', 'c': st['cats'][0]['k'], 'a': 120, 't': '', 'd': '2026-09-02',
     'at': NOW}], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1400px;height:1000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  function tab(k){ var t=d.querySelector('[data-tab="'+k+'"]'); if(t){ t.click(); return true; } return false; }
  var S=[
    function(){ L.push("تبويب السنة:"+tab("year")); },
    function(){
      /* الدفتر: جدولٌ فيه صفٌّ لكل بند واثنا عشر عموداً */
      var rows=[].slice.call(d.querySelectorAll("table tr, .ldg tr, .ytab .row"));
      L.push("صفوف:"+rows.length);
      var txt=(d.getElementById("root").textContent||"").replace(/\\s+/g," ");
      L.push("فيه «الدفتر»:"+/الدفتر/.test(txt));
      /* أوّل صفٍّ يحمل رقماً: تُقرأ خلاياه */
      var best=null;
      rows.forEach(function(r){
        var t=(r.textContent||"").replace(/\\s+/g," ");
        if(!best && /بنزين|بقالة/.test(t)) best=r;
      });
      if(best){
        var cells=[].slice.call(best.children).map(function(c){
          return (c.textContent||"").replace(/\\s+/g,"").slice(0,7); });
        L.push("الصف: "+cells.join(" | "));
      } else L.push("لم يُوجد صفُّ بند");
      document.title="G:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1600); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_lg.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=50000',
     '--user-data-dir=' + os.path.abspath('_lg_%d' % int(time.time())),
     '--window-size=1500,1100', '--dump-dom', BASE + '/_lg.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
m = re.search(r'<title>G:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_lg.html'))
except OSError:
    pass
print('المصدر: ' + SRC)
if m:
    for x in json.loads(m.group(1)):
        print('  ' + str(x))
else:
    print('  لا عنوان :: ' + r.stdout[-220:])
