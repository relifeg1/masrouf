# -*- coding: utf-8 -*-
"""أرقامُ الاستثمار في دفتر السنة: لا قبل الخطة، ولا مرّتين.

رآهما صاحبُها: ٤٧٠ في يناير وخطّتُه بدأت في سبتمبر · و٩٤٠ صرفاً وقد
أودع ٤٧٠.

يُقاس على حالٍ فيها محفظةٌ إيداعُها ٤٧٠، وخطّةٌ تبدأ هذا الشهر،
**وعمليّةٌ قديمةٌ ٤٧٠ في بند الاستثمار** — وهي أثرُ البابِ الثاني الذي
أُقفل:

  ■ خطّةُ الاستثمار **صفرٌ** في الأشهر التي قبل بدء خطّتك
  ■ وخطّتُه ٤٧٠ في شهر الخطة — كبقيّة البنود
  ■ **وصرفُه ٤٧٠ لا ٩٤٠**: الإيداعُ مصدرُه الوحيد
  ■ وبقيّةُ البنود لم تتغيّر بهذا كلِّه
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
SRC = os.environ.get('IY_SRC', 'beta/index.html')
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
    'income': {'salary': 9000, 'extra': 0}, 'wish': [], 'goals': [],
    'accts': [], 'invCap': 470, 'year': CURM[:4],
    'invest': [{'id': 'vx', 'n': 'محفظتي', 'e': '📈', 'kind': 'self', 'mng': 'self',
                'type': 'other', 'risk': 'mid', 'track': 'total', 'm': 470,
                'val': 470, 'in': 470, 'zak': True, 'hist': {CURM: 470}, 'mv': []}]})
for c in st['cats']:
    c['p'] = 1000 if c['k'] == 'grocery' else (470 if c['k'] == 'invest' else 0)
    c['hidden'] = c['k'] not in ('grocery', 'invest')
st['months'] = {CURM: {
    'items': [
        {'id': 'g1', 'c': 'grocery', 'a': 300, 't': '', 'd': CURM + '-03'},
        # أثرُ البابِ الثاني: عمليّةٌ في بند الاستثمار — كانت تُعدّ فوق الإيداع
        {'id': 'i1', 'c': 'invest', 'a': 470, 't': 'إدخال سريع', 'q': True,
         'd': CURM + '-01'}],
    'dist': {'i:vx': 470}, 'distAt': NOW, 'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1500px;height:2400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={ err: [] };
  fr.contentWindow.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  /* صفٌّ في جدول الدفتر: القيمُ بالترتيب من يناير */
  function ledRow(name){
    var out = null;
    [].slice.call(d.querySelectorAll(".ledger tbody tr")).forEach(function(tr){
      var cn = tr.querySelector(".cn");
      if(!out && cn && cn.textContent.indexOf(name) >= 0){
        out = [].slice.call(tr.querySelectorAll("td")).slice(1, 13).map(function(td){
          var inp = td.querySelector("input");
          var t = inp ? inp.value : td.textContent.trim();
          t = (t || "").replace(/[,·\\s]/g, "");
          return t === "" ? 0 : (parseFloat(t) || 0);
        });
      }
    });
    return out;
  }
  function mode(m, cb){
    /* الدفترُ يُفتح للتصحيح منذ ٣٠ أكتوبر ٢٠٢٦ — يُفتح أوّلاً */
    var o = d.querySelector('[data-ledopen]');
    if(o && !d.querySelector('[data-ledmode]')) o.click();
    var b = d.querySelector('[data-ledmode="' + m + '"]');
    if(b) b.click();
    setTimeout(cb, 800);
  }
  var t = d.querySelector('[data-tab="year"]'); if(t) t.click();
  setTimeout(function(){
    mode("plan", function(){
      O.plan = ledRow("استثمار");
      O.planGro = ledRow("بقالة");
      mode("spend", function(){
        O.spend = ledRow("استثمار");
        O.spendGro = ledRow("بقالة");
        /* الخانةُ تُكتب — وما يُكتب فيها يصل المحفظة لا البند */
        var inp = null;
        [].slice.call(d.querySelectorAll(".ledger tbody tr")).forEach(function(tr){
          var cn = tr.querySelector(".cn");
          if(cn && cn.textContent.indexOf("استثمار") >= 0 && !inp){
            var tds = [].slice.call(tr.querySelectorAll("td")).slice(1, 13);
            inp = tds[%CUR%] ? tds[%CUR%].querySelector("input") : null;
          }
        });
        O.editable = !!inp;
        if(inp){
          inp.value = "600";
          inp.dispatchEvent(new fr.contentWindow.Event("change", { bubbles: true }));
        }
        setTimeout(function(){
          var o2 = {}; try{ o2 = JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
          var mk2 = Object.keys(o2.months || {})[0];
          O.dist = ((o2.months[mk2] || {}).dist || {})["i:vx"];
          O.items = ((o2.months[mk2] || {}).items || []).filter(function(x){
            return x.c === "invest"; }).length;
          O.spend2 = ledRow("استثمار");
          document.title = "I:" + JSON.stringify(O);
        }, 1100);
      });
    });
  }, 1200);
};
</script></body>"""

