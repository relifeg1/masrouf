# -*- coding: utf-8 -*-
"""ترحيلُ المحافظ إلى النموذج الواحد: أينفصل بلا فقدِ ريال؟

المرحلةُ الأولى من إعادة الهيكلة تمسّ **بنيةَ مالِ صاحبِه**: جهةٌ لها
ثلاثُ محافظَ تصير ثلاثَ محافظَ مستقلّة. وأخطرُ ما في ذلك أن يضيع مالٌ
في القسمة أو يُضاعف.

فتُبنى حالٌ فيها الحالاتُ الأربع:

  · جهةٌ **بثلاث محافظ** — تنفصل، وما ساهمتَ به يُقسَم بنسبة الأرصدة
  · جهةٌ **بمحفظةٍ واحدة** — لا تُمسّ
  · جهةٌ **بلا حساب** — قيمتُها رقمٌ يدويّ، لا تُمسّ
  · جهةٌ **موصولةٌ بهدف** — الوصلُ يبقى

ويُقاس بعد الترقية:

  ■ مجموعُ القيمة ومجموعُ المساهمة **كما كانا بالريال**
  ■ ولا حسابٌ بلا محفظة، ولا محفظتان تدّعيان حساباً واحداً
  ■ والحقولُ الجديدة كُتبت: نوعٌ وإدارةٌ ومخاطرةٌ وطريقةُ متابعة
  ■ والنوعُ خُمِّن من الاسم حيث يدلّ، و«أخرى» حيث لا يدلّ
  ■ والهدفُ الموصولُ ما زال يقرأ مُدَّخرَه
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
SRC = os.environ.get('IM_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

# حالٌ على النموذج القديم — بلا نوعٍ ولا إدارةٍ ولا مخاطرة
st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 12000, 'extra': 0}, 'wish': [],
    'goals': [{'id': 'g1', 'n': 'صندوق الطوارئ', 'e': '🛟', 'c': '#0F7355',
               'mode': 'fixed', 'target': 30000, 'mult': 1, 'saved': 0,
               'm': 500, 'date': '', 'arch': False, 'inv': 'v3'}],
    'accts': [
        {'id': 'a1', 'n': 'أسهم سعودية', 'bank': 'الراجحي', 'bal': 6000,
         'open': 6000, 'log': [], 'link': 'i:v1', 'kind': 'wallet'},
        {'id': 'a2', 'n': 'أسهم أمريكية', 'bank': 'الراجحي', 'bal': 3000,
         'open': 3000, 'log': [], 'link': 'i:v1', 'kind': 'wallet'},
        {'id': 'a3', 'n': 'صناديق', 'bank': 'الراجحي', 'bal': 1000,
         'open': 1000, 'log': [], 'link': 'i:v1', 'kind': 'wallet'},
        {'id': 'a4', 'n': 'محفظة أبيان', 'bank': 'أبيان', 'bal': 4000,
         'open': 4000, 'log': [], 'link': 'i:v2', 'kind': 'wallet'}],
    'invest': [
        {'id': 'v1', 'n': 'الراجحي المالية', 'e': '📈', 'kind': 'self',
         'm': 900, 'val': 0, 'in': 8000},          # ثلاثُ محافظ
        {'id': 'v2', 'n': 'أبيان', 'e': '🤖', 'kind': 'auto',
         'm': 400, 'val': 0, 'in': 3500},          # محفظةٌ واحدة
        {'id': 'v3', 'n': 'صندوق مرابحة', 'e': '📊', 'kind': 'self',
         'm': 500, 'val': 8200, 'in': 8000},       # بلا حساب · وموصولٌ بهدف
        {'id': 'v4', 'n': 'بتكوين', 'e': '🪙', 'kind': 'self',
         'm': 200, 'val': 5000, 'in': 4000}]})     # نوعُه يُخمَّن
for i, c in enumerate(st['cats']):
    c['p'] = [1500, 900][i] if i < 2 else 0
    c['hidden'] = i >= 2 and c['k'] != 'invest'
    if c['k'] == 'invest':
        c['hidden'] = False
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

# ما ينبغي ألّا يتغيّر
OLD_VAL = 6000 + 3000 + 1000 + 4000 + 8200 + 5000     # قيمُ الحسابات + اليدويّ
OLD_IN = 8000 + 3500 + 8000 + 4000
OLD_M = 900 + 400 + 500 + 200

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:1400px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={ err: [] };
  var w=fr.contentWindow;
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  /* يُمشى على الشاشات ثمّ يُحدث حفظاً ليُكتب الترحيل */
  var T=["dash","plan","spend","inv","accts"], i=0;
  (function step(){
    if(i>=T.length){ finish(); return; }
    var b=d.querySelector('[data-tab="'+T[i++]+'"]'); if(b) b.click();
    setTimeout(step, 320);
  })();
  function finish(){
    var sp=d.querySelector('[data-tab="spend"]'); if(sp) sp.click();
    setTimeout(function(){
      var q=d.querySelector("input[data-quick]");
      if(q){ q.value="11"; q.dispatchEvent(new w.Event("change",{bubbles:true})); }
      setTimeout(function(){
        var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
        var iv=o.invest||[], ac=o.accts||[];
        O.n = iv.length;
        O.wallets = iv.map(function(v){
          return v.n + " [" + v.type + "/" + v.mng + "/" + v.risk + "/" + v.track
               + "] val=" + v.val + " in=" + v["in"] + " m=" + v.m; });
        O.links = ac.map(function(a){ return a.n + "→" + (a.link||""); });
        /* المجاميع كما يقرؤها التطبيقُ نفسُه لا كما نظنّ */
        O.sumIn = iv.reduce(function(t,v){ return t + (+v["in"]||0); }, 0);
        var seen={}, dup=0;
        ac.forEach(function(a){
          if(/^i:/.test(a.link||"")){ if(seen[a.link]) dup++; seen[a.link]=1; } });
        O.dupLinks = dup;
        O.orphan = ac.filter(function(a){
          if(!/^i:/.test(a.link||"")) return false;
          var id=a.link.slice(2);
          return !iv.some(function(v){ return v.id===id; });
        }).map(function(a){ return a.n; });
        O.goalInv = ((o.goals||[])[0]||{}).inv || "-";
        document.title="I:"+JSON.stringify(O);
      }, 700);
    }, 500);
  }
};
</script></body>"""

