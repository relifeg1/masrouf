# -*- coding: utf-8 -*-
"""حركاتُ الأظرف: تُسحب وتُردّ وتتبعك إلى الشهر القادم — بلا فقدِ ريال.

جُمع فيه ما خطّطتُه في أربعةِ حرّاس، لأنّ القياسات تشترك في الحال
نفسِها وفصلُها يعني بناءَها أربعَ مرّات:

  ■ **`envbulk`** — قائمةٌ واحدة: تُكتب المبالغُ أمام ظرفين ويُترك
    الباقي فارغاً. فالمكتوبُ وحدَه يُسحب، **وما تُرك لا يُمسّ بريال**.
  ■ **`envone`** — المالُ ينتقل ولا يخرج: **مجموعُ أرصدتك لا يتغيّر**
    قبل النقل وبعده — إنّما تحوّل من ظرفٍ إلى ظرف.
  ■ **التراجع** — حركاتُ السحب الواحد تحمل معرّفاً واحداً فتُردّ
    **جملةً**، ويعود كلُّ رقمٍ كما كان.
  ■ **`envmove`** — والحركةُ تدخل الترحيل: يُقاس مجموعُ الشهر القادم
    فيجب أن يكون **ما رُحِّل + خطّةَ الشهر**. ولو نُسي السحبُ لورث
    الأظرفُ كاملةً، فعادت في أوّل الشهر كأنّ السحبَ لم يقع.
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
SRC = os.environ.get('EM_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 9000, 'extra': 0},
           'goals': [], 'wish': [], 'accts': [], 'invest': [], 'carryMode': 'all'})
PLAN = {'grocery': 2000, 'food': 900, 'personal': 400, 'fuel': 700}
for c in st['cats']:
    c['p'] = PLAN.get(c['k'], 0)
    c['hidden'] = c['k'] not in PLAN
st['months'] = {CURM: {
    # مفتاحُ البند في العمليّة `c` لا `k` — والتطبيق يقرؤه
    'items': [{'id': 'x1', 'c': 'grocery', 'a': 100, 't': '', 'd': '%s-02' % CURM}],
    'dist': {}, 'distAt': NOW, 'setup': True, 'log': []}}

TOT0 = 2000 + 900 + 400 + 700 - 100     # مجموعُ الأرصدة قبل السحب
NEED = 1500

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  function ev(cb){ var b=d.querySelector('[data-tab="env"]'); if(b) b.click(); setTimeout(cb, 800); }
  /* مجموعُ أرصدة الأظرف كما تعرضه الشاشة */
  function tot(){
    var out = null;
    [].slice.call(d.querySelectorAll(".ecard")).forEach(function(e){
      if(out === null && /مجموع الأرصدة/.test(e.textContent)){
        var m = SAR(e.innerText).replace(/\\s+/g," ").match(/([\\d,]+) الرصيد/);
        if(m) out = parseInt(m[1].replace(/,/g,""),10);
      }
    });
    return out;
  }
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  ev(function(){
    O.tot0 = tot();
    var bb = d.querySelector("[data-envbulk]");
    if(!bb){ O.err.push("لا زرَّ سحبٍ جماعيّ"); done(); return; }
    bb.click();
    setTimeout(function(){
      var dlg = d.querySelector(".dlg");
      if(!dlg){ O.err.push("حوارُ السحب لم يُفتح"); done(); return; }
      var sel = dlg.querySelector("select");
      if(!sel){ O.err.push("لا حقلَ وجهةٍ في الحوار"); done(); return; }
      O.destName = sel.options[sel.selectedIndex].textContent.trim();
      O.dest = sel.value;
      var nums = [].slice.call(dlg.querySelectorAll('input[type="number"]'));
      var labs = [].slice.call(dlg.querySelectorAll(".f2 label")).map(function(e){
        return e.textContent.trim(); });
      O.rows = nums.length;
      if(nums.length < 3){ O.err.push("قائمةُ الأظرف ناقصة"); done(); return; }
      /* يُكتب في اثنين ويُترك الباقي فارغاً */
      O.wrote = [labs[1], labs[2]];
      nums[0].value = "400";
      nums[0].dispatchEvent(new w.Event("input", { bubbles: true }));
      nums[1].value = "300";
      nums[1].dispatchEvent(new w.Event("input", { bubbles: true }));
      var go = [].slice.call(dlg.querySelectorAll("button")).filter(function(x){
        return /اسحب/.test(x.textContent); })[0];
      if(!go){ O.err.push("لا زرَّ سحب"); done(); return; }
      go.click();
      setTimeout(function(){
        var o = S(), mk = Object.keys(o.months || {})[0];
        var L = (o.months[mk].env || []);
        O.moves = L.length;
        O.refs = L.map(function(x){ return x.ref; }).filter(function(v, i, a){
          return a.indexOf(v) === i; }).length;
        O.outs = Math.round(L.filter(function(x){ return x.kind === "out"; })
          .reduce(function(a,x){ return a + x.a; }, 0));
        O.ins = Math.round(L.filter(function(x){ return x.kind === "back"; })
          .reduce(function(a,x){ return a + x.a; }, 0));
          O.tot1 = tot();
          /* الشهرُ القادم: هل يتبعه النقص؟ */
          var nb = d.querySelector('[data-nav="1"]');
          if(nb) nb.click();
          setTimeout(function(){
            O.totNext = tot();
            var pb = d.querySelector('[data-nav="-1"]');
            if(pb) pb.click();
            setTimeout(function(){
              /* التراجع: يُفتح ظرفٌ ويُضغط زرُّه */
              var card = null;
              [].slice.call(d.querySelectorAll("[data-openenv]")).forEach(function(e){
                if(!card && /بقالة/.test(e.textContent)) card = e; });
              if(!card){ O.err.push("لا بطاقةَ بقالة"); done(); return; }
              card.click();
              setTimeout(function(){
                var u = d.querySelector("[data-envundo]");
                if(!u){ O.err.push("لا زرَّ تراجعٍ في دفتر الظرف"); done(); return; }
                u.click();
                setTimeout(function(){
                  var o2 = S(), mk2 = Object.keys(o2.months || {})[0];
                  O.movesAfter = (o2.months[mk2].env || []).length;
                  O.tot2 = tot();
                  done();
                }, 1100);
              }, 900);
            }, 800);
          }, 800);
        }, 1300);
      }, 900);
  });
  function done(){ document.title = "E:" + JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_em.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%NEED%', str(NEED))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=90000',
     '--user-data-dir=' + os.path.abspath('_em_%d' % int(time.time())),
     '--window-size=1340,2600', '--dump-dom', BASE + '/_em.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_em.html'))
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

m = re.search(r'<title>E:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))

print('  الوجهة        : %s' % o.get('destName'))
print('  كُتب في       : %s' % ' · '.join(o.get('wrote') or []))
print('  خرج=%s دخل=%s · حركات=%s بمعرّفٍ %s'
      % (o.get('outs'), o.get('ins'), o.get('moves'), o.get('refs')))
print('  مجموعُ الأرصدة: %s ← %s   (الشهر القادم %s)'
      % (o.get('tot0'), o.get('tot1'), o.get('totNext')))
print('  بعد التراجع   : %s · الحركاتُ الباقية %s'
      % (o.get('tot2'), o.get('movesAfter')))

bad = list(o['err'])
A1, A2 = 400, 300
if o.get('rows', 0) < 3:
    bad.append('قائمةُ الأظرف ناقصة (%s)' % o.get('rows'))
if o.get('outs') != A1 + A2:
    bad.append('المسحوبُ %s والمكتوبُ %d — أُخذ ما لم يُكتب أو أُهمل ما كُتب'
               % (o.get('outs'), A1 + A2))
if o.get('ins') != A1 + A2:
    bad.append('ما دخل ظرفَ الوجهة %s والمنتظَر %d' % (o.get('ins'), A1 + A2))
if o.get('moves') != 3:
    bad.append('الحركاتُ %s والمنتظَر ٣ (سحبان وإيداع)' % o.get('moves'))
if o.get('refs') != 1:
    bad.append('حركاتُ النقل الواحد لا تحمل معرّفاً واحداً (%s)' % o.get('refs'))
if o.get('tot0') != TOT0:
    bad.append('مجموعُ الأرصدة قبل النقل %s والمنتظَر %d' % (o.get('tot0'), TOT0))
if o.get('tot0') != o.get('tot1'):
    bad.append('تغيّر مجموعُ أرصدتك بالنقل (%s ← %s) — والمالُ ينتقل ولا يخرج'
               % (o.get('tot0'), o.get('tot1')))
NEXT = 4000
if o.get('totNext') is not None and o.get('tot1') is not None:
    want = o['tot1'] + NEXT
    if o['totNext'] != want:
        bad.append('الشهرُ القادم %s والمنتظَر %d (مُرحَّل %s + خطّة %d)'
                   % (o['totNext'], want, o['tot1'], NEXT))
if o.get('movesAfter') != 0:
    bad.append('التراجعُ لم يردّ الحركاتِ جملةً (بقي %s)' % o.get('movesAfter'))
if o.get('tot2') != o.get('tot0'):
    bad.append('التراجعُ لم يُعد المجموع (%s ← %s)' % (o.get('tot2'), o.get('tot0')))

print()
print('النتيجة: ' + ('تُسحب وتُردّ وتتبعك — بلا فقدِ ريال'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
