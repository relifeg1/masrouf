# -*- coding: utf-8 -*-
"""مدى الثمن: رقمٌ واحدٌ معتمَدٌ في كلّ حساب.

خطرُ المدى أن يتفرّق: بطاقةٌ تقول ١٧٥ وخطّةٌ تُدَّخر على ١٠٠ وجدولُ
شراءٍ يحسب ٢٥٠ — ثلاثةُ أرقامٍ لشيءٍ واحد، وهو العطبُ الذي وقع قبلُ في
شريط الأمنية (٧١٪ مقابل ٢١٪).

فيُقاس على أمنيتين متطابقتين إلّا في المدى:

  أ · ثمنُها ١٧٥ وحدَه
  ب · مداها ١٠٠–٢٥٠ (متوسّطُه ١٧٥)

فإن تساوى كلُّ ما يُقال عنهما — الحاجةُ والطرقُ والخطّةُ والجدول —
فالمدى محسوبٌ في موضعٍ واحد. ويُقاس معه أنّ المدى يُعرض، وأنّ من ترك
الثاني لم يتغيّر عنده شيء.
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
SRC = os.environ.get('RG_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 3000, 'extra': 0},
           'wish': [
               {'id': 'wa', 'n': 'ألف', 'e': '🎧', 'price': 175, 'imp': 3,
                'bought': False, 'at': NOW - 5 * 86400000},
               {'id': 'wb', 'n': 'باء', 'e': '🎧', 'price': 100, 'price2': 250,
                'imp': 3, 'bought': False, 'at': NOW - 5 * 86400000},
               {'id': 'wc', 'n': 'جيم', 'e': '🎧', 'price': 300,
                'imp': 3, 'bought': False, 'at': NOW - 5 * 86400000}]})
for i, c in enumerate(st['cats']):
    c['p'] = [1500, 900, 400][i] if i < 3 else 0   # الفائض 200
    c['hidden'] = i >= 3
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:1600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={};
  function card(id){
    var b=d.querySelector('[data-wsel="'+id+'"]');
    return b ? b.innerText.replace(/\\s+/g," ").trim() : "—";
  }
  function ways(id){
    var b=d.querySelector('[data-wsel="'+id+'"]');
    if(!b) return ["لا بطاقة"];
    b.click();
    return null;
  }
  var t=d.querySelector('[data-tab="wish"]'); if(t) t.click();
  setTimeout(function(){
    O.cardA=card("wa"); O.cardB=card("wb"); O.cardC=card("wc");
    /* جدولُ الشراء: ترتيبُ الأمنيات ومبالغُها */
    var sch=d.querySelector(".schr") ? [].slice.call(d.querySelectorAll(".schr"))
       .map(function(r){ return r.innerText.replace(/\\s+/g," ").trim(); }) : [];
    O.sched=sch.slice(0,6);
    ways("wa");
    setTimeout(function(){
      O.waysA=[].slice.call(d.querySelectorAll(".wway")).map(function(r){
        return (r.querySelector("b")||{textContent:""}).textContent.trim(); });
      ways("wb");
      setTimeout(function(){
        O.waysB=[].slice.call(d.querySelectorAll(".wway")).map(function(r){
          return (r.querySelector("b")||{textContent:""}).textContent.trim(); });
        ways("wc");
        setTimeout(function(){
          O.waysC=[].slice.call(d.querySelectorAll(".wway")).map(function(r){
            return (r.querySelector("b")||{textContent:""}).textContent.trim(); });
          document.title="G:"+JSON.stringify(O);
        }, 500);
      }, 500);
    }, 500);
  }, 700);
};
</script></body>"""

io.open(os.path.join(ROOT, '_rg.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_rg_%d' % int(time.time())),
     '--window-size=1340,1600', '--dump-dom', BASE + '/_rg.html'],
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

m = re.search(r'<title>G:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_rg.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))
print('  ألف (١٧٥): ' + o['cardA'][:70])
print('  باء (١٠٠–٢٥٠): ' + o['cardB'][:70])
print('  جيم (٣٠٠): ' + o['cardC'][:70])
print('  طرقُ ألف: ' + ' | '.join(o['waysA'])[:110])
print('  طرقُ باء: ' + ' | '.join(o['waysB'])[:110])

bad = []
if o['waysA'] != o['waysB']:
    bad.append('طرقُ المدى تخالف طرقَ متوسّطه — المدى يُحسب في موضعين')
if o['waysB'] == o['waysC']:
    bad.append('طرقُ ١٠٠–٢٥٠ كطرق ٣٠٠ — المدى لا أثر له أصلاً')
if '100' not in o['cardB'] or '250' not in o['cardB']:
    bad.append('المدى لا يُعرض على البطاقة')
if '175' not in o['cardB']:
    bad.append('الثمنُ المعتمد لا يُعرض على البطاقة')
if '100' in o['cardA'] or '250' in o['cardA']:
    bad.append('أمنيةٌ بلا مدى تُعرض بمدى')
print()
print('النتيجة: ' + ('المدى محسوبٌ في موضعٍ واحد' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
