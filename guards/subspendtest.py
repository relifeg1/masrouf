# -*- coding: utf-8 -*-
"""صرفُ الفرع: أيُكتب بالرقم وبزرّ الصحّ معاً؟

بندٌ فيه فرعان: أبل بـ12 وكلاودي بـ90.

  ضغطُ الصحّ على أبل      → صُرف 12 · باقٍ 0 · عمليةٌ واحدة s1:12
  وكتابةُ 35 في كلاودي     → صُرف 35 · باقٍ 55 · عمليةٌ s2:35

والطريقان يكتبان في العملية نفسها لا في عمليتين — فلا يُحسب المبلغ
مرّتين، ولا يبقى أثرٌ لرقمٍ رُجع عنه.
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
SRC = os.environ.get('SS_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
c0 = st['cats'][0]
c0['hidden'] = False
c0['n'] = 'اشتراكات'
c0['p'] = 112
c0['subs'] = [{'id': 's1', 'n': 'أبل', 'p': 12, 't': 'fix'},
              {'id': 's2', 'n': 'كلاودي', 'p': 90, 't': 'var'}]
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:950px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, i=0, L=[];
  function rows(){ return [].slice.call(d.querySelectorAll(".qtab.qsub")); }
  function ensureOpen(){ if(!rows().length){ var x=d.querySelector("[data-qsub]"); if(x) x.click(); } }
  function items(){
    var s2={}; try{ s2=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
    var out=[]; for(var mk in (s2.months||{})) (s2.months[mk].items||[]).forEach(function(it){
      out.push((it.s||"-")+":"+it.a); });
    return out.sort().join(" · ");
  }
  function snap(tag){
    var out=[];
    rows().forEach(function(r){
      var nm=(r.querySelector(".qt b")||{textContent:""}).textContent.trim();
      var ins=[].slice.call(r.querySelectorAll("input"));
      var lf=(r.querySelector(".qv")||{textContent:""}).textContent.trim();
      out.push(nm+" صُرف="+(ins[1]?(ins[1].value||"0"):"-")+" باقٍ="+lf);
    });
    L.push(tag+": "+out.join(" | "));
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="spend"]'); if(t) t.click(); },
    function(){ var b=d.querySelector('[data-smode="quick"]'); if(b) b.click(); },
    function(){ ensureOpen(); },
    function(){ snap("قبل");
      var ok=rows()[0] && rows()[0].querySelector("[data-qfull]");
      L.push("زرّ الصحّ:"+!!ok); if(ok) ok.click();
    },
    function(){ ensureOpen(); },
    function(){ snap("بعد الصحّ");
      var r2=rows()[1], inp=r2 && [].slice.call(r2.querySelectorAll("input"))[1];
      if(inp){ inp.value="35"; inp.dispatchEvent(new w.Event("change",{bubbles:true})); }
    },
    function(){ ensureOpen(); },
    function(){ snap("بعد كتابة 35");
      L.push("العمليات: "+items());
      document.title="P:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1400); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_ss.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_ss_%d' % int(time.time())),
     '--window-size=1300,1000', '--dump-dom', BASE + '/_ss.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
m = re.search(r'<title>P:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_ss.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
L = json.loads(m.group(1))
for x in L:
    print('  ' + str(x))

j = '\n'.join(L)
bad = []
if not re.search(r'بعد الصحّ: أبل صُرف=12 باقٍ=0', j):
    bad.append('زرّ الصحّ لا يملأ خطة الفرع')
if not re.search(r'كلاودي صُرف=35 باقٍ=55', j):
    bad.append('حقل الصرف لا يقبل رقماً أقلّ')
if not re.search(r'العمليات: s1:12 · s2:35', j):
    bad.append('العمليات ليست واحدةً لكلّ فرع')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
