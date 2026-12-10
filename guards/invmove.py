# -*- coding: utf-8 -*-
"""السحبُ ليس خسارة — والربحُ لا يتحرّك به.

كان للمحفظة إيداعٌ وقيمة، ولا بابَ للسحب. فمن سحب رأى قيمتَه تنقص
فقُرئ خسارةً — خطأٌ ماليٌّ صريح.

والقاعدةُ التي يقوم عليها كلُّ شيء: **الربح = القيمة − صافي ما وضعت**.
فالسحبُ ينقص الاثنين معاً، فيبقى الربحُ كما هو.

فتُمشى قصّةٌ كاملةٌ ويُقاس الربحُ عند كلّ خطوة:

  ١ · تُودع ١٬٠٠٠            → قيمة ١٬٠٠٠ · صافي ١٬٠٠٠ · ربح ٠
  ٢ · تصير قيمتُها ١٬٢٠٠     → ربح +٢٠٠
  ٣ · تسحب ٢٠٠               → قيمة ١٬٠٠٠ · صافي ٨٠٠ · **ربح +٢٠٠ كما هو**
  ٤ · تصير قيمتُها ٥٬٠٠٠     → ربح +٤٬٢٠٠
  ٥ · تسحب ٣٬٠٠٠             → قيمة ٢٬٠٠٠ · **صافي سالبٌ ٢٬٢٠٠** · ربح +٤٬٢٠٠

والخامسةُ هي المحكّ: من استرجع أكثرَ ممّا وضع يصير صافيه سالباً — ولو
قُصر عند الصفر لقيل إنّ ربحه ٢٬٠٠٠ وهو ٤٬٢٠٠.

■ ويُقاس أنّ الموصولةَ بحساب لا تُسحب من هنا: مالُها رصيدُ حسابها.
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
SRC = os.environ.get('MV_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 12000, 'extra': 0}, 'goals': [], 'wish': [],
           'accts': [{'id': 'a1', 'n': 'محفظة مربوطة', 'bank': 'الراجحي',
                      'bal': 5000, 'open': 5000, 'log': [], 'link': 'i:v2',
                      'kind': 'wallet'}],
           'invest': [{'id': 'v1', 'n': 'أسهمي', 'e': '📈', 'kind': 'self',
                       'm': 1000, 'val': 0, 'in': 0},
                      {'id': 'v2', 'n': 'مربوطة', 'e': '📊', 'kind': 'self',
                       'm': 0, 'val': 0, 'in': 4000}]})
for i, c in enumerate(st['cats']):
    c['p'] = [1500, 900][i] if i < 2 else 0
    c['hidden'] = i >= 2 and c['k'] != 'invest'
    if c['k'] == 'invest':
        c['hidden'] = False
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:1600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ steps: [], err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function snap(tag){
    var v=(S().invest||[]).filter(function(x){ return x.id==="v1"; })[0]||{};
    var val=+v.val||0, net=+v["in"]||0;
    O.steps.push(tag + " :: قيمة=" + val + " صافي=" + net + " ربح=" + (val-net)
                 + " حركات=" + ((v.mv||[]).length));
  }
  function go(tab){ var b=d.querySelector('[data-tab="'+tab+'"]'); if(b) b.click(); }
  function openInv(){
    if(!d.querySelector('input[data-iquick]')){
      var op=[].slice.call(d.querySelectorAll("[data-qsub]")).filter(function(e){
        return /استثمار/.test(e.textContent); })[0];
      if(op) op.click();
    }
  }
  function dep(id, val){
    var f=d.querySelector('input[data-iquick="'+id+'"]');
    if(!f){ O.err.push("لا حقلَ إيداعٍ لـ"+id); return; }
    f.value=String(val); f.dispatchEvent(new w.Event("change",{bubbles:true}));
  }
  /* قفزةٌ تتجاوز نصفَ المحفظة يستأذن فيها التطبيق — وهو صوابٌ يحرس
     من خطأ الكتابة. فيُؤذن له هنا صراحةً. */
  function setVal(val, cb){
    var f=d.querySelector('input[data-invclose]');
    if(!f){ O.err.push("لا حقلَ قيمة"); cb && cb(); return; }
    f.value=String(val); f.dispatchEvent(new w.Event("change",{bubbles:true}));
    setTimeout(function(){
      var ok=d.querySelector("[data-dok]");
      if(ok && /غير معتادة/.test((d.querySelector(".dlg h3")||{}).textContent||"")){
        O.confirmed=(O.confirmed||0)+1; ok.click();
      }
      /* الحفظُ المحلّيُّ مؤجَّلٌ ٤٠٠ms عمداً — فيُنتظر قبل القراءة،
         وإلّا قُرئت الحالةُ السابقةُ وظُنّ العطبُ في التطبيق. */
      setTimeout(function(){ cb && cb(); }, 700);
    }, 350);
  }
  function draw(amt, cb){
    var b=d.querySelector('[data-invout]');
    if(!b){ O.err.push("لا زرَّ سحب"); cb(); return; }
    b.click();
    setTimeout(function(){
      var f=d.getElementById("df0");
      if(!f){ O.err.push("لا حقلَ سحب"); cb(); return; }
      f.value=String(amt);
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
      setTimeout(cb, 500);
    }, 400);
  }
  var Q=[
    function(n){ go("spend"); setTimeout(function(){ openInv(); setTimeout(n,400); },500); },
    function(n){ dep("v1", 1000); setTimeout(function(){ snap("١ أودع 1000"); n(); },600); },
    function(n){ go("inv"); setTimeout(function(){
        var r=[].slice.call(d.querySelectorAll("[data-invopen]")).filter(function(e){
          return /أسهمي/.test(e.textContent); })[0];
        if(r) r.click(); setTimeout(n,600); },500); },
    function(n){ setVal(1200, function(){ snap("٢ صارت 1200"); n(); }); },
    function(n){ draw(200, function(){ snap("٣ سحب 200"); n(); }); },
    function(n){ setVal(5000, function(){ snap("٤ صارت 5000"); n(); }); },
    function(n){ draw(3000, function(){ snap("٥ سحب 3000"); n(); }); },
    function(n){ /* الموصولةُ بحساب: لا زرَّ سحبٍ لها */
      var rows=[].slice.call(d.querySelectorAll("[data-invopen]")).filter(function(e){
        return /مربوطة/.test(e.textContent); })[0];
      if(rows) rows.click();
      setTimeout(function(){
        O.linkedOut = d.querySelectorAll('[data-invout="v2"]').length;
        n();
      }, 600);
    }
  ];
  var i=0;
  (function step(){
    if(i>=Q.length){ document.title="V:"+JSON.stringify(O); return; }
    try{ Q[i++](step); }catch(e){ O.err.push("رمي: "+e.message); step(); }
  })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_mv.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_mv_%d' % int(time.time())),
     '--window-size=1340,1600', '--dump-dom', BASE + '/_mv.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')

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

m = re.search(r'<title>V:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_mv.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))
for x in o['steps']:
    print('  ' + x)
print('  زرُّ السحب في الموصولة بحساب: %s' % o.get('linkedOut'))
print('  استأذن في قفزةٍ غير معتادة: %s مرّة' % (o.get('confirmed') or 0))
for e in o['err']:
    print('  ✗ ' + e)

j = '\n'.join(o['steps'])
bad = list(o['err'])
WANT = [
    ('١ أودع 1000', 'قيمة=1000 صافي=1000 ربح=0'),
    ('٢ صارت 1200', 'قيمة=1200 صافي=1000 ربح=200'),
    ('٣ سحب 200',   'قيمة=1000 صافي=800 ربح=200'),
    ('٤ صارت 5000', 'قيمة=5000 صافي=800 ربح=4200'),
    ('٥ سحب 3000',  'قيمة=2000 صافي=-2200 ربح=4200'),
]
for tag, want in WANT:
    if (tag + ' :: ' + want) not in j:
        got = [l for l in o['steps'] if l.startswith(tag)]
        bad.append('%s: المنتظَر «%s» والواقع «%s»'
                   % (tag, want, got[0].split(':: ')[-1] if got else 'لا شيء'))
if o.get('linkedOut'):
    bad.append('الموصولةُ بحسابٍ لها زرُّ سحب — ومالُها رصيدُ حسابها')
print()
print('النتيجة: ' + ('السحبُ ليس خسارةً — والربحُ ثابت' if not bad
                     else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
