# -*- coding: utf-8 -*-
"""الإيداعُ يزيد قيمتَك ولا يمحوها — والربحُ لا يتحرّك.

كان تسجيلُ الإيداع يعيد بناء لقطة الشهر من الصفر (السابقة + المجموع)،
فيمحو النموَّ الذي كتبتَه بيدك. قيمةٌ ٩٬٤٠٠ فيها نموٌّ ٥٥٠، ثمّ إيداعُ
٤٠٠ ⇒ صارت ٩٬٢٥٠: **نزلت مئةً وخمسين وقد أودعتَ أربعَ مئة**.

يُقاس على محفظتين في الحال نفسِها:

  ■ **«كتبتُها»** — لها لقطةُ شهرٍ ٩٬٤٠٠ وصافي ما وُضع ٨٬٤٠٠ (ربحٌ ١٬٠٠٠).
    إيداعُ ٤٠٠ ⇒ القيمة ٩٬٨٠٠ · وصافي ما وُضع ٨٬٨٠٠ · **والربحُ ١٬٠٠٠
    كما كان** — فالمالُ الذي وضعتَه ليس ربحاً.

  ■ **«لم أكتبها»** — لا لقطةَ لهذا الشهر، والسابقةُ ٥٬٠٠٠ وصافي ما
    وُضع ٥٬٠٠٠ (ربحٌ صفر). إيداعُ ٣٠٠ ⇒ القيمة ٥٬٣٠٠ والربحُ صفرٌ كما
    كان — الطريقُ القديم لم ينكسر لمن لم يكتب قيمةً بيده.

  ■ وإيداعٌ ثانٍ على الأولى (٤٠٠ ← ٧٠٠) ⇒ ١٠٬١٠٠ والربحُ ١٬٠٠٠:
    الزيادةُ بالفرق لا بالمجموع، فلا تُحسب مرّتان.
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
SRC = os.environ.get('KP_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
PRV = time.strftime('%Y-%m', time.localtime(time.time() - 32 * 86400))

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 15000, 'extra': 0}, 'goals': [], 'wish': [], 'accts': [],
    'invest': [
        # كتبتُ قيمتَها هذا الشهر — فيها نموٌّ ٥٥٠ فوق الشهر الماضي
        {'id': 'w1', 'n': 'كتبتُها', 'e': '📈', 'kind': 'auto', 'mng': 'auto',
         'type': 'fund', 'risk': 'low', 'track': 'total', 'm': 400,
         'val': 9400, 'in': 8400, 'zak': True,
         'hist': {PRV: 8850, CURM: 9400}, 'mv': []},
        # لا لقطةَ لهذا الشهر — الطريقُ القديم
        {'id': 'w2', 'n': 'لم أكتبها', 'e': '🪙', 'kind': 'self', 'mng': 'self',
         'type': 'stock', 'risk': 'high', 'track': 'total', 'm': 300,
         'val': 5000, 'in': 5000, 'zak': True,
         'hist': {PRV: 5000}, 'mv': []}]})
PLAN = {'grocery': 1000, 'invest': 700}
for c in st['cats']:
    c['p'] = PLAN.get(c['k'], 0)
    c['hidden'] = c['k'] not in PLAN
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function P(id){
    var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
    var v=(o.invest||[]).filter(function(x){ return x.id===id; })[0];
    return v ? { val: v.val, put: v["in"], profit: v.val - v["in"] } : null;
  }
  function dep(id, amt, cb){
    var f=d.querySelector('[data-iquick="'+id+'"]');
    if(!f){ O.err.push("لا حقلَ إيداعٍ لـ"+id); cb(); return; }
    f.value = String(amt);
    f.dispatchEvent(new w.Event("change", { bubbles: true }));
    setTimeout(cb, 900);
  }
  var t=d.querySelector('[data-tab="spend"]'); if(t) t.click();
  setTimeout(function(){
    O.has = !!d.querySelector('[data-iquick="w1"]');
    dep("w1", 400, function(){
      O.w1 = P("w1");
      dep("w2", 300, function(){
        O.w2 = P("w2");
        dep("w1", 700, function(){          /* إيداعٌ ثانٍ: الفرقُ ٣٠٠ */
          O.w1b = P("w1");
          document.title = "K:" + JSON.stringify(O);
        });
      });
    });
  }, 1200);
};
</script></body>"""

io.open(os.path.join(ROOT, '_kp.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_kp_%d' % int(time.time())),
     '--window-size=1340,2400', '--dump-dom', BASE + '/_kp.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_kp.html'))
except OSError:
    pass

# ── كنسُ مجلّدات المتصفّح: يتراكم ألوفاً فيخنق القرصَ ويُسقط الحرّاس ──
def _sweep(_d=os.path.dirname(os.path.abspath(__file__))):
    import shutil
    import glob
    now = time.time()
    for p in glob.glob(os.path.join(_d, "_*_1*")):
        if not os.path.isdir(p):
            continue
        try:
            if now - os.path.getmtime(p) < 120:
                continue
            shutil.rmtree(p, ignore_errors=True)
        except OSError:
            pass


_sweep()

m = re.search(r'<title>K:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))


def show(nm, x, want):
    if not x:
        return '  %-12s: —' % nm
    return ('  %-12s: قيمة=%s صافي=%s ربح=%s   (المنتظَر قيمة=%d ربح=%d)'
            % (nm, x['val'], x['put'], x['profit'], want[0], want[1]))


print(show('كتبتُها +٤٠٠', o.get('w1'), (9800, 1000)))
print(show('لم أكتبها +٣٠٠', o.get('w2'), (5300, 0)))
print(show('كتبتُها ←٧٠٠', o.get('w1b'), (10100, 1000)))

bad = list(o['err'])
if not o.get('has'):
    bad.append('لا صفوفَ إيداعٍ في شاشة المصروف')
w1, w2, w1b = o.get('w1'), o.get('w2'), o.get('w1b')
if not w1 or w1['val'] != 9800:
    bad.append('الإيداعُ محا قيمةً كتبتَها: صارت %s والمنتظَر 9800'
               % (w1 and w1['val']))
if not w1 or w1['profit'] != 1000:
    bad.append('الربحُ تحرّك بالإيداع (%s) — والمالُ الذي وضعتَه ليس ربحاً'
               % (w1 and w1['profit']))
if not w2 or w2['val'] != 5300:
    bad.append('طريقُ من لم يكتب قيمةً انكسر: %s والمنتظَر 5300'
               % (w2 and w2['val']))
if not w1b or w1b['val'] != 10100:
    bad.append('الإيداعُ الثاني لم يزد بالفرق: %s والمنتظَر 10100'
               % (w1b and w1b['val']))
if w1b and w1b['profit'] != 1000:
    bad.append('الربحُ تحرّك في الإيداع الثاني (%s)' % w1b['profit'])

print()
print('النتيجة: ' + ('الإيداعُ يزيد ولا يمحو · والربحُ ثابت'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
