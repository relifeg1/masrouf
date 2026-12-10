# -*- coding: utf-8 -*-
"""ترتيبُ «أين تُحفظ بياناتك»: أصار ثلاث بطاقاتٍ يقود بعضُها إلى بعض؟

يُقاس على ثلاث حالاتٍ يعيشها المستخدم فعلاً — لا على حالٍ واحدة:
  أ · جهازٌ وحده، لا مزامنة   → لا تظهر بطاقةُ التشخيص، ولا صفُّ الجلسة
  ب · درايفٌ سليمٌ يرفع        → صفُّ نسختك يقول «نجح»، ولا تشخيص
  ج · درايفٌ يفشل رفعُه        → تظهر بطاقةُ «إن تعذّر الدخول» وحدها

والمقصود ألّا يُعرض على أحدٍ ما لا يخصّه.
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
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

idx = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
blank = json.loads(PAT.search(idx).group(1))
NOW = int(time.time() * 1000)
st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW,
           'income': {'salary': 9000, 'extra': 0}})
st['months'] = {'2026-08': {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{
  localStorage.setItem("khettati_v3", %SEED%);
  %EXTRA%
}catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1000px;height:900px;border:0"; fr.src="./index.html";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0;
  var S=[
    function(){ var t=d.querySelector('[data-tab="set"]')||d.querySelector("[data-settab]");
      if(t) t.click(); },
    function(){ var a=d.querySelectorAll("[data-setsec]");
      for(var j=0;j<a.length;j++) if(/أين تُحفظ/.test(a[j].textContent||"")){ a[j].click(); break; } },
    function(){
      var box = d.getElementById("root") || d.body;
      var secs=[].slice.call(box.querySelectorAll(".sec h2")).map(function(e){ return e.textContent.trim(); });
      var t=(box.textContent||"").replace(/\\s+/g," ");
      document.title="L:"+JSON.stringify({
        secs: secs,
        صفوف: box.querySelectorAll(".card .mrow").length,
        "نسختك": /نسختك في/.test(t),
        "تشخيص": /سطران في مشروعك/.test(t),
        "جلسة": /جلستك في درايف/.test(t),
        "اسم درايف مرّتين": (t.match(/جوجل درايف/g)||[]).length
      });
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){} setTimeout(t,1300); })();
};
</script></body>"""

CASES = [
    ('أ · الجهاز وحده', ''),
    ('ب · درايف سليم',
     'localStorage.setItem("kh_conf", JSON.stringify({gdId:"t.apps.googleusercontent.com"}));'
     'localStorage.setItem("kh_gd", JSON.stringify({token:"t",exp:Date.now()+3600000}));'
     'localStorage.setItem("kh_synclog", JSON.stringify({ok:true,okAt:Date.now(),fails:0}));'),
    ('ج · درايف يفشل',
     'localStorage.setItem("kh_conf", JSON.stringify({gdId:"t.apps.googleusercontent.com"}));'
     'localStorage.setItem("kh_gd", JSON.stringify({token:"t",exp:Date.now()+3600000}));'
     'localStorage.setItem("kh_synclog", JSON.stringify({ok:false,fails:3,'
     'tryAt:Date.now(),tryMsg:"Drive API غير مفعَّل"}));'),
]

ST = str(int(time.time()))
for n, (tag, extra) in enumerate(CASES):
    io.open(os.path.join(ROOT, '_ly.html'), 'w', encoding='utf-8').write(
        PAGE.replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
            .replace('%EXTRA%', extra))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=40000',
         '--user-data-dir=' + os.path.abspath('_ly%d_%s' % (n, ST)),
         '--window-size=1100,1000', '--dump-dom', BASE + '/_ly.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'<title>L:(.*?)</title>', r.stdout, re.S)
    print(tag)
    if not m:
        print('  لا عنوان :: ' + r.stdout[-150:])
        continue
    o = json.loads(m.group(1))
    print('  أقسام: ' + ' | '.join(o['secs'][:6]))
    print('  ' + json.dumps({k: v for k, v in o.items() if k != 'secs'},
                            ensure_ascii=False))

try:
    os.remove(os.path.join(ROOT, '_ly.html'))
except OSError:
    pass
