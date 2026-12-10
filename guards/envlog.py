# -*- coding: utf-8 -*-
"""السجلّان: العمليّةُ تقول أين وضعت بندَها · وسجلُّ الأظرف في ذيل صفحته.

  ■ **العمليّةُ كالقيد**: «كان ← صار» محسوبةً على **البند**، مرتَّبةً
    بالوقت. فمن صرف ستَّ مرّاتٍ من البقالة قرأ سُلّماً متّصلاً، لا ستَّ
    مبالغ لا يعرف موضعَها.
  ■ **وسجلُّ الأظرف بآلة سجلِّ المتابعة**: أبوابٌ تُصفّي · ورؤوسُ
    أيّامٍ · وصفحاتٌ عشرُ حركاتٍ أو يوما نقل.
  ■ **وموضعُه آخرُ الصفحة** — بعد «أهدافك وادخارك» لا قبلَها.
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
SRC = os.environ.get('EL_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
D = 86400000

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 9000, 'extra': 0}, 'wish': [], 'accts': [],
           'invest': [], 'carryMode': 'all',
           'goals': [{'id': 'g1', 'n': 'صندوق الطوارئ', 'e': '🛟', 'c': '#3b82f6',
                      'm': 500, 'tg': 20000, 'saved': 4000}]})
PLAN = {'grocery': 2000, 'food': 900, 'personal': 400, 'fuel': 700}
for c in st['cats']:
    c['p'] = PLAN.get(c['k'], 0)
    c['hidden'] = c['k'] not in PLAN

# أربعَ عشرةَ حركةً على أربعةِ أيّام: خمسُ نقلاتٍ وخمسُ سحباتٍ وأربعُ إضافات
env = []
for i in range(14):
    t = NOW - (i // 4) * D - i * 60000
    if i % 3 == 0:
        ref = 'r%d' % i
        env.append({'id': 'a%d' % i, 'k': 'fuel', 'kind': 'out', 'a': 50 + i,
                    'n': 'نقلٌ للبقالة', 't': t, 'ref': ref, 'to': 'grocery'})
        env.append({'id': 'b%d' % i, 'k': 'grocery', 'kind': 'back', 'a': 50 + i,
                    'n': 'نقلٌ للبقالة', 't': t, 'ref': ref})
    elif i % 3 == 1:
        env.append({'id': 'c%d' % i, 'k': 'personal', 'kind': 'out',
                    'a': 30 + i, 'n': 'سحبٌ للطوارئ', 't': t})
    else:
        env.append({'id': 'd%d' % i, 'k': 'food', 'kind': 'back',
                    'a': 20 + i, 'n': 'أعدتُ الفائض', 't': t})

# ستُّ عمليّاتٍ في البقالة — سُلّمُها ٦٠ ثمّ ٧٠ … إلى ١١٠، والأحدثُ أوّلاً
items = [{'id': 'it%d' % i, 'c': 'grocery', 'a': 60 + i * 10,
          't': 'قهوة' if i % 2 else '', 'd': '%s-0%d' % (CURM, i + 1),
          'at': NOW - (i // 3) * D - i * 120000} for i in range(6)]
# المجموعُ التراكميُّ بترتيب الوقت (الأقدمُ أوّلاً): it5 … it0
ASC = sorted(items, key=lambda x: x['at'])
STEPS, run = {}, 0
for it in ASC:
    STEPS[it['id']] = [run, run + it['a']]
    run += it['a']

st['months'] = {CURM: {'items': items, 'env': env, 'dist': {}, 'distAt': NOW,
                       'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:3400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={ err: [] };
  fr.contentWindow.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  function tab(n, cb){ var b=d.querySelector('[data-tab="'+n+'"]'); if(b) b.click();
    setTimeout(cb, 1000); }
  tab("spend", function(){
    /* كلُّ عمليّةٍ: كان ← صار، مقروءةً من سطرها */
    O.steps = {};
    [].slice.call(d.querySelectorAll(".lgr.itr")).forEach(function(r){
      var id = r.getAttribute("data-edit");
      var nn = [].slice.call(r.querySelectorAll(".lgmv .lgn b")).map(function(b){
        return parseFloat(SAR(b.textContent||"").replace(/[,\\s]/g,"")) || 0; });
      if(id) O.steps[id] = nn;
    });
    /* والدفترُ الجديد جدولٌ: «الرصيد بعده» لكلِّ عمليّة — يُقاس به السُّلّمُ أيضاً */
    O.after = {};
    [].slice.call(d.querySelectorAll(".nx-tbl tr[data-edit]")).forEach(function(r){
      var tds = r.querySelectorAll("td");
      var v = parseFloat(SAR((tds[5] && tds[5].textContent) || "").replace(/[,\s‎−−]/g,""));
      var neg = /[−−-]/.test(SAR((tds[5] && tds[5].textContent) || ""));
      if(!isNaN(v)) O.after[r.getAttribute("data-edit")] = neg ? -v : v;
    });
    O.why = (function(){
      var e = d.querySelector(".lgr.itr .nm .why");
      return e ? e.textContent.replace(/\\s+/g," ").trim() : ""; })();
    tab("env", function(){
      O.order = [].slice.call(d.querySelectorAll(".sec h2")).map(function(x){
        return x.textContent.trim(); });
      O.fils = [].slice.call(d.querySelectorAll("[data-envfil]")).map(function(x){
        return x.innerText.replace(/\\s+/g," ").trim(); });
      O.pager = !!d.querySelector(".lgpg [data-envpg]");
      O.days  = [].slice.call(d.querySelectorAll(".envlog .subh .mn")).length;
      O.rows0 = [].slice.call(d.querySelectorAll(".envlog .row")).length;
      /* بابُ «النقل» وحدَه: خمسُ حركات */
      var mv = null;
      [].slice.call(d.querySelectorAll("[data-envfil]")).forEach(function(x){
        if(x.getAttribute("data-envfil") === "mv") mv = x; });
      if(!mv){ O.err.push("لا بابَ نقل"); document.title="L:"+JSON.stringify(O); return; }
      mv.click();
      setTimeout(function(){
        O.rowsMv = [].slice.call(d.querySelectorAll(".envlog .row")).length;
        /* وكلُّها نقلٌ: سهمُ الاتّجاهين */
        O.allMv = [].slice.call(d.querySelectorAll(".envlog .row .ic"))
          .every(function(i){ return i.textContent.trim() === "\\u21c4"; });
        /* ثمّ «أظهِر كلَّ حركات الشهر» بعد رجوعٍ للكلّ */
        var all = d.querySelector("[data-envall]");
        if(!all){ document.title="L:"+JSON.stringify(O); return; }
        all.click();
        setTimeout(function(){
          O.rowsAll = [].slice.call(d.querySelectorAll(".envlog .row")).length;
          document.title="L:"+JSON.stringify(O);
        }, 900);
      }, 900);
    });
  });
};
</script></body>"""

