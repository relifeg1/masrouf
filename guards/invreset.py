# -*- coding: utf-8 -*-
"""لا يُحجز المالُ مرّتين · والتصفيرُ لا يُسقط مُدَّخراً.

يُقاس على حالِ صاحبها كما رآها: هدفُ «استثمار مستمر» ٤٧٠ **موصولٌ**
بمحفظةٍ اسمُها «استثمار مستمر» إيداعُها ٤٧٠، ومعها محفظةٌ ثانية.
والمالُ الحقيقيُّ ٤٧٠ شهرياً لا ٩٤٠.

  ■ **الحجز**: بقالة ١٬٠٠٠ + استثمار ٤٧٠ = **١٬٤٧٠** — لا ١٬٩٤٠.
    فالهدفُ الموصولُ لا يحجز لنفسه: مالُه محجوزٌ في بابه.
  ■ **والتصفير** يُستأذن فيه ويعدّ: كم محفظةً وكم قيمتُها.
  ■ **ولا يسقط مُدَّخرُ الهدف** — يُكتب فيه رقماً ويُفكّ الوصل.
    (وهو عطبٌ وقع قبلُ في البند ١٢٦، فلا يعود.)
  ■ **وحسابُ المصرف يبقى برصيده** — يُفكّ ولا يُحذف. فالمالُ فيه مالُك
    ولو لم تعد المحفظةُ موجودة.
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
SRC = os.environ.get('RS_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 9000, 'extra': 0}, 'wish': [], 'invCap': 470,
    'accts': [{'id': 'ac1', 'n': 'حساب المحفظة', 'bank': 'الراجحي', 'bal': 470,
               'open': 470, 'kind': 'wallet', 'link': 'i:vx', 'log': []}],
    'goals': [{'id': 'gx', 'n': 'استثمار مستمر', 'e': '📈', 'c': '#4C3AE3',
               'mode': 'endless', 'mult': 1, 'target': 0, 'saved': 0,
               'm': 470, 'date': '', 'arch': False, 'inv': 'vx'}],
    'invest': [
        {'id': 'vx', 'n': 'استثمار مستمر', 'e': '📈', 'kind': 'self', 'mng': 'self',
         'type': 'other', 'risk': 'mid', 'track': 'total', 'm': 470,
         'val': 470, 'in': 470, 'zak': True, 'hist': {CURM: 470}, 'mv': []},
        {'id': 'vy', 'n': 'استثماري', 'e': '📊', 'kind': 'auto', 'mng': 'auto',
         'type': 'other', 'risk': 'mid', 'track': 'total', 'm': 0,
         'val': 0, 'in': 0, 'zak': True, 'hist': {}, 'mv': []}]})
for c in st['cats']:
    c['p'] = 1000 if c['k'] == 'grocery' else (470 if c['k'] == 'invest' else 0)
    c['hidden'] = c['k'] not in ('grocery', 'invest')
st['months'] = {CURM: {'items': [], 'dist': {'i:vx': 470}, 'distAt': NOW,
                       'setup': True, 'log': []}}

HELD = 1470     # بقالة ١٬٠٠٠ + استثمار ٤٧٠ — والهدفُ لا يحجز لنفسه
SAVED = 470     # مُدَّخرُ الهدف بعد التصفير

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2200px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={ err: [] };
  fr.contentWindow.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function tab(k, cb){ var b=d.querySelector('[data-tab="'+k+'"]'); if(b) b.click(); setTimeout(cb, 800); }
  tab("plan", function(){
    var t = SAR(d.body.innerText).replace(/\\s+/g," ");
    var m = t.match(/مصروف ([\\d,]+) · أهداف ([\\d,]+)/);
    O.sp = m ? parseInt(m[1].replace(/,/g,""),10) : null;
    O.gl = m ? parseInt(m[2].replace(/,/g,""),10) : null;
    tab("inv", function(){
      var b = d.querySelector("[data-invreset]");
      if(!b){ O.err.push("لا زرَّ تصفير"); done(); return; }
      b.click();
      setTimeout(function(){
        var dlg = d.querySelector(".dlg");
        O.ask = dlg ? dlg.innerText.replace(/\\s+/g," ").slice(0,260) : "";
        O.hasChoice = !!(dlg && dlg.querySelector("select"));
        var go = dlg ? [].slice.call(dlg.querySelectorAll("button")).filter(function(x){
          return /صفِّر/.test(x.textContent); })[0] : null;
        if(!go){ O.err.push("لا زرَّ تنفيذٍ في الحوار"); done(); return; }
        go.click();
        setTimeout(function(){
          var o = S();
          O.inv = (o.invest || []).length;
          var g = (o.goals || []).filter(function(x){ return x.id === "gx"; })[0];
          O.gSaved = g ? g.saved : null;
          O.gArch = g ? !!g.arch : null;
          O.gLink = g ? (g.inv || "") : "?";
          var a = (o.accts || []).filter(function(x){ return x.id === "ac1"; })[0];
          O.acct = a ? a.bal : null;
          O.acctLink = a ? (a.link || "") : "?";
          O.cap = o.invCap;
          var mk = Object.keys(o.months || {})[0];
          O.dist = Object.keys((o.months[mk] || {}).dist || {}).filter(function(x){
            return x.indexOf("i:") === 0; }).length;
          done();
        }, 1200);
      }, 900);
    });
  });
  function done(){ document.title = "R:" + JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_rs.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_rs_%d' % int(time.time())),
     '--window-size=1340,2200', '--dump-dom', BASE + '/_rs.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_rs.html'))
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

m = re.search(r'<title>R:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))

print('  الحجزُ      : مصروف=%s أهداف=%s   (المنتظَر %d و٠)'
      % (o.get('sp'), o.get('gl'), 1000 + 470))
print('  الاستئذانُ  : %s' % (o.get('ask') or '—')[:120])
print('  بعد التصفير: محافظ=%s · مُدَّخرُ الهدف=%s · وصلُه=«%s» · مؤرشف=%s'
      % (o.get('inv'), o.get('gSaved'), o.get('gLink'), o.get('gArch')))
print('  والحساب    : رصيدُه=%s · وصلُه=«%s» · السقف=%s · إيداعاتٌ يتيمة=%s'
      % (o.get('acct'), o.get('acctLink'), o.get('cap'), o.get('dist')))

bad = list(o['err'])
if o.get('sp') != 1000 + 470 or o.get('gl') != 0:
    bad.append('الحجزُ المزدوجُ عاد: مصروف=%s أهداف=%s والمنتظَر %d و٠'
               % (o.get('sp'), o.get('gl'), 1000 + 470))
if not o.get('hasChoice'):
    bad.append('لم يُخيَّر في مصير الأهداف الموصولة')
if o.get('inv') != 0:
    bad.append('بقيت %s محفظةً بعد التصفير' % o.get('inv'))
if o.get('gSaved') != SAVED:
    bad.append('سقط مُدَّخرُ الهدف: %s والمنتظَر %d' % (o.get('gSaved'), SAVED))
if o.get('gArch'):
    bad.append('أُرشف الهدفُ مع أنّ المختار إبقاؤه')
if o.get('gLink'):
    bad.append('بقي الهدفُ موصولاً بمحفظةٍ محذوفة («%s»)' % o.get('gLink'))
if o.get('acct') != 470:
    bad.append('تغيّر رصيدُ الحساب: %s' % o.get('acct'))
if o.get('acctLink'):
    bad.append('بقي الحسابُ موصولاً بمحفظةٍ محذوفة')
if o.get('cap'):
    bad.append('لم يُصفَّر السقفُ الشهريّ (%s)' % o.get('cap'))
if o.get('dist'):
    bad.append('بقيت %s إيداعاتٍ لأوعيةٍ محذوفة' % o.get('dist'))

print()
print('النتيجة: ' + ('لا يُحجز مرّتين · والتصفيرُ لا يُسقط مُدَّخراً'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
