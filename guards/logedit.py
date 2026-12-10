# -*- coding: utf-8 -*-
"""تعديلُ السجلّ · واسمُ الفرع لا يضيع · و«لم تُخصَّص لفرع» يُفهَم.

يُقاس على حالٍ فيها ستُّ عمليّاتٍ في «بقالة»، وقيدٌ على **فرعٍ حُذف**،
وبندُ «أقساط» سقفُه ٢٠٠ وفيه فرعُ قسطٍ ١٤٠:

  ■ زرُّ **«تعديل»** يقلب السجلَّ: مربّعٌ أمام كلّ سطر
  ■ **«اختر ما يظهر»** ثمّ **«احذف المحدَّد»** يحذف الستَّ دفعةً
  ■ فيبقى مجموعُ الشهر صفراً، ويعود رصيدُ البند كما كان
  ■ والقيدُ على الفرع المحذوف يُقرأ **«صحة · فرعٌ محذوف»** لا «صحة»
  ■ و«لم تُخصَّص لفرع» تحمل زرَّ خفضِ السقف — يضغطه فيصير ١٤٠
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
SRC = os.environ.get('LE_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
YY, MM = int(CURM[:4]), int(CURM[5:])
END = '%04d-%02d' % (YY + (1 if MM + 3 > 12 else 0), ((MM + 2) % 12) + 1)

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 9000, 'extra': 0}, 'accts': [], 'invest': [],
           'goals': [], 'wish': []})
for c in st['cats']:
    c['p'] = {'grocery': 2000, 'health': 400, 'install': 200}.get(c['k'], 0)
    c['hidden'] = c['k'] not in ('grocery', 'health', 'install')
    c['subs'] = []
    if c['k'] == 'install':
        c['subs'] = [{'id': 'sx', 'n': 'اشتراك النادي', 'p': 140, 't': 'inst',
                      'end': END}]

items = [{'id': 'q%d' % i, 'c': 'grocery', 'a': 100 + i * 10,
          't': 'عمليّة %d' % i, 'd': '%s-0%d' % (CURM, i + 1),
          'at': NOW - i * 60000} for i in range(6)]
# قيدٌ على فرعٍ لم يعد له وجود — كما وقع له حين نقل الفرعَ إلى أقساط
log = [{'t': NOW - 400000, 'c': 'health', 's': 'sGone',
        'f': 0, 'o': 140, 'k': 'sub'}]
st['months'] = {CURM: {'items': items, 'log': log, 'dist': {}, 'distAt': NOW,
                       'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1240px;height:2600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function snap(){
    var m=(S().months||{})["%CURM%"]||{};
    return { n:(m.items||[]).length,
             sum:(m.items||[]).reduce(function(a,x){ return a+(x.a||0); },0),
             log:(m.log||[]).length };
  }
  var t=d.querySelector('[data-tab="spend"]'); if(t) t.click(); var t2=d.querySelector('[data-tab="slog"]'); if(t2) t2.click();
  setTimeout(function(){
    O.before = snap();
    /* اسمُ الفرع المحذوف في القيد */
    var gone = null;
    [].slice.call(d.querySelectorAll(".lgr .nm")).forEach(function(x){
      var s2 = x.textContent.replace(/\\s+/g," ").trim();
      if(!gone && /صحة/.test(s2)) gone = s2;
    });
    O.goneName = gone || "@لا سطر";
    O.picksBefore = d.querySelectorAll("[data-logpick]").length;
    var ed = d.querySelector('[data-logedit="1"]');
    if(!ed){ O.err.push("لا زرَّ تعديلٍ في السجلّ"); done(); return; }
    ed.click();
    setTimeout(function(){
      O.picks = d.querySelectorAll("[data-logpick]").length;
      var all = d.querySelector('[data-logpickall="1"]');
      if(!all){ O.err.push("لا زرَّ «اختر ما يظهر»"); done(); return; }
      all.click();
      setTimeout(function(){
        O.picked = [].slice.call(d.querySelectorAll("[data-logpick]"))
                     .filter(function(x){ return x.checked; }).length;
        var cnt = d.querySelector(".lgedit .lgn");
        O.counter = cnt ? cnt.textContent.replace(/\\s+/g," ").trim() : "@لا عدّاد";
        var del = d.querySelector("[data-logdel]");
        if(!del){ O.err.push("لا زرَّ حذفٍ للمحدَّد"); done(); return; }
        del.click();
        setTimeout(function(){
          var dlg = d.querySelector(".dlg");
          O.askText = dlg ? dlg.innerText.replace(/\\s+/g," ").trim().slice(0,140) : "@لا استئذان";
          O.midway = snap();
          var ok = d.querySelector("[data-dok]"); if(ok) ok.click();
          setTimeout(function(){
            O.after = snap();
            /* وسطرُ «لم تُخصَّص لفرع» في شاشة المصروف — حيث رآه */
            var ed2 = d.querySelector('[data-logedit="0"]'); if(ed2) ed2.click();
            setTimeout(function(){
              /* صفُّ البند يُضغط ليفتح فروعَه في شاشة المصروف */
              var oc = d.querySelector('[data-qsub="install"]'); if(oc) oc.click();
              setTimeout(function(){
                var cf = d.querySelector('[data-capfit="install"]');
                O.hasCapfit = !!cf;
                var fr2 = null;
                [].slice.call(d.querySelectorAll(".qtab")).forEach(function(x){
                  var s3 = x.innerText.replace(/\\s+/g," ").trim();
                  if(!fr2 && /لم تُخصَّص لفرع/.test(s3)) fr2 = s3.slice(0,120);
                });
                O.freeRow = fr2 || "@لا سطر";
                if(!cf){ done(); return; }
                cf.click();
                setTimeout(function(){
                  var ok2 = d.querySelector("[data-dok]"); if(ok2) ok2.click();
                  setTimeout(function(){
                    var o2 = S(), mm = (o2.months||{})["%CURM%"]||{};
                    O.cap = (mm.plan||{})["install"];
                    done();
                  }, 800);
                }, 800);
              }, 800);
            }, 900);
          }, 900);
        }, 900);
      }, 700);
    }, 800);
  }, 1300);
  function done(){ document.title="L:"+JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_le.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%CURM%', CURM)
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_le_%d' % int(time.time())),
     '--window-size=1260,2600', '--dump-dom', BASE + '/_le.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_le.html'))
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

print('  الفرعُ المحذوف : %s' % o.get('goneName'))
print('  مربّعات: قبل التعديل=%s · بعده=%s · محدَّدة=%s'
      % (o.get('picksBefore'), o.get('picks'), o.get('picked')))
print('  العدّاد        : %s' % o.get('counter'))
print('  الاستئذان      : %s' % o.get('askText'))
print('  البيانات       : قبل=%s · قبل التأكيد=%s · بعد=%s'
      % (json.dumps(o.get('before'), ensure_ascii=False),
         json.dumps(o.get('midway'), ensure_ascii=False),
         json.dumps(o.get('after'), ensure_ascii=False)))
print('  سطرُ السقف     : %s' % o.get('freeRow'))
print('  السقفُ بعد الخفض: %s' % o.get('cap'))

bad = list(o['err'])
if 'فرعٌ محذوف' not in (o.get('goneName') or ''):
    bad.append('القيدُ على فرعٍ محذوف يُقرأ %r — والأبُ وحدَه يُظنّ صرفاً مباشراً'
               % o.get('goneName'))
if o.get('picksBefore'):
    bad.append('المربّعاتُ ظاهرةٌ بلا وضع تعديل')
if not o.get('picks'):
    bad.append('لا مربّعاتِ اختيارٍ بعد «تعديل»')
if o.get('picked') != o.get('picks'):
    bad.append('«اختر ما يظهر» حدّد %s من %s' % (o.get('picked'), o.get('picks')))
# ٦ عمليّاتٍ: ١٠٠+١١٠+…+١٥٠ = ٧٥٠
if '750' not in (o.get('counter') or ''):
    bad.append('العدّادُ لا يقول مجموعَ العمليّات (%r والمنتظَر ٧٥٠)' % o.get('counter'))
mid = o.get('midway') or {}
if mid.get('n') != 6:
    bad.append('حُذف قبل التأكيد: %s' % (mid,))
aft = o.get('after') or {}
if aft.get('n') != 0 or aft.get('sum') != 0:
    bad.append('لم يُحذف المحدَّد كلُّه: %s' % (aft,))
# الحذفُ صامت: لا يُخلّف سطراً واحداً — وإلا لم يُنظَّف السجلُّ أبداً
if aft.get('log'):
    bad.append('الحذفُ خلّف %s قيداً — والسجلُّ الذي يكتب سطراً كلّما مُحي '
               'سطرٌ لا يُنظَّف أبداً' % aft.get('log'))
if not o.get('hasCapfit'):
    bad.append('لا زرَّ لخفض السقف إلى مجموع الفروع')
if 'مباشرةً' not in (o.get('freeRow') or ''):
    bad.append('سطرُ ما لم يُخصَّص ما زال يُقرأ مطالبةً: %r' % o.get('freeRow'))
if o.get('cap') != 140:
    bad.append('السقفُ بعد الخفض %s والمنتظَر ١٤٠' % o.get('cap'))

print()
print('النتيجة: ' + ('يُحدَّد ويُحذف جملةً · والاسمُ لا يضيع · والسقفُ يُخفَض'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