io.open(os.path.join(ROOT, '_el.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_el_%d' % int(time.time())),
     '--window-size=1300,3400', '--dump-dom', BASE + '/_el.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_el.html'))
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

m = re.search(r'<title>L:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
o = json.loads(m.group(1))

print('  سُلّمُ العمليّات : %s' % json.dumps(o.get('steps'), ensure_ascii=False))
print('  سببٌ بجانب الاسم: %s' % (o.get('why') or '—'))
print('  ترتيبُ الأقسام  : %s' % ' ‹ '.join(o.get('order') or []))
print('  أبوابُ السجلّ   : %s' % ' · '.join(o.get('fils') or []))
print('  صفوف: كلّ=%s · نقل=%s · الكلُّ دفعةً=%s · رؤوسُ أيّام=%s · تقليب=%s'
      % (o.get('rows0'), o.get('rowsMv'), o.get('rowsAll'), o.get('days'),
         o.get('pager')))

bad = list(o['err'])
got = o.get('steps') or {}
aft = o.get('after') or {}
# في الجدول: الرصيدُ بعد العمليّة + ما صار عليه البندُ = ثابتٌ (متاحُ البند)
base = set(round(aft[i] + STEPS[i][1], 2) for i in aft if i in STEPS)
if len(base) > 1:
    bad.append('«الرصيد بعده» لا يتّسق مع ترتيب الوقت: %s' % sorted(base))
for it in items:
    want = STEPS[it['id']]
    have = got.get(it['id'])
    if have is None and it['id'] in aft:
        continue
    if have is None:
        bad.append('عمليّةٌ بلا سطر: %s' % it['id'])
    elif [int(x) for x in have] != want:
        bad.append('سُلّمُ %s %s والمنتظَر %s — «كان ← صار» تُقاس على البند'
                   % (it['id'], have, want))
        break
if 'قهوة' not in (o.get('why') or ''):
    bad.append('السببُ لا يظهر بجانب الاسم (%r)' % o.get('why'))
order = o.get('order') or []
if 'سجلُّ أرصدة البنود' not in order:
    bad.append('لا سجلَّ للأظرف في صفحتها')
elif order.index('سجلُّ أرصدة البنود') != len(order) - 1:
    bad.append('سجلُّ الأظرف ليس آخرَ الصفحة: %s' % ' ‹ '.join(order))
if len(o.get('fils') or []) != 4:
    bad.append('أبوابُ التصفية %s والمنتظَر أربعة' % (o.get('fils'),))
if not o.get('pager'):
    bad.append('لا تقليبَ صفحاتٍ في سجلّ الأظرف — وأربعَ عشرةَ حركةً فيه')
if o.get('rows0') and o['rows0'] >= 14:
    bad.append('الصفحةُ الأولى تعرض %s حركةً — لا صفحاتِ فيها' % o['rows0'])
# بابُ النقل خمسُ حركاتٍ على أربعةِ أيّام — فصفحتُه الأولى ثلاثٌ لا خمس
if o.get('rowsMv') != 3:
    bad.append('صفحةُ باب النقل الأولى %s والمنتظَر ٣ (يوما نقلٍ ثمّ قطع)'
               % o.get('rowsMv'))
if o.get('rowsMv') and not o.get('allMv'):
    bad.append('بابُ النقل يخلط غيرَ النقل')
if o.get('rowsAll') != 5:
    bad.append('«أظهِر الكلّ» في بابٍ مصفّى عرض %s والمنتظَر ٥ (بابُه باقٍ)'
               % o.get('rowsAll'))
if not o.get('days'):
    bad.append('لا رؤوسَ أيّامٍ في سجلّ الأظرف')

print()
print('النتيجة: ' + ('السُّلّمُ متّصلٌ · والسجلُّ في ذيله'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