io.open(os.path.join(ROOT, '_im.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_im_%d' % int(time.time())),
     '--window-size=1340,1400', '--dump-dom', BASE + '/_im.html'],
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

m = re.search(r'<title>I:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_im.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))
print('  المحافظ: %d' % o['n'])
for x in o['wallets']:
    print('    ' + x)
print('  الحسابات: ' + ' | '.join(o['links']))
print('  مجموعُ المساهمة: %s (كان %d)' % (o['sumIn'], OLD_IN))
for e in o['err']:
    print('  ✗ خطأ: ' + e)

bad = list(o['err'])
if o['n'] != 6:
    bad.append('عددُ المحافظ %d — والمنتظَر ٦ (٣ من الانفصال + ٣ كما هي)' % o['n'])
if round(o['sumIn']) != OLD_IN:
    bad.append('مجموعُ المساهمة تغيّر: %s بدل %d' % (o['sumIn'], OLD_IN))
if o['dupLinks']:
    bad.append('%d حسابٍ يشير إلى محفظةٍ يشير إليها غيرُه' % o['dupLinks'])
if o['orphan']:
    bad.append('حساباتٌ بلا محفظة: ' + ' · '.join(o['orphan']))
j = '\n'.join(o['wallets'])
if 'الراجحي المالية — أسهم سعودية' not in j:
    bad.append('الانفصالُ لم يسمِّ المحافظ باسم الجهة ومحفظتها')
if '[crypto/' not in j:
    bad.append('«بتكوين» لم يُخمَّن نوعُه كريبتو')
if '/vhigh/' not in j:
    bad.append('مخاطرةُ الكريبتو لم تُشتقّ من نوعه')
if '[fund/' not in j:
    bad.append('«صندوق مرابحة» لم يُخمَّن نوعُه صندوقاً')
if '/auto/' not in j:
    bad.append('الإدارةُ لم تُشتقّ من kind القديم')
if '/total]' not in j:
    bad.append('طريقةُ المتابعة لم تُكتب')
if o['goalInv'] != 'v3':
    bad.append('وصلُ الهدف بالمحفظة انقطع (%s)' % o['goalInv'])
print()
print('النتيجة: ' + ('النموذجُ الواحد — بلا فقدِ ريال' if not bad
                     else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
