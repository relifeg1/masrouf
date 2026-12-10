# -*- coding: utf-8 -*-
"""شاشةُ السنة تفتح بنودَها وتضمّ الاستثمارَ والادخار.

يُقاس على حالٍ فيها: اشتراكاتٌ بثلاثةِ فروعٍ لها صرفُها، ومحفظتان
إيداعُهما ٣٠٠ و٢٠٠، وهدفٌ دخله ٥٠٠:

  ■ ضغطُ «اشتراكات» في الدفتر يفتح **ثلاثةَ فروع** — وخانةُ الفرع تُكتب
  ■ وضغطُه في «البنود عبر السنة» يفتحها كذلك
  ■ والاستثمارُ يفتح على **محافظه** لا على فروعٍ لا يملكها
  ■ وصفُّه في الجدولين رقمٌ واحد: **الإيداع** ٥٠٠ لا العمليّات
  ■ والادخارُ مجموعةٌ في الجدول: هدفٌ بـ ٥٠٠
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
SRC = os.environ.get('YF_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
CUR = int(CURM[5:]) - 1

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 9000, 'extra': 0}, 'wish': [], 'accts': [],
    'year': CURM[:4], 'invCap': 0,
    'goals': [{'id': 'g1', 'n': 'صندوق الطوارئ', 'e': '🛟', 'c': '#3b82f6',
               'm': 500, 'tg': 20000, 'saved': 0}],
    'invest': [
        {'id': 'v1', 'n': 'محفظة أ', 'e': '📈', 'kind': 'self', 'mng': 'self',
         'type': 'other', 'risk': 'mid', 'track': 'total', 'm': 300,
         'val': 300, 'in': 300, 'zak': True, 'hist': {CURM: 300}, 'mv': []},
        {'id': 'v2', 'n': 'محفظة ب', 'e': '💹', 'kind': 'self', 'mng': 'self',
         'type': 'other', 'risk': 'mid', 'track': 'total', 'm': 200,
         'val': 200, 'in': 200, 'zak': True, 'hist': {CURM: 200}, 'mv': []}]})
SUBS = [{'id': 's1', 'n': 'بثّ', 'p': 60}, {'id': 's2', 'n': 'تخزين', 'p': 20},
        {'id': 's3', 'n': 'موسيقى', 'p': 30}]
for c in st['cats']:
    c['hidden'] = c['k'] not in ('grocery', 'subsc', 'invest')
    c['p'] = 1000 if c['k'] == 'grocery' else (500 if c['k'] == 'invest' else 0)
    if c['k'] == 'subsc':
        c['subs'] = json.loads(json.dumps(SUBS))
        c['p'] = 110

# صرفُ الفروع: ٦٠ و٢٠ و٣٠ · والاستثمارُ إيداعٌ ٥٠٠ لا عمليّة
items = [{'id': 'q1', 'c': 'subsc', 's': '%s' % sid, 'a': a, 'q': True,
          't': 'إدخال سريع', 'd': CURM + '-02'}
         for sid, a in (('s1', 60), ('s2', 20), ('s3', 30))]
items.append({'id': 'g0', 'c': 'grocery', 'a': 400, 't': '', 'd': CURM + '-03'})
st['months'] = {CURM: {'items': items, 'dist': {'i:v1': 300, 'i:v2': 200,
                                               'g:g1': 500},
                       'distAt': NOW, 'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1500px;height:3000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={ err: [] };
  fr.contentWindow.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  function rowOf(tbl, name){
    var out=null;
    [].slice.call(d.querySelectorAll(tbl+" tbody tr")).forEach(function(tr){
      var cn=tr.querySelector(".cn");
      /* رأسُ المجموعة اسمٌ لا صفٌّ — يُتخطّى */
      if(!out && cn && !tr.classList.contains("ygrp")
         && cn.textContent.indexOf(name)>=0){
        out=[].slice.call(tr.querySelectorAll("td")).slice(1,13).map(function(td){
          var i=td.querySelector("input"), t=i?i.value:SAR(td.textContent).trim();
          t=(t||"").replace(/[,\\u00b7\\s]/g,"");
          return t===""?0:(parseFloat(t)||0);
        });
      }
    });
    return out;
  }
  function kids(tbl){
    return [].slice.call(d.querySelectorAll(tbl+" tbody tr.ykid .cn"))
      .map(function(x){ return x.textContent.replace(/\\s+/g," ").trim(); });
  }
  function fold(tbl, name, cb){
    var b=null;
    [].slice.call(d.querySelectorAll(tbl+" [data-yfold]")).forEach(function(x){
      if(!b && x.textContent.indexOf(name)>=0) b=x; });
    if(!b){ O.err.push("لا مقبضَ فتحٍ لـ "+name+" في "+tbl); cb(); return; }
    b.click(); setTimeout(cb, 700);
  }
  var t=d.querySelector('[data-tab="year"]'); if(t) t.click();
  setTimeout(function(){
    var lo=d.querySelector('[data-ledopen]'); if(lo && !d.querySelector('[data-ledmode]')) lo.click();
    var sp=d.querySelector('[data-ledmode="spend"]'); if(sp) sp.click();
    setTimeout(function(){
      O.ledInv = rowOf(".ledger", "استثمار");
      O.yInv   = rowOf(".ygrid:not(.ledger)", "استثمار");
      O.yGoal  = rowOf(".ygrid:not(.ledger)", "صندوق الطوارئ");
      O.grp    = [].slice.call(d.querySelectorAll(".ygrid tr.ygrp .cn"))
                   .map(function(x){ return x.textContent.trim(); });
      fold(".ledger", "اشتراكات", function(){
        O.ledKids = kids(".ledger");
        /* خانةُ الفرع تُكتب: ستّون تصير مئةً */
        var inp=null;
        [].slice.call(d.querySelectorAll(".ledger [data-ledsub]")).forEach(function(x){
          if(!inp && x.getAttribute("data-ledsub").indexOf("|s1|")>=0
             && x.getAttribute("data-ledsub").indexOf("%CURM%")>=0) inp=x; });
        O.subEditable = !!inp;
        if(inp){ inp.value="100";
          inp.dispatchEvent(new fr.contentWindow.Event("change",{bubbles:true})); }
        setTimeout(function(){
          var o2={}; try{ o2=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
          var m2=(o2.months||{})["%CURM%"]||{};
          O.s1 = ((m2.items||[]).filter(function(x){ return x.s==="s1"; })
                  .reduce(function(a,x){ return a+ (x.a||0); },0));
          fold(".ledger", "استثمار", function(){
            O.ledInvKids = kids(".ledger");
            fold(".ygrid:not(.ledger)", "اشتراكات", function(){
              O.yKids = kids(".ygrid:not(.ledger)");
              document.title="Y:"+JSON.stringify(O);
            });
          });
        }, 900);
      });
    }, 800);
  }, 1300);
};
</script></body>"""

