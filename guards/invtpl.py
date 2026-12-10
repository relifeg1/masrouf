# -*- coding: utf-8 -*-
"""من قصد الاستثمارَ من باب الأهداف وصل إلى محفظة — لا إلى هدفٍ يشبهها.

كان في الأهداف الجاهزة سطرٌ «استثمار مستمر»: هدفٌ اسمُه مكان. من ضغطه
ظنّ أنّه بدأ يستثمر وهو لم يبدأ — مالُه رقمٌ لا قيمةَ له ولا ربحَ ولا
زكاة. وهذا حارسُ ألّا يعود.

يُقاس على حالٍ فارغة:

  ■ لا يبقى في القوالب سطرٌ اسمُه «استثمار مستمر»
  ■ وفيها سطرُ محفظة
  ■ وضغطُه يفتح حوارَ المحفظة وينقل إلى شاشتها
  ■ وإتمامُه **يزيد المحافظَ ولا يزيد الأهداف** — وهو لبُّ الأمر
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
SRC = os.environ.get('TPL_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 12000, 'extra': 0},
           'goals': [], 'wish': [], 'accts': [], 'invest': []})
for c in st['cats']:
    c['hidden'] = c['k'] not in ('grocery', 'fuel')
    c['p'] = 1000 if c['k'] == 'grocery' else (400 if c['k'] == 'fuel' else 0)
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  var t=d.querySelector('[data-tab="plan"]'); if(t) t.click();
  setTimeout(function(){
    var b=d.querySelector("[data-addgoal]");
    if(!b){ O.err.push("لا زرَّ هدفٍ جديد"); done(); return; }
    b.click();
    setTimeout(function(){
      O.rows = [].slice.call(d.querySelectorAll(".dlist li")).map(function(e){
        return e.textContent.replace(/\\s+/g," ").trim(); });
      var wb = d.querySelector('[data-gtpl="inv"]');
      if(!wb){ O.err.push("لا سطرَ استثمارٍ في القوالب"); done(); return; }
      wb.click();
      setTimeout(function(){
        O.tab = (d.querySelector(".subtabs button.on") || d.querySelector(".nav button.on") || {}).textContent || "";
        O.dlg = (d.body.innerText.indexOf("محفظةُ استثمارٍ جديدة") >= 0);
        var ins = [].slice.call(d.querySelectorAll(".dlg input"));
        if(ins.length < 2){ O.err.push("حوارُ المحفظة لم يُفتح"); done(); return; }
        ins[0].value = "محفظةُ الحارس";
        ins[0].dispatchEvent(new w.Event("input", { bubbles: true }));
        ins[1].value = "250";
        ins[1].dispatchEvent(new w.Event("input", { bubbles: true }));
        var ok = [].slice.call(d.querySelectorAll(".dlg button")).filter(function(x){
          return /أضف/.test(x.textContent); })[0];
        if(!ok){ O.err.push("لا زرَّ إضافة"); done(); return; }
        ok.click();
        setTimeout(done, 1200);
      }, 800);
    }, 800);
  }, 1100);
  function done(){
    var o = S();
    O.goals = (o.goals || []).map(function(g){ return g.n; });
    O.invest = (o.invest || []).map(function(v){ return v.n + ":" + v.m; });
    document.title = "T:" + JSON.stringify(O);
  }
};
</script></body>"""

io.open(os.path.join(ROOT, '_tpl.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_tpl_%d' % int(time.time())),
     '--window-size=1340,2000', '--dump-dom', BASE + '/_tpl.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_tpl.html'))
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

m = re.search(r'<title>T:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))

print('  القوالب : %s' % ' | '.join(o.get('rows') or []))
print('  بعد الضغط: تبويب=%s · حوارُ المحفظة=%s'
      % ((o.get('tab') or '?').strip(), 'نعم' if o.get('dlg') else 'لا'))
print('  الأهداف : %s' % (' | '.join(o.get('goals') or []) or '—'))
print('  المحافظ : %s' % (' | '.join(o.get('invest') or []) or '—'))

bad = list(o['err'])
rows = ' '.join(o.get('rows') or [])
if 'استثمار مستمر' in rows:
    bad.append('عاد قالبُ «استثمار مستمر» — هدفٌ اسمُه مكان')
if 'محفظة' not in rows:
    bad.append('لا سطرَ محفظةٍ في القوالب — فمن قصد الاستثمارَ هنا لم يجد باباً')
if not o.get('dlg'):
    bad.append('ضغطُ السطر لم يفتح حوارَ المحفظة')
if 'الاستثمار' not in (o.get('tab') or ''):
    bad.append('لم يُنقل إلى شاشة الاستثمار (بقي في %s)' % (o.get('tab') or '?').strip())
inv = o.get('invest') or []
if not [x for x in inv if x.startswith('محفظةُ الحارس')]:
    bad.append('لم تُنشأ المحفظة')
if o.get('goals'):
    bad.append('أُنشئ هدفٌ مع أنّ المقصود محفظة: %s' % ' | '.join(o['goals']))

print()
print('النتيجة: ' + ('من قصد الاستثمارَ وصل محفظةً لا هدفاً'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
