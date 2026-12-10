# -*- coding: utf-8 -*-
"""خطةُ الشراء: أتُرى وتُوقَف وتُستأنف؟

دخلٌ 10,000 · معيشة 4,000 · هدفٌ 1,000 شهرياً — فالباقي الآن 5,000.
وبندٌ لشهرٍ واحدٍ قادمٍ بـ5,000 يجعل فائض الشهر التالي صفراً — ومع
ردّ قسط خطّتها ألفاً.

  أمنيةٌ «ساعة» 500        → صارت في متناوله: شريطٌ في الصدر ونقطةٌ على تبويبها
  أمنيةٌ «حاسوب» 7,000     → لها خطةٌ مرتبطةٌ بهدفٍ فيه 1,500 وقسطُه 1,000
      فيُقال: 1,500 من 7,000 · بقي 5,500 · تكتمل بعد ستّة أشهر
      وتُوقف فيُحفظ القسط ويرجع إلى الخطة · وتُستأنف فيعود
      ويُفكّ الارتباط فيبقى الهدفُ في مكانه
  ومقارنةُ التقسيط: 1,750 أربعَ دفعات — والشهر التالي لا يتّسع لها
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
SRC = os.environ.get('PT_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')


def sh(k, by):
    y, m = int(k[:4]), int(k[5:]) + by
    while m > 12:
        m -= 12
        y += 1
    while m < 1:
        m += 12
        y -= 1
    return '%04d-%02d' % (y, m)


AR_M = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
        "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def nm(k):
    return AR_M[int(k[5:]) - 1] + " " + k[:4]


M1 = sh(CURM, 1)
st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}, 'invest': [],
           'goals': [{'id': 'gw', 'n': 'حاسوب', 'e': '💻', 'c': '#4C3AE3',
                      'mode': 'fixed', 'target': 7000, 'mult': 1, 'saved': 1500,
                      'm': 1000, 'date': '', 'arch': False}]})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
c0, c1 = st['cats'][0], st['cats'][1]
c0.update({'hidden': False, 'n': 'معيشة', 'p': 4000, 't': 'var'})
c1.update({'hidden': False, 'n': 'رسوم', 'p': 5000, 't': 'var',
           'from': M1, 'until': M1})
st['wish'] = [
    {'id': 'wa', 'n': 'ساعة', 'e': '⌚', 'price': 500, 'bought': False, 'at': NOW},
    {'id': 'wb', 'n': 'حاسوب', 'e': '💻', 'price': 7000, 'bought': False,
     'at': NOW, 'goal': 'gw'},
]
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:1600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  function goal(){ var s2={}; try{ s2=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
    var g=null; (s2.goals||[]).forEach(function(o){ if(o.id==="gw") g=o; });
    var w=null; (s2.wish||[]).forEach(function(o){ if(o.id==="wb") w=o; });
    return (g?("m="+g.m+" pm="+(g.pm||0)):"لا هدف")+" · ربط="+((w&&w.goal)||"-"); }
  function plan(tag){
    var e=d.querySelector(".wplan");
    L.push(tag+": "+(e?e.innerText.replace(/\\s+/g," ").trim():"لا بطاقة")
           +" ‖ "+goal());
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); if(t) t.click(); },
    function(){
      var r=d.querySelector(".wrdy");
      L.push("الشريط: "+(r?r.innerText.replace(/\\s+/g," ").trim():"لا شريط"));
      var dot=d.querySelector('[data-tab="wish"] .ndot');
      L.push("النقطة: "+(dot?dot.textContent.trim():"-"));
      var b=d.querySelector('[data-wsel="wb"]'); if(b) b.click();
    },
    function(){ plan("الخطة");
      var bar=d.querySelector(".wplan .track i") || d.querySelector(".wplan .bar i");
      L.push("الشريط٪: "+(bar?bar.style.width:"-"));
      [].slice.call(d.querySelectorAll(".wway")).forEach(function(r){
        var t=(r.querySelector("b")||{textContent:""}).textContent.trim();
        if(/قسّمها/.test(t))
          L.push("تقسيط: "+r.innerText.replace(/\\s+/g," ").trim());
      });
      var pb=d.querySelector("[data-wpause]"); if(pb) pb.click();
    },
    function(){ plan("بعد الإيقاف");
      var rb=d.querySelector("[data-wresume]"); L.push("زرّ الاستئناف:"+!!rb);
      if(rb) rb.click(); },
    function(){ plan("بعد الاستئناف");
      var ub=d.querySelector("[data-wunplan]"); if(ub) ub.click(); },
    function(){ plan("بعد الفكّ");
      document.title="P:"+JSON.stringify(L); }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1400); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_pt.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_pt_%d' % int(time.time())),
     '--window-size=1300,1600', '--dump-dom', BASE + '/_pt.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>P:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_pt.html'))
except OSError:
    pass
if not mm:
    raise SystemExit('لا عنوان :: ' + r.stdout[-260:])
L = json.loads(mm.group(1))
for x in L:
    print('  ' + str(x))

j = '\n'.join(L)
bad = []


def has(pat, why):
    if not re.search(pat, j):
        bad.append(why)


has(r'الشريط: .*صارت في متناولك ⌚ ساعة · 500', 'لا يُقال ما صار في متناوله')
if re.search(r'الشريط:.*حاسوب', j):
    bad.append('ما لا يسعه الباقي يُعدّ في المتناول')
has(r'النقطة: 1', 'لا نقطة على تبويبها')
has(r'الخطة: خطةُ الشراء 1,500 من 7,000 1,000 شهرياً · بقي 5,500 · تكتمل في '
    + re.escape(nm(sh(CURM, 5))), 'الخطة لا تُعرض كما هي')
has(r'الشريط٪: 21%', 'شريطُ التقدّم لا يوافق نسبتها')
has(r'تقسيط:.*1,375.*' + re.escape(nm(M1)) + r' يتّسع لـ1,000 لا غير',
    'التقسيط لا يفحص أشهرَه بفائضٍ رُدَّ إليه قسطُها')
has(r'بعد الإيقاف:.*موقوفة.*m=0 pm=1000', 'الإيقاف لا يحفظ القسط')
has(r'زرّ الاستئناف:true', 'لا يُستأنف')
has(r'بعد الاستئناف:.*1,000 شهرياً.*m=1000 pm=0', 'الاستئناف لا يردّ القسط')
has(r'بعد الفكّ: لا بطاقة ‖ m=1000 pm=0 · ربط=-', 'الفكُّ يحذف الهدف أو يُبقي الارتباط')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
