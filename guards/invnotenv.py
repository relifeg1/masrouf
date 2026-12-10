# -*- coding: utf-8 -*-
"""الاستثمارُ ليس ظرفاً — ولم ينقص من الحساب ريال.

الظرفُ مالٌ تصرفه حتى ينفد، والاستثمارُ مالٌ تتركه لينمو. فخروجُه من
الأظرف صوابٌ في المعنى — لكنّ الخطر أن يخرج من **الحساب** معه.

فيُقاس الاثنان على حالٍ واحدة: بنودٌ ظاهرةٌ خطّتُها ١٬٧٠٠ وسقفُ
استثمارٍ ١٬٢٠٠ ومحافظُ مجموعُها ٩٠٠.

  ■ لا يظهر «استثمار» في شاشة الأظرف
  ■ ولا في بطاقات أظرف اللوحة
  ■ وتبقى بقيّةُ البنود كلُّها ظاهرةً — فالمُرشِّحُ يُقصي واحداً لا أكثر
  ■ و**ما تحجزه الخطةُ ١٬٧٠٠ + ١٬٢٠٠ = ٢٬٩٠٠** كما كان قبل الإقصاء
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
SRC = os.environ.get('NE_SRC', 'beta/index.html')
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
         'type': 'stock', 'risk': 'high', 'track': 'total', 'm': 600,
         'val': 5000, 'in': 5000, 'zak': True, 'hist': {CURM: 5000}, 'mv': []},
        {'id': 'v2', 'n': 'صندوق', 'e': '🏦', 'kind': 'auto', 'mng': 'auto',
         'type': 'fund', 'risk': 'low', 'track': 'total', 'm': 300,
         'val': 3000, 'in': 3000, 'zak': True, 'hist': {CURM: 3000}, 'mv': []}]})
PLAN = {'grocery': 1200, 'fuel': 500, 'invest': 1200}
for c in st['cats']:
    c['p'] = PLAN.get(c['k'], 0)
    c['hidden'] = c['k'] not in PLAN
st['months'] = {CURM: {
    'items': [{'id': 'x1', 'k': 'grocery', 'a': 200, 'n': '', 'd': 3}],
    'dist': {}, 'distAt': NOW, 'setup': True, 'log': []}}

SHOWN = 2          # البنودُ الظاهرةُ غيرَ الاستثمار
HELD = 1700 + 1200 # ما تحجزه الخطة

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={ err: [] };
  fr.contentWindow.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function tab(k, cb){ var b=d.querySelector('[data-tab="'+k+'"]'); if(b) b.click(); setTimeout(cb, 800); }
  tab("env", function(){
    O.env = [].slice.call(d.querySelectorAll(".ecard .etx b")).map(function(e){
      return e.textContent.replace(/\\s+/g, " ").trim(); });
    tab("dash", function(){
      O.dash = [].slice.call(d.querySelectorAll(".env")).map(function(e){
        return e.textContent.replace(/\\s+/g, " ").trim(); });
      tab("plan", function(){
        var t = SAR(d.body.innerText).replace(/\\s+/g, " ");
        var m = t.match(/مصروف ([\\d,]+)/);
        O.held = m ? parseInt(m[1].replace(/,/g, ""), 10) : null;
        document.title = "N:" + JSON.stringify(O);
      });
    });
  });
};
</script></body>"""

io.open(os.path.join(ROOT, '_ne.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_ne_%d' % int(time.time())),
     '--window-size=1340,2400', '--dump-dom', BASE + '/_ne.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_ne.html'))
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

m = re.search(r'<title>N:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))


def has_inv(lst):
    return any('استثمار' in x for x in (lst or []))


env = [x for x in (o.get('env') or []) if 'مجموع' not in x]
print('  أظرفُ الشاشة : %s' % ' | '.join(env))
print('  أظرفُ اللوحة : %s' % ' | '.join(
    [x[:16] for x in (o.get('dash') or []) if 'مجموع' not in x]))
print('  تحجز الخطةُ  : %s   (المنتظَر %d)' % (o.get('held'), HELD))

bad = list(o['err'])
if has_inv(o.get('env')):
    bad.append('الاستثمارُ ما زال ظرفاً في شاشة الأظرف')
if has_inv(o.get('dash')):
    bad.append('الاستثمارُ ما زال ظرفاً في اللوحة')
if len(env) < SHOWN:
    bad.append('أُقصي أكثرُ من الاستثمار: بقي %d من %d بنداً' % (len(env), SHOWN))
if o.get('held') != HELD:
    bad.append('ما تحجزه الخطةُ %s والمنتظَر %d — نقص الحسابُ بخروجه'
               % (o.get('held'), HELD))

print()
print('النتيجة: ' + ('ليس ظرفاً · ولم ينقص من الحساب ريال'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
