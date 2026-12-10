# -*- coding: utf-8 -*-
"""الموسمُ والسعر: أيُقال عرفاً، ويُحسب ما سُجّل؟

دخلٌ 10,000 · بندٌ 9,000 — فالباقي 1,000 لا غير، فلكلّ أمنيةٍ انتظار.

  «شاشة» بابُها إلكترونيات وثمنُها 9,000 وكلفةُ انتظارها 150 شهرياً،
  ودفترُها فيه سعران: 1,200 في يوليو (معرض) و1,400 في سبتمبر.
      → موسمُها: أقربُ موسمِ إلكترونياتٍ قادم، مع فائض شهره
      → «رأيتَها بأقلّ»: أدنى ما سجّل وكم يزيد سعرُ اليوم عليه
      → «تأجيلُها ليس مجّاناً»: كلفةُ الانتظار × أشهر البلوغ
  «رحلة» بابُها سفر → موسمُها ذروةُ سفرٍ تُتجنَّب لا تُنتظر

ودفترُ السعر رُفع من التطبيق — فلا يُقاس.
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
SRC = os.environ.get('ST_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
Y, M = int(CURM[:4]), int(CURM[5:])

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}, 'invest': [], 'goals': []})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
st['cats'][0].update({'hidden': False, 'n': 'معيشة', 'p': 9000, 't': 'var'})
OLDM = '%04d-%02d' % ((Y, M - 2) if M > 2 else (Y - 1, M + 10))
st['wish'] = [
    {'id': 'ws', 'n': 'شاشة', 'e': '🖥️', 'price': 1400, 'bought': False, 'at': NOW,
     'kind': 'elec', 'wait': 150,
     'px': [{'v': 1200, 'd': OLDM + '-10', 's': 'معرض'},
            {'v': 1400, 'd': CURM + '-01', 's': 'متجر'}]},
    {'id': 'wt', 'n': 'رحلة', 'e': '✈️', 'price': 9000, 'bought': False, 'at': NOW,
     'kind': 'trip'},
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
  function ways(tag){
    [].slice.call(d.querySelectorAll(".wway")).forEach(function(r){
      L.push(tag+"["+r.className.replace("wway ","")+"] "
             + r.innerText.replace(/\\s+/g," ").trim().slice(0,190)); });
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); if(t) t.click(); },
    function(){ var b=d.querySelector('[data-wsel="ws"]'); if(b) b.click(); },
    function(){
      ways("شاشة");
      var b=d.querySelector('[data-wsel="wt"]'); if(b) b.click();
    },
    function(){ ways("رحلة");
      document.title="S:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1400); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_st.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_st_%d' % int(time.time())),
     '--window-size=1300,1600', '--dump-dom', BASE + '/_st.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>S:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_st.html'))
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


has(r'شاشة\[ok\] ◷ (انتظر|موسمُها شهرُك هذا · ).*موسمُ الإلكترونيات عرفاً لا وعداً',
    'الموسمُ لا يُقال لبابه')
has(r'شاشة.*ولا يُقدَّر لك توفيرٌ برقمٍ مخترع', 'لا يُصرَّح بحدّ المعرفة')
has(r'شاشة\[cost\] ⧗ تأجيلُها ليس مجّاناً .*150 .*شهرياً', 'كلفةُ الانتظار لا تُحسب')
has(r'رحلة\[warn\] ◔ (تجنّب شراءها في|شهرُك موسمُ ارتفاع · ).*'
    r'أسعارُ السفر ترتفع فيه عرفاً لا وعداً', 'ما يرتفع فيه السعر لا يُتجنَّب')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