io.open(os.path.join(ROOT, '_iy.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%CUR%', str(int(CURM[5:]) - 1))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_iy_%d' % int(time.time())),
     '--window-size=1560,2400', '--dump-dom', BASE + '/_iy.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_iy.html'))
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

m = re.search(r'<title>I:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
o = json.loads(m.group(1))

CUR = int(CURM[5:]) - 1          # فهرسُ شهر الخطة
print('  خطّةُ الاستثمار : %s' % o.get('plan'))
print('  صرفُ الاستثمار  : %s' % o.get('spend'))
print('  خطّةُ البقالة   : %s' % o.get('planGro'))
print('  الخانةُ تُكتب   : %s' % o.get('editable'))
print('  بعد كتابة ٦٠٠  : إيداعُ المحفظة=%s · عمليّاتٌ في البند=%s · الصفّ=%s'
      % (o.get('dist'), o.get('items'), (o.get('spend2') or [None])[int(CURM[5:]) - 1]
         if o.get('spend2') else None))

bad = list(o['err'])
pl, sp = o.get('plan'), o.get('spend')
if not pl or not sp:
    bad.append('لم يُقرأ صفُّ الاستثمار من الدفتر')
else:
    before = [pl[i] for i in range(CUR)]
    if any(before):
        bad.append('خطّةُ الاستثمار تظهر قبل بدء خطّتك: %s' % before)
    if pl[CUR] != 470:
        bad.append('خطّةُ الاستثمار في شهر الخطة %s والمنتظَر 470' % pl[CUR])
    if sp[CUR] != 470:
        bad.append('صرفُ الاستثمار %s والمنتظَر 470 — الإيداعُ مصدرُه الوحيد'
                   % sp[CUR])
gro = o.get('planGro')
if gro and gro[CUR] != 1000:
    bad.append('تغيّرت بقيّةُ البنود: البقالة %s' % gro[CUR])
if not o.get('editable'):
    bad.append('خانةُ صرف الاستثمار لا تُكتب — وصاحبُها يعدّل من السنة')
if o.get('dist') != 600:
    bad.append('ما كُتب في الخانة لم يصل المحفظة (%s والمنتظَر 600)' % o.get('dist'))
# الحالُ المبذورةُ فيها عمليّةٌ قديمةٌ واحدة — والشرطُ ألّا تُصنع جديدة
if o.get('items') != 1:
    bad.append('عمليّاتُ بند الاستثمار %s والمنتظَر ١ (القديمةُ وحدَها) — '
               'صُنع بابٌ ثانٍ للرقم' % o.get('items'))
sp2 = o.get('spend2')
if sp2 and sp2[int(CURM[5:]) - 1] != 600:
    bad.append('الصفُّ بعد الكتابة %s والمنتظَر 600' % sp2[int(CURM[5:]) - 1])

print()
print('النتيجة: ' + ('لا قبل الخطة ولا مرّتين'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
