# -*- coding: utf-8 -*-
"""الزكاةُ والتذكير: يحسب على اختيارك ولا يُفتي — ولا يُزعج بلا سبب.

الزكاةُ مالٌ يُخرَج، فخطأٌ في وعائها ليس خطأً في رقمٍ على شاشة. وأخطرُ
ما فيها أن يُدخل التطبيقُ في الوعاء ما وسمتَه أنت خارجَه.

فيُقاس على حالٍ فيها ثلاثُ محافظ، إحداها **أرضٌ للسكنى وسمتَها «لا
تُزكّى»** وقيمتُها أضعافُ ما سواها:

  ■ الوعاءُ يستثنيها — ولو دخلت لتضاعف ما يُخرَج أضعافاً
  ■ وحال الحولُ (٤٠٠ يوماً) والوعاءُ ٢٦٬٨٠٠ دون النصاب ٣٠٬٠٠٠ ⇒ **لا تحلّ**
  ■ فإن نزل النصابُ دون الوعاء ⇒ **تحلّ**، والمقدارُ ربعُ العشر
  ■ ولا يُنقص من مالك ريالٌ: القيمُ كما هي بعد الحساب

■ والتذكيرُ يعرض ما لم تُكتب قيمتُه هذا الشهر، **ولا يعرض** ما قيمتُه
  رصيدُ حسابٍ ولا ما يُحسب من ممتلكاته — فمن ذكّرك بما لا يحتاجك
  علّمتَ نفسَك ألّا تقرأ تذكيرَه.

■ وما تُركَ فارغاً في شاشة التحديث يبقى كما هو.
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
SRC = os.environ.get('ZK_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
PRV = time.strftime('%Y-%m', time.localtime(time.time() - 32 * 86400))
START = time.strftime('%Y-%m-%d', time.localtime(time.time() - 400 * 86400))

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 20000, 'extra': 0}, 'goals': [], 'wish': [],
    'zak': {'start': START, 'nisab': 30000},
    'accts': [{'id': 'a1', 'n': 'محفظة بنكيّة', 'bank': 'الراجحي', 'bal': 4000,
               'open': 4000, 'log': [], 'link': 'i:v4', 'kind': 'wallet'}],
    'invest': [
        {'id': 'v1', 'n': 'محفظة الأسهم', 'e': '📈', 'kind': 'self', 'mng': 'self',
         'type': 'stock', 'risk': 'high', 'track': 'total', 'm': 600,
         'val': 14200, 'in': 12000, 'zak': True,
         'hist': {PRV: 13500, CURM: 14200}, 'mv': []},
        # لم تُكتب قيمتُها هذا الشهر ⇒ تُذكِّر
        {'id': 'v2', 'n': 'أبيان', 'e': '🤖', 'kind': 'auto', 'mng': 'auto',
         'type': 'fund', 'risk': 'low', 'track': 'total', 'm': 400,
         'val': 8600, 'in': 8000, 'zak': True, 'hist': {PRV: 8300}, 'mv': []},
        # أرضٌ للسكنى — خارجَ الوعاء بوسمِ صاحبها
        {'id': 'v3', 'n': 'أرضٌ للسكنى', 'e': '🏘️', 'kind': 'self', 'mng': 'self',
         'type': 'estate', 'risk': 'mid', 'track': 'total', 'm': 0,
         'val': 200000, 'in': 200000, 'zak': False,
         'hist': {CURM: 200000}, 'mv': []},
        # قيمتُها رصيدُ حسابها ⇒ لا تُذكِّر
        {'id': 'v4', 'n': 'مربوطةٌ بحساب', 'e': '📊', 'kind': 'self', 'mng': 'self',
         'type': 'fund', 'risk': 'low', 'track': 'total', 'm': 0,
         'val': 0, 'in': 3000, 'zak': True, 'hist': {}, 'mv': []}]})
for i, c in enumerate(st['cats']):
    c['p'] = [1500, 900][i] if i < 2 else 0
    c['hidden'] = i >= 2 and c['k'] != 'invest'
    if c['k'] == 'invest':
        c['hidden'] = False
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

POT = 14200 + 8600 + 4000          # الموسومةُ بالزكاة — والأرضُ خارجَها

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function zakTxt(){
    var c=[].slice.call(d.querySelectorAll(".card")).filter(function(e){
      return e.querySelector(".zrow"); })[0];
    return c ? c.innerText.replace(/\\s+/g," ").trim() : "لا بطاقةَ زكاة";
  }
  function flagTxt(){
    var f=d.querySelector(".flag");
    return f ? f.innerText.replace(/\\s+/g," ").trim() : "";
  }
  var t=d.querySelector('[data-tab="inv"]'); if(t) t.click();
  setTimeout(function(){
    O.zak1 = zakTxt();
    O.due1 = !!d.querySelector(".card.zdue");
    O.flag = flagTxt();
    /* شاشةُ التحديث: أيُّ محافظَ تُعرض؟ */
    var b=d.querySelector("[data-invall]");
    if(!b){ O.err.push("لا زرَّ تحديث"); finish(); return; }
    b.click();
    setTimeout(function(){
      O.fields = [].slice.call(d.querySelectorAll(".dlg .f2 label"))
        .map(function(e){ return e.textContent.trim(); });
      /* يُكتب واحدٌ ويُترك الباقي فارغاً */
      var f0=d.getElementById("df0"); if(f0) f0.value="9200";
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
      setTimeout(function(){
        O.zak2 = zakTxt();
        O.flag2 = flagTxt();
        /* ثمّ يُخفَّض النصابُ دون الوعاء فتحلّ */
        var nf=d.querySelector("[data-zaknisab]");
        if(!nf){ O.err.push("لا حقلَ نصاب"); finish(); return; }
        nf.value="20000"; nf.dispatchEvent(new w.Event("change",{bubbles:true}));
        setTimeout(function(){
          O.zak3 = zakTxt();
          O.due3 = !!d.querySelector(".card.zdue");
          finish();
        }, 800);
      }, 900);
    }, 700);
  }, 1100);
  function finish(){
    var o=S();
    O.vals = (o.invest||[]).map(function(v){ return v.n+"="+v.val; });
    document.title="Z:"+JSON.stringify(O);
  }
};
</script></body>"""

