# -*- coding: utf-8 -*-
"""سببُ الدخل يُكتب ويُقرأ — والراتبُ يُستبدل والإضافيُّ يُضاف.

طلب صاحبُها زرَّ سببِ الصرف نفسَه للراتب والدخل الإضافيّ. ولكلٍّ فعلٌ
يخصّه، ولا يُخيَّر فيه:

  ■ الزرُّ موجودٌ بجانب الحقلين **في شاشة المصروف وفي الخطة** معاً
  ■ **الراتبُ يُستبدل**: ٤٠٠٠ ثمّ يُكتب ٥٠٠٠ ⇒ ٥٠٠٠ لا ٩٠٠٠
  ■ **والإضافيُّ يُضاف**: ١٥٠٠ ثمّ يُكتب ٣٠٠ ⇒ ١٨٠٠
  ■ والسببُ يُحفظ في القيد ويُقرأ في سجلّ المتابعة
  ■ والإضافيُّ بلا مبلغٍ لا يُقبل — والنافذةُ تبقى مفتوحة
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
SRC = os.environ.get('IW_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 4000, 'extra': 1500}, 'accts': [],
           'invest': [], 'goals': [], 'wish': [], 'onePlan': False})
for c in st['cats']:
    c['p'] = 2000 if c['k'] == 'grocery' else 0
    c['hidden'] = c['k'] != 'grocery'
    c['subs'] = []
st['months'] = {CURM: {'items': [], 'log': [], 'dist': {}, 'distAt': NOW,
                       'setup': True, 'inc': {'salary': 4000, 'extra': 1500}}}

PAGE = r"""<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err:[] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function inc(){
    var o=S(), m=(o.months||{})["%CURM%"]||{};
    return m.inc || o.income || {};
  }
  function logs(){ return ((S().months||{})["%CURM%"]||{}).log || []; }
  function fld(lab){
    var out=null;
    [].slice.call(d.querySelectorAll(".dlg .f2")).forEach(function(f){
      var l=f.querySelector("label");
      if(!out && l && l.textContent.indexOf(lab)>=0)
        out=f.querySelector("input,select,textarea");
    });
    return out;
  }
  function fire(el){ el.dispatchEvent(new w.Event("change",{bubbles:true})); }

  var t=d.querySelector('[data-tab="spend"]'); if(t) t.click();
  setTimeout(function(){
    O.btnSpend = d.querySelectorAll("[data-incwhy]").length;
    O.start = inc();
    /* ١ · الدخلُ الإضافيّ: بلا مبلغٍ لا يُقبل */
    var be=d.querySelector('[data-incwhy="extra"]');
    if(!be){ O.err.push("لا زرَّ سببٍ للدخل الإضافيّ"); done(); return; }
    be.click();
    setTimeout(function(){
      var ok0=d.querySelector("[data-dok]"); if(ok0) ok0.click();
      setTimeout(function(){
        O.blocked = !!d.querySelector(".dlg");
        var a=fld("المبلغ"), y=fld("السبب");
        if(!a){ O.err.push("لا حقلَ مبلغ"); done(); return; }
        a.value="300"; fire(a);
        if(y){ y.value="بيعُ جهاز"; fire(y); }
        var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
        setTimeout(function(){
          O.afterExtra = inc();
          var L=logs();
          O.extraLog = L.length ? { c:L[L.length-1].c, f:L[L.length-1].f,
                                    o:L[L.length-1].o, n:L[L.length-1].n } : null;
          /* ٢ · الراتب: يُستبدل لا يُضاف */
          var bs=d.querySelector('[data-incwhy="salary"]');
          if(!bs){ O.err.push("لا زرَّ سببٍ للراتب"); done(); return; }
          bs.click();
          setTimeout(function(){
            var a2=fld("الراتب"), y2=fld("السبب");
            O.salPrefill = a2 ? String(a2.value) : "@لا حقل";
            if(a2){ a2.value="5000"; fire(a2); }
            if(y2){ y2.value="زيادةٌ سنويّة"; fire(y2); }
            var ok2=d.querySelector("[data-dok]"); if(ok2) ok2.click();
            setTimeout(function(){
              O.afterSal = inc();
              var L2=logs();
              O.salLog = L2.length ? { c:L2[L2.length-1].c, f:L2[L2.length-1].f,
                                       o:L2[L2.length-1].o, n:L2[L2.length-1].n } : null;
              /* ٣ · السببُ يُقرأ في السجلّ */
              O.seen = [].slice.call(d.querySelectorAll(".lgr .nm"))
                .map(function(x){ return x.textContent.replace(/\s+/g," ").trim(); })
                .filter(function(s2){ return /زيادةٌ سنويّة|بيعُ جهاز/.test(s2); });
              /* ٤ · والزرُّ في شاشة الخطة أيضاً */
              var pt=d.querySelector('[data-tab="plan"]'); if(pt) pt.click();
              setTimeout(function(){
                O.btnPlan = d.querySelectorAll("[data-incwhy]").length;
                done();
              }, 900);
            }, 900);
          }, 800);
        }, 900);
      }, 700);
    }, 800);
  }, 1300);
  function done(){ document.title="I:"+JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_iw.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%CURM%', CURM)
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=90000',
     '--user-data-dir=' + os.path.abspath('_iw_%d' % int(time.time())),
     '--window-size=1300,2400', '--dump-dom', BASE + '/_iw.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_iw.html'))
