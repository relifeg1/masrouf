# -*- coding: utf-8 -*-
"""الممتلكات: متوسّطُ الشراء والبيعُ والنقد — بلا خلقِ مالٍ ولا فقده.

أخطرُ ما في هذه المرحلة أن يُخلق مالٌ أو يضيع في التبديل والبيع. فتُمشى
قصّةٌ يُقاس فيها **مجموعُ المحفظة** عند كلّ خطوة:

  ١ · محفظةٌ قيمتُها ١٢٬٠٠٠ تُبدَّل إلى ممتلكات
      → نقدُها ١٢٬٠٠٠ · قيمتُها ١٢٬٠٠٠ (لا تتغيّر)
  ٢ · تشتري ١٠٠ سهم بـ٥٠
      → نقد ٧٬٠٠٠ · ممتلك ٥٬٠٠٠ · قيمة ١٢٬٠٠٠ (لا تتغيّر)
  ٣ · تشتري ١٠٠ أخرى بـ٧٠
      → **متوسّطُ شرائك ٦٠** · نقد ٠ · قيمة ١٤٬٠٠٠ (بسعر ٧٠)
  ٤ · يصير سعرُه ٨٠
      → قيمة ١٦٬٠٠٠ · ربحُ الممتلك +٤٬٠٠٠ (على كلفة ١٢٬٠٠٠)
  ٥ · تبيع ١٠٠ بـ٨٠
      → نقد ٨٬٠٠٠ · بقي ١٠٠ كلفتُها ٦٬٠٠٠ · **قيمةٌ ١٦٬٠٠٠ كما هي**
  ٦ · تعود إلى القيمة الإجماليّة
      → قيمةٌ واحدةٌ ١٦٬٠٠٠ (لا تتغيّر)

والثالثةُ تختبر المتوسّط، والخامسةُ تختبر أنّ البيع **لا يخلق ولا
يُفني** — إنّما ينقل من ممتلكٍ إلى نقد.

■ ولا يُشترى بأكثرَ من النقد.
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
SRC = os.environ.get('HD_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 20000, 'extra': 0}, 'goals': [], 'wish': [],
           'accts': [],
           'invest': [{'id': 'v1', 'n': 'محفظتي', 'e': '📈', 'kind': 'self',
                       'mng': 'self', 'type': 'stock', 'risk': 'high',
                       'track': 'total', 'm': 0, 'val': 12000, 'in': 12000,
                       'hist': {CURM: 12000}, 'mv': [], 'hold': []}]})
for i, c in enumerate(st['cats']):
    c['p'] = [1500][i] if i < 1 else 0
    c['hidden'] = i >= 1 and c['k'] != 'invest'
    if c['k'] == 'invest':
        c['hidden'] = False
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:1800px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ steps: [], err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function snap(tag){
    var v=(S().invest||[])[0]||{};
    var hv=0, det=[];
    (v.hold||[]).forEach(function(x){
      hv += (+x.q||0)*(+x.p||0);
      det.push(x.n+" ك="+(+x.q||0)+" س="+(+x.p||0)+" كلفة="+(+x.c||0)
               +" متوسط="+((+x.q) ? Math.round((+x.c)/(+x.q)*100)/100 : 0));
    });
    var cash=+v.cash||0;
    O.steps.push(tag+" :: نقد="+cash+" ممتلكات="+Math.round(hv*100)/100
                 +" مجموع="+Math.round((hv+cash)*100)/100
                 +(det.length?(" | "+det.join(" ; ")):""));
  }
  /* الضغطةُ تفتح وتغلق — فلا يُضغط إلّا إن كان اللوحُ مغلقاً */
  function openW(cb){
    if(!d.querySelector(".ipanel")){
      var b=d.querySelector("[data-invopen]");
      if(b) b.click();
    }
    setTimeout(cb, 600);
  }
  /* وإعداداتُها مطويّةٌ بعد لَمِّ اللوح — تُفتح لتُبلغ قوائمُها */
  function openSet(cb){
    openW(function(){
      if(!d.querySelector("[data-invtrack]")){
        var b=d.querySelector("[data-invset]");
        if(b) b.click();
      }
      setTimeout(cb, 600);
    });
  }
  function setSel(sel, val, cb){
    var e=d.querySelector(sel);
    if(!e){ O.err.push("لا "+sel); cb(); return; }
    e.value=val; e.dispatchEvent(new w.Event("change",{bubbles:true}));
    setTimeout(cb, 800);
  }
  function dlg(fill, cb){
    setTimeout(function(){
      fill();
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
      setTimeout(cb, 800);
    }, 400);
  }
  function buy(name, q, p, cb){
    var b=d.querySelector("[data-holdbuy]");
    if(!b){ O.err.push("لا زرَّ شراء"); cb(); return; }
    b.click();
    dlg(function(){
      var f0=d.getElementById("df0"), f1=d.getElementById("df1"), f2=d.getElementById("df2");
      if(f0) f0.value=name; if(f1) f1.value=String(q); if(f2) f2.value=String(p);
    }, cb);
  }
  var Q=[
    function(n){ var t=d.querySelector('[data-tab="inv"]'); if(t) t.click();
                 setTimeout(function(){ openSet(n); }, 600); },
    function(n){ setSel('[data-invtrack]', "hold", function(){
                   snap("١ بُدّلت إلى ممتلكات"); openW(n); }); },
    function(n){ buy("أرامكو", 100, 50, function(){ snap("٢ شراء 100×50"); openW(n); }); },
    function(n){ buy("أرامكو", 100, 70, function(){ snap("٣ شراء 100×70"); openW(n); }); },
    function(n){ var f=d.querySelector("[data-holdp]");
                 if(!f){ O.err.push("لا حقلَ سعر"); n(); return; }
                 f.value="80"; f.dispatchEvent(new w.Event("change",{bubbles:true}));
                 setTimeout(function(){ snap("٤ صار السعر 80"); openW(n); }, 800); },
    function(n){ var b=d.querySelector("[data-holdsell]");
                 if(!b){ O.err.push("لا زرَّ بيع"); n(); return; }
                 b.click();
                 dlg(function(){
                   var f0=d.getElementById("df0"), f1=d.getElementById("df1");
                   if(f0) f0.value="100"; if(f1) f1.value="80";
                 }, function(){ snap("٥ بيع 100×80"); openW(n); }); },
    function(n){ /* شراءٌ بأكثرَ من النقد يُرفض */
                 buy("زيادة", 1000, 100, function(){ snap("٦ شراءٌ فوق النقد"); openW(n); }); },
    function(n){ openSet(function(){ setSel('[data-invtrack]', "total", function(){
                   var v=(S().invest||[])[0]||{};
                   O.finalVal = +v.val||0;
                   snap("٧ عادت قيمةً واحدة");
                   document.title="H:"+JSON.stringify(O);
                 }); }); }
  ];
  var i=0;
  (function step(){
    if(i>=Q.length){ document.title="H:"+JSON.stringify(O); return; }
    try{ Q[i++](step); }catch(e){ O.err.push("رمي: "+e.message); step(); }
  })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_hd.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=90000',
     '--user-data-dir=' + os.path.abspath('_hd_%d' % int(time.time())),
     '--window-size=1340,1800', '--dump-dom', BASE + '/_hd.html'],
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

m = re.search(r'<title>H:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_hd.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))
for x in o['steps']:
    print('  ' + x)
print('  القيمةُ بعد العودة: %s' % o.get('finalVal'))
for e in o['err']:
    print('  ✗ ' + e)

j = '\n'.join(o['steps'])
bad = list(o['err'])


def want(tag, frag):
    line = [l for l in o['steps'] if l.startswith(tag)]
    if not line:
        bad.append('%s: لم تجرِ الخطوة' % tag)
    elif frag not in line[0]:
        bad.append('%s: المنتظَر «%s» — والواقع «%s»'
                   % (tag, frag, line[0].split(':: ')[-1]))


want('١ بُدّلت', 'نقد=12000 ممتلكات=0 مجموع=12000')
want('٢ شراء', 'نقد=7000 ممتلكات=5000 مجموع=12000')
want('٣ شراء', 'متوسط=60')                       # ١٢٠٠٠ ÷ ٢٠٠
want('٣ شراء', 'نقد=0 ممتلكات=14000 مجموع=14000')
want('٤ صار السعر', 'مجموع=16000')
want('٥ بيع', 'نقد=8000')
want('٥ بيع', 'مجموع=16000')                     # البيعُ ينقل ولا يخلق
want('٥ بيع', 'كلفة=6000')                        # نصفُ الكلفة خرجت
want('٦ شراءٌ فوق النقد', 'مجموع=16000')          # رُفض فلم يتغيّر شيء
if str(o.get('finalVal')) != '16000':
    bad.append('العودةُ إلى القيمة الإجماليّة غيّرت المال (%s بدل 16000)'
               % o.get('finalVal'))
print()
print('النتيجة: ' + ('الممتلكاتُ تُحسب بلا خلقِ مالٍ ولا فقده' if not bad
                     else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
