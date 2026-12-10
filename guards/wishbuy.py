# -*- coding: utf-8 -*-
"""شراءُ الأمنية: لا يُسجَّل بلا بند · ولا يُكرَّر مبلغٌ سُجّل.

يُقاس على حالٍ فيها أمنيةٌ ثمنُها ٨٠٠، وفي الشهر عمليّةُ بقالةٍ ٤٠٠
**وعمليّةٌ بثمنها ٨٠٠ في «شخصي»** سجّلها صاحبُها قبل أن يفتح أمنيتَه:

  ■ البندُ يبدأ **فارغاً** لا على أوّل بندٍ في القائمة
  ■ والضغطُ على «سجّلها» بلا بندٍ **لا يُغلق النافذة** ولا يسجّل شيئاً
  ■ ولا حقلَ لـ«مصدر المبلغ» قبل البند — ثمّ يقترح الموافقةَ في بندها
  ■ فإذا حُفظ: **لا عمليّةَ جديدة** — العدد ٢ كما كان، ومجموعُ الشهر
    ١٢٠٠ لا ٢٠٠٠
  ■ والتراجعُ **لا يمحو عمليّةَ صاحبها** — يفكّ الرباط فحسب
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
SRC = os.environ.get('WB_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 9000, 'extra': 0}, 'accts': [], 'invest': [],
    'goals': [], 'year': CURM[:4],
    'wish': [{'id': 'w1', 'n': 'سمّاعة', 'e': '🎧', 'price': 800, 'pr': 2,
              'add': NOW}]})
for c in st['cats']:
    c['p'] = 2000 if c['k'] == 'grocery' else (900 if c['k'] == 'personal' else 0)
    c['hidden'] = c['k'] not in ('grocery', 'personal')
st['months'] = {CURM: {'items': [
    {'id': 'k1', 'c': 'grocery', 'a': 400, 't': '', 'd': CURM + '-02',
     'at': NOW - 200000},
    {'id': 'k2', 'c': 'personal', 'a': 800, 't': 'سمّاعة من المعرض',
     'd': CURM + '-04', 'at': NOW - 100000}],
    'dist': {}, 'distAt': NOW, 'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function items(){ var m=(S().months||{})["%CURM%"]||{}; return m.items||[]; }
  function fld(lab){
    var out=null;
    [].slice.call(d.querySelectorAll(".dlg .f2")).forEach(function(f){
      var l=f.querySelector("label");
      if(!out && l && l.textContent.indexOf(lab)>=0)
        out=f.querySelector("select,input,textarea");
    });
    return out;
  }
  var t=d.querySelector('[data-tab="wish"]'); if(t) t.click();
  setTimeout(function(){
    /* البطاقةُ تُفتح أوّلاً — وزرُّ الشراء في جوفها */
    var s0=d.querySelector("[data-wsel]"); if(s0) s0.click();
    setTimeout(function(){ step2(); }, 800);
  }, 1200);
  function step2(){
    var b=d.querySelector("[data-wbuy]");
    if(!b){ O.err.push("لا زرَّ شراء"); document.title="W:"+JSON.stringify(O); return; }
    b.click();
    setTimeout(function(){
      var cat=fld("البند");
      O.catStart = cat ? String(cat.value) : "@لا حقل";
      /* ولا حقلَ للمصدر قبل البند: القائمةُ تضيق تحت اختيارك */
      O.srcBefore = !!fld("مصدرُ المبلغ");
      O.n0 = items().length;
      /* ١ · ضغطُ الحفظ بلا بندٍ */
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
      setTimeout(function(){
        O.stillOpen = !!d.querySelector(".dlg");
        O.nAfterBlock = items().length;
        /* ٢ · يُختار البندُ فتظهر عمليّاتُه، ويُقترح ما وافق ثمنَها */
        var cat2=fld("البند");
        if(!cat2){ O.err.push("اختفى حقلُ البند"); document.title="W:"+JSON.stringify(O); return; }
        cat2.value = "personal";
        cat2.dispatchEvent(new fr.contentWindow.Event("change",{bubbles:true}));
        setTimeout(function(){
        var src2=fld("مصدرُ المبلغ");
        if(!src2){ O.err.push("اختفى حقلُ المصدر"); document.title="W:"+JSON.stringify(O); return; }
        O.srcStart = String(src2.value);
        var ok2=d.querySelector("[data-dok]"); if(ok2) ok2.click();
        setTimeout(function(){
          var IT=items();
          O.n1 = IT.length;
          O.sum1 = IT.reduce(function(a,x){ return a + (x.a||0); }, 0);
          O.tagged = IT.filter(function(x){ return x.wish; }).map(function(x){ return x.id; });
          var wl=(S().wish||[])[0]||{};
          O.bought = !!wl.bought; O.itm = wl.itm; O.link = wl.link; O.paid = wl.paid;
          /* ٣ · ثمّ التراجع: العمليّةُ تبقى. والمشتراةُ تخرج من
             «الحيّة» — فيُفتح بابُ الكلّ ثمّ تُفتح بطاقتُها. */
          var fa=null;
          [].slice.call(d.querySelectorAll("[data-wfil]")).forEach(function(x){
            if(x.getAttribute("data-wfil")==="all") fa=x; });
          if(fa) fa.click();
          var s2=d.querySelector("[data-wsel]"); if(s2) s2.click();
          var u=d.querySelector("[data-wundo]");
          if(!u){ O.err.push("لا زرَّ تراجع"); document.title="W:"+JSON.stringify(O); return; }
          u.click();
          setTimeout(function(){
            var ok3=d.querySelector("[data-dok]"); if(ok3) ok3.click();
            setTimeout(function(){
              var I2=items();
              O.n2 = I2.length;
              O.sum2 = I2.reduce(function(a,x){ return a + (x.a||0); }, 0);
              O.tag2 = I2.filter(function(x){ return x.wish; }).length;
              document.title="W:"+JSON.stringify(O);
            }, 900);
          }, 900);
        }, 1000);
        }, 900);
      }, 900);
    }, 900);
  }
};
</script></body>"""

