# -*- coding: utf-8 -*-
"""خريطةُ الأشهر: أتقرأ الخطةُ مستقبلَها؟

دخلٌ 10,000 · بندٌ 2,000 · قسطٌ 1,000 ينتهي هذا الشهر · وبندٌ لشهرٍ
واحدٍ قادمٍ بـ3,000 (مدّتُه تبدأ وتنتهي في الشهر التالي). وأمنيةٌ بـ7,800.

  الشهرُ الحاليّ  فائضُه 7,000   ← القسطُ ما زال
  الشهرُ التالي   فائضُه 5,000   ← بندُ الشهر الواحد يبدأ فيه
  وما بعده        فائضُه 8,000   ← القسطُ انتهى فتحرّر ألف

فيُنتظر من الشاشة ثلاثةُ أجوبةٍ عن الوقت:
  «اشترِها في <بعد التالي> بلا ادّخار» — لأنّ فائضه وحدَه يسعها
  «ادّخرها على شهرين» — بتراكم 7,000 ثمّ 5,000
  «تجنّب <التالي>» — أضيقُ شهرٍ في الطريق، وسببُه مكتوب

وشريطٌ فيه اثنا عشر عموداً، أحدُها معلَّمٌ عند شهر البلوغ.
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
SRC = os.environ.get('OT_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')


def shift(k, by):
    y, m = int(k[:4]), int(k[5:]) + by
    while m < 1:
        m += 12
        y -= 1
    while m > 12:
        m -= 12
        y += 1
    return '%04d-%02d' % (y, m)


M1, M2 = shift(CURM, 1), shift(CURM, 2)
AR_M = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
        "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def nm(k):
    return AR_M[int(k[5:]) - 1] + " " + k[:4]


st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}, 'goals': [], 'invest': [],
           'wish': [{'id': 'w1', 'n': 'حاسوب', 'e': '💻', 'price': 7800,
                     'bought': False, 'at': NOW}]})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
c0, c1, c2 = st['cats'][0], st['cats'][1], st['cats'][2]
c0.update({'hidden': False, 'n': 'معيشة', 'p': 2000, 't': 'var'})
c1.update({'hidden': False, 'n': 'أثاث', 'p': 1000, 't': 'inst', 'end': CURM})
c2.update({'hidden': False, 'n': 'رسوم', 'p': 3000, 't': 'var',
           'from': M1, 'until': M1})
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:1400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); if(t) t.click(); },
    function(){ var c=d.querySelector("[data-wsel]"); if(c) c.click(); },
    function(){
      var bars=[].slice.call(d.querySelectorAll(".wstrip .wb"));
      L.push("أعمدة:"+bars.length);
      L.push("معلَّم:"+bars.filter(function(b){ return b.classList.contains("hit"); })
             .map(function(b){ return b.getAttribute("title"); }).join(","));
      L.push("أوّل عمود:"+(bars[0]?bars[0].getAttribute("title"):"-"));
      var rm=d.querySelector(".kpi .kv");
      L.push("فائض الصدر:"+(rm?rm.textContent.trim():"-"));
      [].slice.call(d.querySelectorAll(".wway")).forEach(function(r){
        var b=(r.querySelector("b")||{textContent:""}).textContent.trim();
        var s=(r.querySelector("s")||{textContent:""}).textContent.trim();
        L.push("طريق["+r.className.replace("wway ","")+"] "+b+" · "+s);
      });
      document.title="O:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1500); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_ot.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=50000',
     '--user-data-dir=' + os.path.abspath('_ot_%d' % int(time.time())),
     '--window-size=1300,1400', '--dump-dom', BASE + '/_ot.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>O:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_ot.html'))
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


has(r'أعمدة:12', 'الشريط ليس اثني عشر عموداً')
has(r'معلَّم:' + re.escape(nm(M1)) + r' · 5,000', 'العمود المعلَّم ليس شهر البلوغ')
has(r'أوّل عمود:' + re.escape(nm(CURM)) + r' · 7,000', 'أوّل عمودٍ لا يساوي فائض الشهر')
has(r'فائض الصدر:7,000', 'فائضُ الصدر يخالف الشريط')
has(r'اشترِها في ' + re.escape(nm(M2)) + r' بلا ادّخار', 'لا يُقترح أوّلُ شهرٍ يتّسع وحدَه')
has(r'ينتهي قسطُ «أثاث» في ' + re.escape(nm(CURM)), 'سببُ الشهر الأفضل غير مذكور')
has(r'ادّخرها على شهرين', 'البلوغ لا يُحسب بتراكم الفوائض')
has(r'تجنّب ' + re.escape(nm(M1)), 'أضيقُ شهرٍ لا يُتجنَّب')
has(r'يبدأ «رسوم» في ' + re.escape(nm(M1)), 'سببُ الشهر الضيّق غير مذكور')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
