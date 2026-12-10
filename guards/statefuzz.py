# -*- coding: utf-8 -*-
"""حالاتٌ معطوبة: أيصمد التطبيق أمام بياناتٍ ليست كما يتوقّع؟

الفَحصُ العشوائيّ يضرب الأزرار، وهذا يضرب البيانات: حالةٌ فارغة، وبلا
بنود، وبأرقامٍ نصّيّة، وبمفاتيحَ لا وجود لها، وبأنواعٍ لا يعرفها، وبشهرٍ
اسمُه «٢٠٢٦-١٣»، وبأعدادٍ لا نهائيّة، وبأمنيةٍ ترتبط بهدفٍ محذوف.

ولكلّ حالةٍ يُفتح التطبيقُ وتُمشى شاشاتُه السبع، ويُلتقط أيُّ خطأٍ غيرِ
ملتقَطٍ أو شاشةٍ تفرغ. فالبياناتُ تأتي من نسخةٍ قديمةٍ أو من ملفٍّ
مستعادٍ أو من مزامنةٍ نصفِ مكتملة — ولا يُشترط فيها الكمال.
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
SRC = os.environ.get('SF_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')


def base():
    st = json.loads(json.dumps(blank))
    st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW,
               'income': {'salary': 9000, 'extra': 0},
               'goals': [], 'invest': [], 'wish': []})
    for c in st['cats']:
        c['p'] = 300
        c['at'] = NOW
        c['hidden'] = False
        c['subs'] = []
    st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}
    return st


CASES = []


def case(n, fn):
    st = base()
    fn(st)
    CASES.append((n, st))


case('حالةٌ خاوية', lambda s: s.clear())
case('بلا بنود', lambda s: s.update({'cats': []}))
case('بلا أشهر', lambda s: s.update({'months': {}}))
case('بلا دخل', lambda s: s.pop('income', None))
case('دخلٌ نصّيّ', lambda s: s.update({'income': {'salary': 'كثير', 'extra': None}}))
case('نوعٌ مجهول', lambda s: s['cats'][0].update({'t': 'نوعٌ لا يُعرف'}))
case('شهرٌ مستحيل', lambda s: s['months'].update({'2026-13': {'items': [], 'dist': {}},
                                                 'خربطة': {'items': []}}))
case('حركةٌ لبندٍ محذوف', lambda s: s['months'][CURM]['items'].append(
    {'id': 'z', 'c': 'لا-وجود', 'a': 100, 't': 'x', 'd': CURM + '-05'}))
case('مبالغُ نصّيّةٌ وسالبة', lambda s: s['cats'][0].update({'p': '٣٠٠', 'cap': -50}))
case('أعدادٌ ضخمة', lambda s: s.update({'income': {'salary': 1e21, 'extra': -1e21}}))
case('هدفٌ ناقص', lambda s: s['goals'].append({'id': 'g', 'n': None}))
case('استثمارٌ ناقص', lambda s: s['invest'].append({'id': 'v'}))
case('أمنيةٌ بلا ثمن', lambda s: s['wish'].append({'id': 'w', 'n': 'س'}))
case('أمنيةٌ لهدفٍ محذوف', lambda s: s['wish'].append(
    {'id': 'w2', 'n': 'ص', 'price': 500, 'goal': 'لا-وجود', 'cat': 'لا-وجود',
     'bought': True, 'bm': '1999-01', 'paid': 'كثير'}))
case('فروعٌ مكرّرةُ المعرّف', lambda s: s['cats'][0].update({'subs': [
    {'id': 'd', 'n': 'أ', 'p': 10}, {'id': 'd', 'n': 'ب', 'p': 20}]}))
case('عملةٌ فارغةٌ وأرقامٌ عربيّة',
     lambda s: s.update({'cur': '', 'arDigits': True, 'hijri': True}))
case('قوائمُ ليست قوائم',
     lambda s: s.update({'goals': {}, 'invest': 'لا', 'wish': 7}))

PAGE = r"""<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var ERR = [], done = false, TABS = ["dash","plan","wish","env","spend","accts","inv","rep","year"];
function fail(k, m){ if(ERR.length < 5) ERR.push(k + ": " + String(m).slice(0,150)); }
var fr = document.createElement("iframe");
fr.style.cssText = "width:1100px;height:1400px;border:0"; fr.src = "./%SRC%";
document.body.appendChild(fr);
var once = false;
fr.onload = function(){
  if(once) return; once = true;
  var w = fr.contentWindow, d = fr.contentDocument;
  w.onerror = function(m, u, l){ fail("خطأ", m + " @" + l); };
  w.addEventListener("unhandledrejection", function(ev){ fail("وعد", ev.reason); });
  var ce = w.console.error;
  w.console.error = function(){ fail("console", [].slice.call(arguments).join(" ")); ce.apply(w.console, arguments); };
  var i = 0;
  (function step(){
    if(i >= TABS.length){ finish(); return; }
    var t = TABS[i++];
    try{
      var b = d.querySelector('[data-tab="' + t + '"]');
      if(b) b.click();
      else { var st2 = d.querySelector("[data-settab]"); if(st2 && t === "dash") st2.click(); }
    }catch(e){ fail("رمي", e && e.message); }
    setTimeout(function(){
      var root = d.getElementById("root");
      if(!root || root.children.length === 0) fail("موت", "الشاشة فرغت عند " + t);
      step();
    }, 260);
  })();
  function finish(){
    if(done) return; done = true;
    /* وشاشةُ الإعدادات أيضاً */
    try{ var g = d.querySelector("[data-settab]"); if(g) g.click(); }catch(e){ fail("رمي", e.message); }
    setTimeout(function(){
      var root = d.getElementById("root");
      if(!root || root.children.length === 0) fail("موت", "الإعدادات فرغت");
      document.title = "S:" + JSON.stringify(ERR);
    }, 400);
  }
};
</script></body>"""

bad = 0
for name, st in CASES:
    io.open(os.path.join(ROOT, '_sf.html'), 'w', encoding='utf-8').write(
        PAGE.replace('%KEY%', json.dumps(KEY))
            .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
            .replace('%SRC%', SRC))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox',
         '--virtual-time-budget=45000',
         '--user-data-dir=' + os.path.abspath('_sf_%d' % int(time.time() * 1000)),
         '--window-size=1160,1400', '--dump-dom', BASE + '/_sf.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'<title>S:(.*?)</title>', r.stdout, re.S)
    if not m:
        print('  %-26s → لا نتيجة (تعليق)' % name)
        bad += 1
        continue
    errs = json.loads(m.group(1))
    print('  %-26s → %s' % (name, 'سليم' if not errs else 'خطأ'))
    for e in errs:
        print('     ' + e)
    if errs:
        bad += 1
try:
    os.remove(os.path.join(ROOT, '_sf.html'))
except OSError:
    pass
print()
print('النتيجة: ' + ('%d حالةً معطوبةً صمد أمامها' % len(CASES) if not bad
                     else 'سقط في %d حالةً من %d' % (bad, len(CASES))))
raise SystemExit(0 if not bad else 1)