io.open(os.path.join(ROOT, '_wb.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%CURM%', CURM)
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_wb_%d' % int(time.time())),
     '--window-size=1300,2600', '--dump-dom', BASE + '/_wb.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_wb.html'))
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

m = re.search(r'<title>W:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
o = json.loads(m.group(1))

print('  البندُ يبدأ      : %r · وحقلُ المصدر قبله: %s'
      % (o.get('catStart'), o.get('srcBefore')))
print('  بعد اختيار البند : المقترَح %r' % (o.get('srcStart'),))
print('  بلا بند         : النافذةُ مفتوحة=%s · العمليّات=%s (كانت %s)'
      % (o.get('stillOpen'), o.get('nAfterBlock'), o.get('n0')))
print('  بعد الربط       : عمليّات=%s · مجموع=%s · موسومة=%s · مربوطة=%s · دُفع=%s'
      % (o.get('n1'), o.get('sum1'), o.get('tagged'), o.get('link'), o.get('paid')))
print('  بعد التراجع     : عمليّات=%s · مجموع=%s · موسومة=%s'
      % (o.get('n2'), o.get('sum2'), o.get('tag2')))

bad = list(o['err'])
if o.get('catStart') != '':
    bad.append('البندُ يبدأ على %r لا فارغاً — فيُسجَّل الشراءُ في بندٍ لم يُختر'
               % o.get('catStart'))
if o.get('srcBefore'):
    bad.append('حقلُ المصدر ظهر قبل اختيار البند')
if o.get('srcStart') != 'k2':
    bad.append('لم تُقترح العمليّةُ الموافقة في بندها (%r والمنتظَر k2)'
               % o.get('srcStart'))
if not o.get('stillOpen'):
    bad.append('النافذةُ أُغلقت بلا بند — وما فيها ضاع')
if o.get('nAfterBlock') != 2:
    bad.append('سُجّلت عمليّةٌ بلا بند: %s' % o.get('nAfterBlock'))
if o.get('n1') != 2:
    bad.append('الربطُ صنع عمليّةً جديدة: %s والمنتظَر ٢' % o.get('n1'))
if o.get('sum1') != 1200:
    bad.append('مجموعُ الشهر %s والمنتظَر ١٢٠٠ — المبلغُ عُدّ مرّتين' % o.get('sum1'))
if o.get('tagged') != ['k2']:
    bad.append('الموسومُ بالأمنية %s والمنتظَر عمليّتَه k2' % (o.get('tagged'),))
if not o.get('bought') or o.get('itm') != 'k2':
    bad.append('الأمنيةُ لم تُربط بعمليّته (%s)' % o.get('itm'))
if o.get('paid') != 800:
    bad.append('المدفوعُ %s والمنتظَر ٨٠٠ من العمليّة' % o.get('paid'))
if o.get('n2') != 2 or o.get('sum2') != 1200:
    bad.append('التراجعُ محا عمليّةَ صاحبها: عمليّات=%s مجموع=%s'
               % (o.get('n2'), o.get('sum2')))
if o.get('tag2'):
    bad.append('الرباطُ لم يُفكّ بعد التراجع')

print()
print('النتيجة: ' + ('لا بلا بندٍ ولا مرّتين — والعمليّةُ عمليّتُه'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