io.open(os.path.join(ROOT, '_yf.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%CURM%', CURM)
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_yf_%d' % int(time.time())),
     '--window-size=1560,3000', '--dump-dom', BASE + '/_yf.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_yf.html'))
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

m = re.search(r'<title>Y:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
o = json.loads(m.group(1))

print('  استثمارٌ في الدفتر : %s' % ((o.get('ledInv') or [None] * 12)[CUR],))
print('  استثمارٌ في الجدول : %s' % ((o.get('yInv') or [None] * 12)[CUR],))
print('  ادخارٌ في الجدول   : %s' % ((o.get('yGoal') or [None] * 12)[CUR],))
print('  مجموعاتُ الجدول    : %s' % ' · '.join(o.get('grp') or []))
print('  فروعُ الدفتر       : %s' % ' · '.join(o.get('ledKids') or []))
print('  محافظُ الدفتر      : %s' % ' · '.join(o.get('ledInvKids') or []))
print('  فروعُ جدول السنة   : %s' % ' · '.join(o.get('yKids') or []))
print('  خانةُ الفرع تُكتب  : %s · صار الفرعُ %s' % (o.get('subEditable'), o.get('s1')))

bad = list(o['err'])


def cell(row):
    return (o.get(row) or [None] * 12)[CUR]


if cell('ledInv') != 500:
    bad.append('صرفُ الاستثمار في الدفتر %s والمنتظَر ٥٠٠ (الإيداع)' % cell('ledInv'))
if cell('yInv') != 500:
    bad.append('صرفُ الاستثمار في جدول السنة %s والمنتظَر ٥٠٠ — '
               'الجدولان يقولان رقمين لشيءٍ واحد' % cell('yInv'))
if cell('yGoal') != 500:
    bad.append('الادخارُ في جدول السنة %s والمنتظَر ٥٠٠' % cell('yGoal'))
grp = o.get('grp') or []
if len(grp) != 2:
    bad.append('مجموعاتُ الجدول %s والمنتظَر «الاستثمار» و«الادخار»' % (grp,))
lk = o.get('ledKids') or []
if len(lk) != 3:
    bad.append('فروعُ الاشتراكات في الدفتر %s والمنتظَر ثلاثة' % (lk,))
if not o.get('subEditable'):
    bad.append('خانةُ الفرع في الدفتر لا تُكتب')
if o.get('s1') != 100:
    bad.append('ما كُتب في خانة الفرع لم يصل: %s والمنتظَر ١٠٠' % o.get('s1'))
ik = o.get('ledInvKids') or []
if not [x for x in ik if 'محفظة' in x]:
    bad.append('الاستثمارُ لا يفتح على محافظه: %s' % (ik,))
yk = o.get('yKids') or []
if len([x for x in yk if x.startswith('•')]) < 3:
    bad.append('«البنود عبر السنة» لا تفتح فروعَ الاشتراكات: %s' % (yk,))

print()
print('النتيجة: ' + ('البنودُ تُفتح · والأبوابُ الثلاثةُ مرتَّبة'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
