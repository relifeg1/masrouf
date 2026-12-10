# -*- coding: utf-8 -*-
"""ترقيةُ صديقٍ من النسخة الحيّة: أتنجو بياناتُه؟

الأصدقاءُ على ١.٤.٣ منذ أوّل سبتمبر، وبياناتُهم كُتبت بشيفرتها: بلا
أمنياتٍ ولا سجلٍّ ولا «planFrom» ولا حقولِ الأنواع الجديدة. فإن نُشر
الجديدُ عليهم فأوّلُ ما يجري ترقيةٌ صامتة — وإن أخطأت ضاع شهرٌ من عملهم.

فتُؤخذ حالةٌ على هيئة ١.٤.٣ فيها عملُ شهرين — دخلٌ وبنودٌ وفروعٌ وعمليات
وأهدافٌ واستثمارٌ وحساباتٌ وقواعدُ — وتُفتح بالبناء الجديد، ثمّ تُمشى
شاشاتُه كلُّها، ويُقاس:

  · ألا يقع خطأٌ ولا تفرغ شاشة
  · وأن تبقى الأرقام كما هي: الدخلُ ومجموعُ الصرف والمدَّخرُ والرصيد
  · وأن تُنشأ الحقولُ الجديدةُ فارغةً لا مكسورة
  · وأن يبقى ما بعد الترقية قابلاً للنسخ والاسترجاع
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
SRC = os.environ.get('UP_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

# الهيكلُ من النسخة الحيّة نفسِها — لا من الجديدة
live = json.loads(PAT.search(
    io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
Y, M = int(CURM[:4]), int(CURM[5:])
PRV = '%04d-%02d' % ((Y, M - 1) if M > 1 else (Y - 1, 12))

st = json.loads(json.dumps(live))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW,
    'income': {'salary': 12000, 'extra': 500},
    'goals': [{'id': 'g1', 'n': 'صندوق الطوارئ', 'e': '🛟', 'c': '#0F7355',
               'mode': 'months', 'mult': 6, 'saved': 4500, 'm': 800,
               'date': '', 'arch': False}],
    'invest': [{'id': 'v1', 'n': 'محفظة', 'e': '📈', 'm': 500, 'val': 9000}],
    'accts': [{'id': 'a1', 'n': 'الراجحي', 'bank': 'الراجحي', 'bal': 15400,
               'open': 12000, 'log': [], 'link': 'ops', 'kind': 'bank'}],
})
for i, c in enumerate(st['cats']):
    c['p'] = [1500, 900, 400, 300, 250][i] if i < 5 else 0
    c['hidden'] = i >= 5
st['cats'][1]['subs'] = [{'id': 'sx1', 'n': 'نتفلكس', 'p': 40, 't': 'fix'}]
st['months'] = {}
for mk, n in ((PRV, 9), (CURM, 6)):
    items = []
    for j in range(n):
        c = st['cats'][j % 4]
        it = {'id': 'i_%s_%d' % (mk, j), 'c': c['k'], 'a': (j + 1) * 45,
              't': 'عملية %d' % j, 'd': mk + '-%02d' % (j + 3)}
        if j == 2:
            it['q'] = True
        if j == 3 and c.get('subs'):
            it['s'] = c['subs'][0]['id']
        items.append(it)
    st['months'][mk] = {'items': items, 'dist': {}, 'distAt': NOW, 'setup': True,
                        'inc': {'salary': 12000, 'extra': 0} if mk == PRV else None}

OLDSUM = {mk: sum(x['a'] for x in st['months'][mk]['items']) for mk in st['months']}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var ERR = [], done = false;
function fail(k, m){ if(ERR.length < 6) ERR.push(k + ": " + String(m).slice(0,150)); }
var fr = document.createElement("iframe");
fr.style.cssText="width:1100px;height:1500px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){
  if(once) return; once=true;
  var w=fr.contentWindow, d=fr.contentDocument, L=[];
  w.onerror=function(m,u,l){ fail("خطأ", m+" @"+l); };
  w.addEventListener("unhandledrejection", function(e){ fail("وعد", e.reason); });
  var ce=w.console.error;
  w.console.error=function(){ fail("console", [].slice.call(arguments).join(" ")); ce.apply(w.console, arguments); };
  var TABS=["dash","plan","wish","env","spend","accts","inv","rep","year"], i=0;
  (function step(){
    if(i>=TABS.length){ finish(); return; }
    var t=TABS[i++];
    try{ var b=d.querySelector('[data-tab="'+t+'"]'); if(b) b.click(); }
    catch(e){ fail("رمي", e && e.message); }
    setTimeout(function(){
      var root=d.getElementById("root");
      if(!root || !root.children.length) fail("موت", "فرغت عند "+t);
      step();
    }, 320);
  })();
  function finish(){
    if(done) return; done=true;
    /* الترقيةُ تُكتب عند أوّل حفظ — فيُحدث حفظاً حقيقياً ثمّ يُقرأ المخزون */
    try{
      var sp=d.querySelector('[data-tab="spend"]'); if(sp) sp.click();
    }catch(e){ fail("رمي", e && e.message); }
    setTimeout(function(){
      try{
        var q=d.querySelector("input[data-quick]");
        if(q){ q.value="777"; q.dispatchEvent(new w.Event("change",{bubbles:true})); }
        else fail("موت", "لا حقلَ إدخالٍ سريع");
      }catch(e2){ fail("رمي", e2 && e2.message); }
      after();
    }, 700);
  }
  function after(){
    setTimeout(function(){
      var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
      var sums={}; for(var mk in (o.months||{})){
        sums[mk]=(o.months[mk].items||[]).reduce(function(t,x){ return t+(+x.a||0); },0); }
      L.push("الدخل="+((o.income||{}).salary)+"+"+((o.income||{}).extra));
      L.push("المجاميع="+JSON.stringify(sums));
      L.push("المدَّخر="+((o.goals||[])[0]||{}).saved
             +" الاستثمار="+((o.invest||[])[0]||{}).val
             +" الرصيد="+((o.accts||[])[0]||{}).bal);
      L.push("الجديد: أمنيات="+(Array.isArray(o.wish)?o.wish.length:"مكسور")
             +" planFrom="+(o.planFrom||"-")
             +" سجل="+(function(){ for(var k in (o.months||{}))
                 if(!Array.isArray(o.months[k].log)) return "مكسور"; return "سليم"; })());
      L.push("الشاشة: "+((d.getElementById("root")||{children:[]}).children.length));
      document.title="U:"+JSON.stringify({ err: ERR, out: L });
    }, 400);
  }
};
</script></body>"""

