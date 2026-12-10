# -*- coding: utf-8 -*-
"""الحذفُ تراجعٌ — حالٌ واحدةٌ لا اختيار. ولا يُخلّف سطراً جديداً.

قال صاحبُها: «كلّما حذفتُ سُجّل سجلٌّ جديد… أبغاك تكون حالةً واحدة:
الحذفُ هنا = التراجع، ما يحتاج تخيّرني».

يُقاس على حاله: بندُ «أقساط» فيه إدخالٌ سريعٌ صار ٤٩٨، وخلفَه ثلاثةُ
قيودٍ تقول كيف تدرّج إليه من ٣٥٠:

    ٣٥٠ ← ٤٩٨   ثمّ   ٤٩٨ ← ٦٣٨   ثمّ   ٦٣٨ ← ٤٩٨

  ■ تُحدَّد الثلاثةُ وتُحذف — **بلا سؤالٍ ولا خيار**
  ■ فيعود البندُ إلى **٣٥٠**: قيمةِ **أقدمِ** قيدٍ محدَّد، فتراجعٌ عن
    السلسلة كلِّها لا عن آخرِ حلقةٍ فيها
  ■ **ويبقى السجلُّ فارغاً** — لا سطرَ حذفٍ ولا سطرَ تغيير، وإلّا لم
    يُنظَّف أبداً
  ■ ولا تُمسّ بقيّةُ البنود بريال
  ■ وحذفُ **عمليّةٍ** مفردةٍ صامتٌ كذلك: مالُها يعود بلا سطرٍ جديد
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
SRC = os.environ.get('LB_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 9000, 'extra': 0}, 'accts': [], 'invest': [],
           'goals': [], 'wish': []})
for c in st['cats']:
    c['p'] = {'install': 200, 'grocery': 2000}.get(c['k'], 0)
    c['hidden'] = c['k'] not in ('install', 'grocery')
    c['subs'] = []

items = [{'id': 'qi', 'c': 'install', 'a': 498, 't': 'إدخال سريع', 'q': True,
          'd': CURM + '-01', 'at': NOW - 60000},
         {'id': 'g1', 'c': 'grocery', 'a': 400, 't': 'أسبوعيّة',
          'd': CURM + '-02', 'at': NOW - 300000}]
log = [{'t': NOW - 300000, 'c': 'install', 's': '', 'f': 350, 'o': 498, 'k': 'q'},
       {'t': NOW - 200000, 'c': 'install', 's': '', 'f': 498, 'o': 638, 'k': 'q'},
       {'t': NOW - 100000, 'c': 'install', 's': '', 'f': 638, 'o': 498, 'k': 'q'}]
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
  function M(){ return (S().months||{})["%CURM%"]||{}; }
  function tot(ck){
    return (M().items||[]).reduce(function(a,x){
      return a + (x.c===ck ? (x.a||0) : 0); }, 0);
  }
  function nlog(){ return (M().log||[]).length; }
  var t=d.querySelector('[data-tab="spend"]'); if(t) t.click(); var t2=d.querySelector('[data-tab="slog"]'); if(t2) t2.click();
  setTimeout(function(){
    O.start = { inst: tot("install"), gro: tot("grocery"), log: nlog() };
    var ed = d.querySelector('[data-logedit="1"]');
    if(!ed){ O.err.push("لا زرَّ تعديل"); done(); return; }
    ed.click();
    setTimeout(function(){
      var n=0;
      [].slice.call(d.querySelectorAll("[data-logpick]")).forEach(function(x){
        var k=x.getAttribute("data-logpick");
        if(k.indexOf("e:")===0 && k.indexOf("install")>0){ x.click(); n++; }
      });
      O.pickedN = n;
      setTimeout(function(){
        var del=d.querySelector("[data-logdel]");
        if(!del){ O.err.push("لا زرَّ حذف"); done(); return; }
        del.click();
        setTimeout(function(){
          /* لا اختيارَ يُعرض: الحذفُ تراجعٌ دائماً */
          var sel=null;
          [].slice.call(d.querySelectorAll(".dlg .f2")).forEach(function(f){
            var l=f.querySelector("label");
            if(!sel && l && l.textContent.indexOf("والأرقام")>=0) sel=f;
          });
          O.hasChoice = !!sel;
          var dlg=d.querySelector(".dlg");
          O.askTxt = dlg ? dlg.innerText.replace(/\\s+/g," ").trim().slice(0,190)
                         : "@لا حوار";
          var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
          setTimeout(function(){
            O.after = { inst: tot("install"), gro: tot("grocery"), log: nlog() };
            /* ثمّ حذفُ عمليّةٍ مفردةٍ — أهو صامتٌ كذلك؟ */
            var ed2 = d.querySelector('[data-logedit="0"]');
            if(ed2) ed2.click();
            setTimeout(function(){
              var db = d.querySelector('[data-del="g1"]');
              O.hasSingle = !!db;
              if(!db){ done(); return; }
              db.click();
              setTimeout(function(){
                O.afterOne = { gro: tot("grocery"), log: nlog() };
                done();
              }, 900);
            }, 800);
          }, 1000);
        }, 900);
      }, 700);
    }, 800);
  }, 1300);
  function done(){ document.title="B:"+JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_lb.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%CURM%', CURM)
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_lb_%d' % int(time.time())),
     '--window-size=1260,2600', '--dump-dom', BASE + '/_lb.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_lb.html'))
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

m = re.search(r'<title>B:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
o = json.loads(m.group(1))

print('  البدء            : %s' % json.dumps(o.get('start'), ensure_ascii=False))
print('  قيودٌ محدَّدة     : %s · ويُسأل عن الأرقام: %s'
      % (o.get('pickedN'), o.get('hasChoice')))
print('  الاستئذان        : %s' % o.get('askTxt'))
print('  بعد حذف القيود   : %s' % json.dumps(o.get('after'), ensure_ascii=False))
print('  بعد حذف عمليّة   : %s' % json.dumps(o.get('afterOne'), ensure_ascii=False))

bad = list(o['err'])
if o.get('pickedN') != 3:
    bad.append('حُدّد %s من قيود «أقساط» والمنتظَر ٣' % o.get('pickedN'))
if o.get('hasChoice'):
    bad.append('ما زال يُخيّر بين حذفٍ وتراجع — والمطلوبُ حالٌ واحدة')
if 'يُتراجَع' not in (o.get('askTxt') or ''):
    bad.append('الاستئذانُ لا يقول إنّه تراجع: %r' % o.get('askTxt'))
if 'إلى 350' not in (o.get('askTxt') or ''):
    bad.append('الاستئذانُ لا يُري الرقمَ الذي يعود إليه: %r' % o.get('askTxt'))
aft = o.get('after') or {}
if aft.get('inst') != 350:
    bad.append('الحذفُ لم يُرجع إلى أقدمِ قيد: %s والمنتظَر ٣٥٠' % aft.get('inst'))
if aft.get('log'):
    bad.append('الحذفُ خلّف %s قيداً — والسجلُّ الذي يكتب سطراً كلّما مُحي '
               'سطرٌ لا يُنظَّف أبداً' % aft.get('log'))
if aft.get('gro') != 400:
    bad.append('مُسّت بقيّةُ البنود: بقالة %s' % aft.get('gro'))
if not o.get('hasSingle'):
    bad.append('لا زرَّ حذفٍ لعمليّةٍ مفردة')
one = o.get('afterOne') or {}
if one.get('gro') != 0:
    bad.append('حذفُ العمليّة المفردة لم يُرجع مالَها: بقالة %s' % one.get('gro'))
if one.get('log'):
    bad.append('حذفُ العمليّة المفردة خلّف %s قيداً' % one.get('log'))

print()
print('النتيجة: ' + ('الحذفُ تراجعٌ · ولا يُخلّف سطراً'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