except OSError:
    pass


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

print('  أزرارٌ: المصروف=%s · الخطة=%s' % (o.get('btnSpend'), o.get('btnPlan')))
print('  البدء            : %s' % json.dumps(o.get('start'), ensure_ascii=False))
print('  بلا مبلغٍ يُمنع  : %s' % o.get('blocked'))
print('  بعد +٣٠٠ إضافيّ : %s' % json.dumps(o.get('afterExtra'), ensure_ascii=False))
print('  قيدُه            : %s' % json.dumps(o.get('extraLog'), ensure_ascii=False))
print('  الراتبُ مملوءٌ بـ: %s' % o.get('salPrefill'))
print('  بعد راتبِ ٥٠٠٠  : %s' % json.dumps(o.get('afterSal'), ensure_ascii=False))
print('  قيدُه            : %s' % json.dumps(o.get('salLog'), ensure_ascii=False))
print('  يُقرأ في السجلّ  : %s' % ' ‖ '.join(o.get('seen') or []))

bad = list(o['err'])
if o.get('btnSpend') != 2:
    bad.append('أزرارُ المصروف %s والمنتظَر اثنين' % o.get('btnSpend'))
if o.get('btnPlan') != 2:
    bad.append('أزرارُ الخطة %s والمنتظَر اثنين' % o.get('btnPlan'))
if not o.get('blocked'):
    bad.append('قُبل دخلٌ إضافيٌّ بلا مبلغ')
ae = o.get('afterExtra') or {}
if ae.get('extra') != 1800:
    bad.append('الإضافيُّ %s والمنتظَر ١٨٠٠ — يُضاف لا يُستبدل' % ae.get('extra'))
el = o.get('extraLog') or {}
if el.get('n') != 'بيعُ جهاز':
    bad.append('سببُ الإضافيّ لم يُحفظ في قيده: %r' % el.get('n'))
if o.get('salPrefill') != '4000':
    bad.append('حقلُ الراتب لا يبدأ بالقائم (%r والمنتظَر 4000)' % o.get('salPrefill'))
sa = o.get('afterSal') or {}
if sa.get('salary') != 5000:
    bad.append('الراتبُ %s والمنتظَر ٥٠٠٠ — يُستبدل لا يُضاف' % sa.get('salary'))
if sa.get('extra') != 1800:
    bad.append('تغيّر الإضافيُّ مع الراتب: %s' % sa.get('extra'))
sl = o.get('salLog') or {}
if sl.get('n') != 'زيادةٌ سنويّة':
    bad.append('سببُ الراتب لم يُحفظ في قيده: %r' % sl.get('n'))
if len(o.get('seen') or []) < 2:
    bad.append('الأسبابُ لا تُقرأ في سجلّ المتابعة: %s' % (o.get('seen'),))

print()
print('النتيجة: ' + ('الدخلُ يُسجَّل بسببه — والراتبُ يُستبدل والإضافيُّ يُضاف'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
