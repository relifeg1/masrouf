# -*- coding: utf-8 -*-
"""قرشان لا أكثر: في المخزون وفي الحقول.

`fmt` تُدوِّر عند العرض، فالعينُ لا ترى العطب. لكنّ الرقمَ المخزون كان
يحمل ضجيجَ الفاصلة العائمة ويظهر خاماً حيث لا يمرّ على `fmt`: في قيمة
الحقل. رآه صاحبُه في الاشتراكات: `170.95000000000002`.

فيُقاس أمران بعد ضربٍ يُنتج الكسور عمداً:

■ المخزون — كلُّ حقل مالٍ في البيانات المحفوظة
■ الشاشة — كلُّ حقلٍ يُكتب فيه، وكلُّ رقمٍ معروض

ويُبدأ من حالةٍ فيها الضجيجُ مسبقاً، ليُقاس أنّ الفتحَ وحدَه ينظّفها.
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
SRC = os.environ.get('CT_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 12000.0000000001, 'extra': 242},
           'goals': [{'id': 'g1', 'n': 'الطوارئ', 'e': '🛟', 'c': '#0F7355',
                      'mode': 'fixed', 'target': 30000, 'mult': 1,
                      'saved': 4000.3300000000004, 'm': 800, 'date': '',
                      'arch': False}],
           'invest': [{'id': 'v1', 'n': 'محفظة', 'e': '📈', 'm': 400,
                       'val': 12000.170000000002}],
           'accts': [{'id': 'a1', 'n': 'الراجحي', 'bank': 'الراجحي',
                      'bal': 9000.949999999999, 'open': 8000, 'log': [],
                      'link': 'ops', 'kind': 'bank'}]})
for i, c in enumerate(st['cats']):
    c['p'] = [442, 900, 400][i] if i < 3 else 0
    c['hidden'] = i >= 3
    c['at'] = NOW
# فروعٌ بكسورٍ تُنتج طرحاً غير منتهٍ: ٤٤٢ − (١٧٠٫٠٥ + ١٠١) = 170.95000000000002
st['cats'][0]['subs'] = [{'id': 'sa', 'n': 'الجوال', 'p': 170.05, 't': 'var'},
                         {'id': 'sb', 'n': 'الوليد', 'p': 101, 't': 'var'}]
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW,
                       'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:1400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, OUT={ bad:[], note:[] };
  function deep(v){
    /* ثلاثةُ كسورٍ فأكثر: ما لا يكون مالاً */
    var s=String(v);
    var m=/\\.(\\d+)$/.exec(s);
    return !!(m && m[1].length > 2);
  }
  var MF=["p","cap","full","a","m","pm","saved","target","val","bal","open",
          "price","paid","run","wait","salary","extra"];
  function scan(o, path){
    if(!o || typeof o !== "object") return;
    if(Array.isArray(o)){ o.forEach(function(x,i){ scan(x, path+"["+i+"]"); }); return; }
    for(var k in o){
      var v=o[k];
      if(v && typeof v === "object"){ scan(v, path+"."+k); continue; }
      if(typeof v !== "number") continue;
      if(MF.indexOf(k) < 0 && !/^(dist|plan)/.test(path)) continue;
      if(deep(v)) OUT.bad.push("مخزون " + path + "." + k + " = " + v);
    }
  }
  function fields(){
    /* كلُّ حقلٍ يُكتب فيه · وكلُّ رقمٍ يُعرض */
    [].slice.call(d.querySelectorAll("#root input")).forEach(function(e){
      if(e.type === "file" || e.type === "checkbox") return;
      if(deep(e.value)) OUT.bad.push("حقل " + (e.getAttribute("data-quick")
        || e.getAttribute("data-plan") || e.getAttribute("data-sub")
        || e.className) + " = " + e.value);
    });
    var t = d.getElementById("root").innerText || "";
    var m2 = t.match(/\\d+\\.\\d{3,}/g);
    if(m2) OUT.bad.push("معروض: " + m2.slice(0,4).join(" · "));
  }
  var TABS=["dash","plan","spend","env","accts","inv","rep","year","wish"], i=0;
  (function step(){
    if(i>=TABS.length){ finish(); return; }
    var t=TABS[i++];
    var b=d.querySelector('[data-tab="'+t+'"]'); if(b) b.click();
    setTimeout(function(){ fields(); step(); }, 300);
  })();
  function finish(){
    /* ثمّ يُكتب رقمٌ بكسرٍ ويُقاس أثرُه */
    var sp=d.querySelector('[data-tab="spend"]'); if(sp) sp.click();
    setTimeout(function(){
      var q=d.querySelector("input[data-quick]");
      if(q){ q.value="333.339"; q.dispatchEvent(new w.Event("change",{bubbles:true})); }
      setTimeout(function(){
        fields();
        var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
        scan(o, "");
        OUT.note.push("بنزين.subs[0].p=" + (((o.cats||[])[0]||{}).subs||[{}])[0].p);
        OUT.note.push("المُدَّخر=" + (((o.goals||[])[0])||{}).saved
          + " المحفظة=" + (((o.invest||[])[0])||{}).val
          + " الرصيد=" + (((o.accts||[])[0])||{}).bal
          + " الراتب=" + ((o.income||{}).salary));
        var it=((o.months||{})["%M%"]||{}).items||[];
        OUT.note.push("العمليات=" + it.map(function(x){ return x.a; }).join(","));
        document.title="C:"+JSON.stringify(OUT);
      }, 700);
    }, 400);
  }
};
</script></body>"""

io.open(os.path.join(ROOT, '_ct.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC).replace('%M%', CURM))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_ct_%d' % int(time.time())),
     '--window-size=1340,1400', '--dump-dom', BASE + '/_ct.html'],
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

m = re.search(r'<title>C:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_ct.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
res = json.loads(m.group(1))
for x in res['note']:
    print('  ' + x)
for b in res['bad'][:10]:
    print('  ✗ ' + b)
print()
print('النتيجة: ' + ('قرشان لا أكثر' if not res['bad']
                     else '%d موضعاً بكسورٍ زائدة' % len(res['bad'])))
raise SystemExit(0 if not res['bad'] else 1)
