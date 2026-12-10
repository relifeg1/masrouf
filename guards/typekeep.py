# -*- coding: utf-8 -*-
"""ما تكتبه يبقى وإن وقع رسمٌ لم تطلبه.

قال صاحبُها إنّ الرقمَ «يُعتمد» قبل أن يفرغ من كتابته، فقيس الأثرُ فإذا
هو أسوأ: النصُّ **يُمحى** والتركيزُ يضيع، فيرى غيرَ ما كتب فيكتب فوقه —
وهو الشلّالُ الذي ملأ سجلَّه.

يُقاس في حقل صرفِ «بقالة»:

  ■ يُكتب «14» بلا إتمام، ثمّ تُستبدل شجرةُ الجذر كما يفعل الرسم
  ■ **النصُّ باقٍ** «14» · **والتركيزُ باقٍ** · **والمؤشّرُ في موضعه**
  ■ **ولا قيدَ جديدٌ في السجلّ** — فما لم يتمّ لا يُعتمد
  ■ ثمّ يُتمّ «140» ويخرج: **يُعتمد ١٤٠ وحدَه** — قيدٌ واحدٌ لا شلّال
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
SRC = os.environ.get('TY_SRC', 'beta/index.html')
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
    c['p'] = 2000 if c['k'] == 'grocery' else (900 if c['k'] == 'food' else 0)
    c['hidden'] = c['k'] not in ('grocery', 'food')
    c['subs'] = []
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW,
                       'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:2000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  function snap(){
    var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
    var m=(o.months||{})["%CURM%"]||{};
    return { n:(m.items||[]).length,
             sum:(m.items||[]).reduce(function(a,x){ return a+(x.a||0); },0),
             log:(m.log||[]).length };
  }
  function fld(){ return d.querySelector('[data-quick="grocery"]'); }
  var t=d.querySelector('[data-tab="spend"]'); if(t) t.click();
  setTimeout(function(){
    var inp=fld();
    if(!inp){ O.err.push("لا حقلَ صرفٍ للبقالة"); done(); return; }
    O.before = snap();
    /* يكتب «14» وهو ينوي «140» — بلا change ولا blur */
    inp.focus();
    inp.value = "14";
    try{ inp.setSelectionRange(2,2); }catch(e){}
    inp.dispatchEvent(new w.Event("input", { bubbles: true }));
    /* ثمّ يقع **رسمٌ حقيقيّ** لم يطلبه: ضغطةٌ برمجيّةٌ على تبويبه
       نفسِه — لا تُزيح التركيزَ ولا تُطلق change، فهي أقربُ ما يحاكي
       رسماً يقع من تلقاء التطبيق وهو يكتب. */
    var tb=d.querySelector('[data-tab="spend"]');
    if(tb) tb.click();
    setTimeout(function(){
      var i2=fld();
      O.keptVal = i2 ? String(i2.value) : "@غاب";
      O.keptFocus = !!(i2 && d.activeElement===i2);
      O.caret = i2 ? i2.selectionStart : null;
      O.afterRender = snap();
      if(!i2){ done(); return; }
      /* وثانيةً من مصدرٍ خلفيٍّ حقيقيّ: عرضُ التثبيت — أحدُ الخمسة */
      try{ w.dispatchEvent(new w.Event("beforeinstallprompt")); }catch(e){}
      setTimeout(function(){
        var i3=fld();
        O.bgVal = i3 ? String(i3.value) : "@غاب";
        O.bgFocus = !!(i3 && d.activeElement===i3);
        O.afterBG = snap();
        if(!i3){ done(); return; }
        /* يُتمّ كتابتَه ويخرج: ١٤٠ وحدَها تُعتمد */
        i3.focus();
        i3.value = "140";
        i3.dispatchEvent(new w.Event("input", { bubbles: true }));
        i3.dispatchEvent(new w.Event("change", { bubbles: true }));
        setTimeout(function(){
          O.afterCommit = snap();
          done();
        }, 900);
      }, 600);
    }, 600);
  }, 1300);
  function done(){ document.title="T:"+JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_ty.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%CURM%', CURM)
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_ty_%d' % int(time.time())),
     '--window-size=1220,2000', '--dump-dom', BASE + '/_ty.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_ty.html'))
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
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
o = json.loads(m.group(1))

print('  بعد الرسم : الحقلُ %r · مركَّز=%s · المؤشّر=%s'
      % (o.get('keptVal'), o.get('keptFocus'), o.get('caret')))
print('  رسمٌ خلفيّ : الحقلُ %r · مركَّز=%s' % (o.get('bgVal'), o.get('bgFocus')))
print('  بياناته   : قبل=%s · بعد الرسم=%s · بعد الإتمام=%s'
      % (json.dumps(o.get('before'), ensure_ascii=False),
         json.dumps(o.get('afterRender'), ensure_ascii=False),
         json.dumps(o.get('afterCommit'), ensure_ascii=False)))

bad = list(o['err'])
if o.get('keptVal') != '14':
    bad.append('ضاع ما كُتب: الحقلُ %r والمنتظَر «14»' % o.get('keptVal'))
if not o.get('keptFocus'):
    bad.append('ضاع التركيزُ بعد الرسم — فيكتب في غير حقله')
if o.get('caret') != 2:
    bad.append('المؤشّرُ عند %s والمنتظَر ٢ — فتُستأنف الكتابةُ لا تُستبدل'
               % o.get('caret'))
ar = o.get('afterRender') or {}
if ar.get('sum') or ar.get('log'):
    bad.append('اعتُمد ما لم يتمّ: مجموع=%s قيود=%s' % (ar.get('sum'), ar.get('log')))
if o.get('bgVal') != '14':
    bad.append('رسمٌ خلفيٌّ محا ما كُتب: %r' % o.get('bgVal'))
if not o.get('bgFocus'):
    bad.append('رسمٌ خلفيٌّ أضاع التركيز')
ab = o.get('afterBG') or {}
if ab.get('sum') or ab.get('log'):
    bad.append('رسمٌ خلفيٌّ اعتمد ما لم يتمّ: %s' % (ab,))
ac = o.get('afterCommit') or {}
if ac.get('sum') != 140:
    bad.append('بعد الإتمام المجموعُ %s والمنتظَر ١٤٠' % ac.get('sum'))
if ac.get('log') != 1:
    bad.append('القيودُ %s والمنتظَر واحداً — لا شلّالَ قيود' % ac.get('log'))

print()
print('النتيجة: ' + ('ما يُكتب يبقى · ولا يُعتمد ما لم يتمّ'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
