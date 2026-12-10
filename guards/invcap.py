# -*- coding: utf-8 -*-
"""سقفُ الاستثمار انتقل إلى بابه ولم ينكسر شيء.

كان السقفُ يقعد في خطّة بند «استثمار»، والبندُ سيُرفع. فنُقل قبله إلى
`state.invCap`، ونمطُ النقل: **يُكتب في البيتين ويُقرأ من الجديد** —
فتبقى كلُّ قارئةٍ قديمةٍ صادقةً حتى يُرفع البند.

يُقاس على حالٍ فيها ثلاثُ محافظَ مجموعُ إيداعها ٩٠٠ وسقفٌ ١٢٠٠:

  ■ الحقلُ يقرأ السقفَ من بابه الجديد
  ■ وكتابةُ ١٥٠٠ فيه تُكتب في **الاثنين**: `state.invCap` وخطّةِ البند
  ■ ويرتفع ما تحجزه الخطةُ **بالفرق نفسِه** — لا أكثر ولا أقلّ
  ■ ولا يُقبل سقفٌ دون مجموع المحافظ (٥٠٠ تُردّ إلى ٩٠٠)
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
SRC = os.environ.get('CAP_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 15000, 'extra': 0}, 'goals': [], 'wish': [], 'accts': [],
    'invest': [
        {'id': 'v1', 'n': 'أسهم', 'e': '📈', 'kind': 'self', 'mng': 'self',
         'type': 'stock', 'risk': 'high', 'track': 'total', 'm': 400,
         'val': 5000, 'in': 5000, 'zak': True, 'hist': {CURM: 5000}, 'mv': []},
        {'id': 'v2', 'n': 'صندوق', 'e': '🏦', 'kind': 'auto', 'mng': 'auto',
         'type': 'fund', 'risk': 'low', 'track': 'total', 'm': 300,
         'val': 3000, 'in': 3000, 'zak': True, 'hist': {CURM: 3000}, 'mv': []},
        {'id': 'v3', 'n': 'ذهب', 'e': '🥇', 'kind': 'self', 'mng': 'self',
         'type': 'gold', 'risk': 'mid', 'track': 'total', 'm': 200,
         'val': 2000, 'in': 2000, 'zak': True, 'hist': {CURM: 2000}, 'mv': []}]})
PLAN = {'grocery': 1200, 'fuel': 500, 'invest': 1200}
for c in st['cats']:
    c['p'] = PLAN.get(c['k'], 0)
    c['hidden'] = c['k'] not in PLAN
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

USED = 900          # مجموعُ إيداع المحافظ
CAP0 = 1200         # السقفُ الأوّل

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2200px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  /* ما تحجزه الخطةُ من الراتب — يُقرأ من صدر شاشة الخطة */
  function held(){
    var t = SAR(d.body.innerText).replace(/\\s+/g, " ");
    var m = t.match(/مصروف ([\\d,]+)/);
    return m ? parseInt(m[1].replace(/,/g, ""), 10) : null;
  }
  function toPlan(cb){
    var b=d.querySelector('[data-tab="plan"]'); if(b) b.click();
    setTimeout(cb, 700);
  }
  function toInv(cb){
    var b=d.querySelector('[data-tab="inv"]'); if(b) b.click();
    setTimeout(cb, 700);
  }
  function setCap(x, cb){
    var f=d.querySelector("[data-invcap]");
    if(!f){ O.err.push("لا حقلَ سقف"); cb(); return; }
    f.value = String(x);
    f.dispatchEvent(new w.Event("change", { bubbles: true }));
    setTimeout(cb, 900);
  }
  toPlan(function(){
    O.held0 = held();
    toInv(function(){
      var f=d.querySelector("[data-invcap]");
      O.field0 = f ? f.value : "غائب";
      setCap(1500, function(){
        var o1 = S();
        O.cap1 = o1.invCap;
        var c1 = (o1.cats || []).filter(function(c){ return c.k === "invest"; })[0];
        O.catP1 = c1 ? c1.p : null;
        toPlan(function(){
          O.held1 = held();
          toInv(function(){
            setCap(500, function(){          /* دون مجموع المحافظ */
              var o2 = S();
              O.cap2 = o2.invCap;
              var f2 = d.querySelector("[data-invcap]");
              O.field2 = f2 ? f2.value : "غائب";
              document.title = "C:" + JSON.stringify(O);
            });
          });
        });
      });
    });
  });
};
</script></body>"""

io.open(os.path.join(ROOT, '_cap.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_cap_%d' % int(time.time())),
     '--window-size=1340,2200', '--dump-dom', BASE + '/_cap.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_cap.html'))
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

m = re.search(r'<title>C:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))

print('  الحقلُ أوّلاً : %s   (المنتظَر %d)' % (o.get('field0'), CAP0))
print('  تحجز الخطةُ  : %s ← %s' % (o.get('held0'), o.get('held1')))
print('  بعد ١٥٠٠     : invCap=%s · خطّةُ البند=%s' % (o.get('cap1'), o.get('catP1')))
print('  سقفٌ دون المجموع: صار %s (الحقل %s)' % (o.get('cap2'), o.get('field2')))

bad = list(o['err'])
if str(o.get('field0')) != str(CAP0):
    bad.append('الحقلُ لا يقرأ السقفَ من بابه (%s بدل %d)' % (o.get('field0'), CAP0))
if o.get('cap1') != 1500:
    bad.append('السقفُ لم يُكتب في بابه (%s)' % o.get('cap1'))
if o.get('catP1') != 1500:
    bad.append('خطّةُ البند لم تتبع السقف (%s) — والقارئاتُ القديمة تكذب'
               % o.get('catP1'))
h0, h1 = o.get('held0'), o.get('held1')
if h0 is None or h1 is None:
    bad.append('لم يُقرأ ما تحجزه الخطة')
elif h1 - h0 != 1500 - CAP0:
    bad.append('ما تحجزه الخطةُ تغيّر %s والمنتظَر %d' % (h1 - h0, 1500 - CAP0))
if o.get('cap2') != USED:
    bad.append('قُبل سقفٌ دون مجموع المحافظ (%s بدل %d)' % (o.get('cap2'), USED))

print()
print('النتيجة: ' + ('السقفُ في بابه · والبيتان متّفقان · والخطةُ تتبعه'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
