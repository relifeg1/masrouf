# -*- coding: utf-8 -*-
"""الأنواع الجديدة: أتحسب كما وُصفت؟

كلُّ نوعٍ يُقاس برقمٍ لا بوصف، ودخلُ الشهر عشرة آلاف:

  دوريّ   المبلغ 1200 كلّ 6 أشهر  → يُحجز 200 شهرياً
  نسبة    2.5٪ من الدخل            → 250
  سقف     600                       → خطّته 0 (لا تُحجز) وسقفُه 600
  موقوف   خطّته 400                 → 0، ويبقى في التقارير

والمجموعُ المخطَّط يجب ألّا يحمل السقفَ ولا الموقوف.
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
SRC = os.environ.get('TT_SRC', 'beta/index.html')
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
# خمسة بنودٍ ظاهرة، كلٌّ بنوعه
kinds = [
    ('دوريّ', 'cycle', {'full': 1200, 'every': 6, 'due': '2026-12'}),
    ('نسبة', 'pct', {'pct': 2.5}),
    ('سقف', 'cap', {'cap': 600}),
    ('موقوف', 'off', {'p': 400, 'off': True}),
    ('عاديّ', 'var', {'p': 300}),
]
for i, (nm, t, extra) in enumerate(kinds):
    c = st['cats'][i]
    c['hidden'] = False
    c['n'] = nm
    c['t'] = ('var' if t == 'off' else t)
    c['p'] = extra.get('p', 0)
    for kk, vv in extra.items():
        if kk != 'p':
            c[kk] = vv
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:950px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  var S=[
    function(){ var t=d.querySelector('[data-tab="spend"]'); if(t) t.click(); },
    function(){ var b=d.querySelector('[data-smode="quick"]'); if(b) b.click(); },
    function(){
      [].slice.call(d.querySelectorAll(".qtab")).forEach(function(r){
        if(r.classList.contains("head")) return;
        var nm=(r.querySelector(".qt b")||{textContent:""}).textContent.trim();
        var sub=(r.querySelector(".qt s")||{textContent:""}).textContent.trim().slice(0,34);
        var vals=[].slice.call(r.querySelectorAll(".qv")).map(function(e){
          return (e.textContent||"").trim(); });
        /* الأنواع المحسوبة تُعرض نصّاً لا حقلاً — فيُقرأ الاثنان */
        var plan=r.querySelector("input.plan") || r.querySelector(".qin.plan.ro");
        var pv = plan ? (plan.value !== undefined && plan.tagName === "INPUT"
                         ? plan.value : plan.textContent.trim()) : "—";
        L.push(nm + " | خطة " + pv + " | " + vals.join(" / ")
               + (sub ? (" | " + sub) : ""));
      });
      document.title="T:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1500); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_tt.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=50000',
     '--user-data-dir=' + os.path.abspath('_tt_%d' % int(time.time())),
     '--window-size=1300,1000', '--dump-dom', BASE + '/_tt.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
m = re.search(r'<title>T:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_tt.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
L = json.loads(m.group(1))
for x in L:
    print('  ' + x)

j = '\n'.join(L)
bad = []
def has(pat, why):
    if not re.search(pat, j):
        bad.append(why)
has(r'دوريّ \| خطة 200 \| 200', 'الدوريّ لا يُحجز 200')
has(r'نسبة \| خطة 250 \| 250', 'النسبة لا تُحسب 250')
has(r'سقف .*سقفٌ لا يُحجز', 'السقف لا يُعرض سقفاً')
has(r'موقوف \| خطة 0 \| 0', 'الموقوف يُحجز')
has(r'المجموع \| خطة — \| 750', 'المجموع يحمل السقف أو الموقوف')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
