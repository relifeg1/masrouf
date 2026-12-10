# -*- coding: utf-8 -*-
"""البندُ يملك الرقمَ والهدفُ يقرؤه — ولا يُحجز المالُ مرّتين.

القاعدةُ التي اختارها صاحبُها: تكتب الرقمَ في البند، فيقرؤه الهدفُ
قسطاً له. وخطرُها الوحيدُ أن يُجمع الرقمان فيخرج من الراتب ضعفُ ما
تريد.

يُقاس على بند «عائلة» خطّتُه ٥٠٠ وهدفٍ قسطُه ٩٠٠:

  ■ قبل الوصل: البندُ ٥٠٠ في المصروف · والهدفُ ٩٠٠ في الأهداف
  ■ والوصلُ **يُستأذن فيه بالرقم** — لا يمضي صامتاً
  ■ وبعده: قسطُ الهدف ٥٠٠ (يقرأ من بنده) · والأهدافُ **صفر** في الخطة
  ■ **وما تحجزه الخطةُ ينقص بقدر قسط الهدف القديم بالضبط** — لا أكثر
    ولا أقلّ. فالبندُ كان محجوزاً قبلُ وبعدُ.
  ■ ومُدَّخرُه صار رصيدَ ظرفه لا رقمَه المكتوب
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
SRC = os.environ.get('CG_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 15000, 'extra': 0}, 'wish': [], 'accts': [], 'invest': [],
    'goals': [{'id': 'g1', 'n': 'سيّارة', 'e': '🚗', 'c': '#0F7355',
               'mode': 'target', 'mult': 0, 'target': 60000, 'saved': 12000,
               'm': 900, 'date': '', 'arch': False}]})
PLAN = {'grocery': 1000, 'family': 500}
for c in st['cats']:
    c['p'] = PLAN.get(c['k'], 0)
    c['hidden'] = c['k'] not in PLAN
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

GM0 = 900     # قسطُ الهدف قبل الوصل
FAM = 500     # خطّةُ البند

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function toPlan(cb){ var b=d.querySelector('[data-tab="plan"]'); if(b) b.click(); setTimeout(cb, 800); }
  /* ما تحجزه الخطةُ كلُّه: مصروف + أهداف */
  function held(){
    var t = SAR(d.body.innerText).replace(/\\s+/g, " ");
    var m = t.match(/مصروف ([\\d,]+) · أهداف ([\\d,]+)/);
    if(!m) return null;
    return { sp: parseInt(m[1].replace(/,/g,""),10),
             gl: parseInt(m[2].replace(/,/g,""),10) };
  }
  toPlan(function(){
    O.h0 = held();
    /* يُفتح بندُ «عائلة» ثمّ حوارُ تعديله */
    var rows = [].slice.call(d.querySelectorAll(".ptab"));
    var fam = null;
    rows.forEach(function(e){ if(!fam && /عائلة/.test(e.textContent)) fam = e; });
    if(!fam){ O.err.push("لا صفَّ لبند عائلة"); done(); return; }
    fam.click();
    setTimeout(function(){
      var eb = d.querySelector("[data-cedit]");
      if(!eb){ O.err.push("لا زرَّ تعديلٍ للبند"); done(); return; }
      eb.click();
      setTimeout(function(){
        var sels = [].slice.call(d.querySelectorAll(".dlg select"));
        var gs = null;
        sels.forEach(function(x){
          [].slice.call(x.options).forEach(function(o){
            if(/سيّارة/.test(o.textContent)) gs = x; }); });
        if(!gs){ O.err.push("لا حقلَ وصلٍ بهدف في حوار البند"); done(); return; }
        var val = "";
        [].slice.call(gs.options).forEach(function(o){
          if(/سيّارة/.test(o.textContent)) val = o.value; });
        gs.value = val;
        gs.dispatchEvent(new w.Event("change", { bubbles: true }));
        var ok = [].slice.call(d.querySelectorAll(".dlg button")).filter(function(x){
          return /احفظ/.test(x.textContent); })[0];
        if(!ok){ O.err.push("لا زرَّ حفظ"); done(); return; }
        ok.click();
        setTimeout(function(){
          /* الاستئذانُ يجب أن يظهر — والوصلُ يغيّر ما يخرج من الراتب */
          var dlg = d.querySelector(".dlg");
          O.asked = !!dlg;
          O.askTxt = dlg ? dlg.innerText.replace(/\\s+/g," ") : "";
          var yes = dlg ? [].slice.call(dlg.querySelectorAll("button")).filter(function(x){
            return /أوصِلهما/.test(x.textContent); })[0] : null;
          if(!yes){ O.err.push("لم يُستأذن قبل الوصل"); done(); return; }
          yes.click();
          setTimeout(function(){
            toPlan(function(){
              O.h1 = held();
              var o = {}; try{ o = JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
              var fc = (o.cats||[]).filter(function(c){ return c.k === "family"; })[0];
              O.link = fc ? (fc.goal || "") : "?";
              done();
            });
          }, 900);
        }, 900);
      }, 900);
    }, 800);
  });
  function done(){ document.title = "G:" + JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_cg.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_cg_%d' % int(time.time())),
     '--window-size=1340,2400', '--dump-dom', BASE + '/_cg.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_cg.html'))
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

m = re.search(r'<title>G:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))

h0, h1 = o.get('h0'), o.get('h1')
print('  قبل الوصل : مصروف=%s أهداف=%s' % (h0 and h0['sp'], h0 and h0['gl']))
print('  الاستئذان : %s' % (o.get('askTxt') or '—')[:120])
print('  ذيلُه     : %s' % (o.get('askTxt') or '')[-110:])
print('  بعد الوصل : مصروف=%s أهداف=%s · الوصل=%s'
      % (h1 and h1['sp'], h1 and h1['gl'], o.get('link')))

bad = list(o['err'])
if not h0 or not h1:
    bad.append('لم يُقرأ ما تحجزه الخطة')
else:
    if h0['gl'] != GM0:
        bad.append('قسطُ الهدف قبل الوصل %d والمنتظَر %d' % (h0['gl'], GM0))
    if h1['gl'] != 0:
        bad.append('الهدفُ ما زال يحجز لنفسه بعد الوصل (%d) — المالُ محجوزٌ مرّتين'
                   % h1['gl'])
    if h1['sp'] != h0['sp']:
        bad.append('خطّةُ المصروف تغيّرت بالوصل (%d ← %d) ولا ينبغي'
                   % (h0['sp'], h1['sp']))
    drop = (h0['sp'] + h0['gl']) - (h1['sp'] + h1['gl'])
    if drop != GM0:
        bad.append('ما تحجزه الخطةُ نقص %d والمنتظَر %d بالضبط' % (drop, GM0))
if not o.get('asked'):
    bad.append('الوصلُ مضى صامتاً — وهو يغيّر ما يخرج من راتبك')
if o.get('link') != 'g1':
    bad.append('الوصلُ لم يُكتب في البند (%s)' % o.get('link'))
if o.get('askTxt') and ('بـ' + '900') not in o['askTxt'].replace(',', ''):
    bad.append('الاستئذانُ لم يقل الرقمَ الصحيح — القياسُ يقول %d' % GM0)

print()
print('النتيجة: ' + ('البندُ يملك والهدفُ يقرأ · ولا يُحجز مرّتين · ويُستأذن بالرقم'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