io.open(os.path.join(ROOT, '_zk.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_zk_%d' % int(time.time())),
     '--window-size=1340,2000', '--dump-dom', BASE + '/_zk.html'],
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

m = re.search(r'<title>Z:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_zk.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))
print('  الوعاءُ أوّلاً : %s' % (o.get('zak1') or '')[:90])
print('  التذكير       : %s' % (o.get('flag') or '—')[:80])
print('  شاشةُ التحديث : %s' % ' | '.join(o.get('fields') or []))
print('  بعد التحديث   : %s' % (o.get('zak2') or '')[:70])
print('  بعد خفض النصاب: %s' % (o.get('zak3') or '')[:70])
print('  القيم         : %s' % ' | '.join(o.get('vals') or []))

bad = list(o['err'])
z1 = o.get('zak1') or ''
if '26,800' not in z1:
    bad.append('الوعاءُ ليس %d — لعلّ الأرضَ دخلت وهي موسومةٌ «لا تُزكّى» (%s)'
               % (POT, z1[:70]))
if 'أرض' in (o.get('fields') and ' '.join(o['fields']) or ''):
    bad.append('التذكيرُ عرض الأرضَ وقيمتُها مكتوبةٌ هذا الشهر')
fl = ' '.join(o.get('fields') or [])
if 'مربوطة' in fl:
    bad.append('التذكيرُ عرض محفظةً قيمتُها رصيدُ حسابها')
if 'أبيان' not in fl:
    bad.append('التذكيرُ لم يعرض «أبيان» ولم تُكتب قيمتُها هذا الشهر')
if len(o.get('fields') or []) != 1:
    bad.append('شاشةُ التحديث عرضت %d محفظةً والمنتظَر واحدة'
               % len(o.get('fields') or []))
if o.get('due1'):
    bad.append('حلّت الزكاةُ والوعاءُ %d دون النصاب 30,000' % POT)
if not o.get('due3'):
    bad.append('لم تحلّ الزكاةُ بعد نزول النصاب دون الوعاء')
z3 = o.get('zak3') or ''
if 'زكاتُك' not in z3:
    bad.append('لم يُعرض مقدارُ الزكاة بعد حلولها')
vals = ' | '.join(o.get('vals') or [])
if 'أرضٌ للسكنى=200000' not in vals:
    bad.append('قيمةُ الأرض تغيّرت — والحسابُ لا يمسّ مالاً')
if 'أبيان=9200' not in vals:
    bad.append('التحديثُ لم يُكتب')
print()
print('النتيجة: ' + ('يحسب على اختيارك ولا يُزعج بلا سبب' if not bad
                     else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