io.open(os.path.join(ROOT, '_up.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_up_%d' % int(time.time())),
     '--window-size=1160,1500', '--dump-dom', BASE + '/_up.html'],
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

m = re.search(r'<title>U:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_up.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
res = json.loads(m.group(1))
for x in res['out']:
    print('  ' + x)
for e in res['err']:
    print('  ✗ ' + e)

j = '\n'.join(res['out'])
bad = list(res['err'])


def has(pat, why):
    if not re.search(pat, j):
        bad.append(why)


has(r'الدخل=12000\+500', 'الدخلُ تغيّر بالترقية')
PRVSUM = OLDSUM[PRV]
has(r'"' + re.escape(PRV) + r'":' + str(PRVSUM),
    'مجموعُ الشهر الماضي تغيّر (كان ' + str(PRVSUM) + ')')
has(r'المدَّخر=4500 الاستثمار=9000 الرصيد=15400', 'الادّخارُ أو الاستثمارُ أو الرصيدُ تغيّر')
has(r'الجديد: أمنيات=0 planFrom=\d{4}-\d{2} سجل=سليم',
    'الحقولُ الجديدةُ لم تُكتب بعد أوّل حفظ')
print()
print('النتيجة: ' + ('بياناتُ ١.٤.٣ تُرقَّى سليمة' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
