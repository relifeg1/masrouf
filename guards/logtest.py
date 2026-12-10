# -*- coding: utf-8 -*-
"""سجلُّ التعديلات · وحالُ المزامنة.

(أ) السجلّ: تُكتب خمسون في «مطاعم» ثمّ مئتان، فيُقيَّد التعديلان بفرقهما
    ووقتهما ويومهما، والأحدثُ أوّلاً. ثمّ يُصرف فرعٌ فيُقيَّد باسمه.
    ويُمسح السجلُّ فلا تُمسّ المبالغ.

(ب) الحال: بلا ربطٍ يُقال «درايف غير مربوط» في الشريط الجانبيّ وبنقطةٍ
    في رأس الشاشة — وضغطتُها تفتح الإعدادات.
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
SRC = os.environ.get('LG_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 9000, 'extra': 0}, 'invest': [], 'goals': [],
           'wish': [], 'spendMode': 'quick'})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
c0, c1 = st['cats'][0], st['cats'][1]
c0.update({'hidden': False, 'n': 'مطاعم', 'p': 1200, 't': 'var'})
c1.update({'hidden': False, 'n': 'اشتراكات', 'p': 400, 't': 'fix',
           'subs': [{'id': 's1', 'n': 'أبل', 'p': 40, 't': 'fix'}]})
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:1700px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, i=0, L=[];
  function S2(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function rows(){
    return [].slice.call(d.querySelectorAll(".lgr")).map(function(r){
      return r.innerText.replace(/\\s+/g," ").trim(); });
  }
  function setq(idx, v){
    var ins=[].slice.call(d.querySelectorAll("input[data-quick]"));
    if(!ins[idx]){ L.push("لا حقلَ سريع "+idx); return; }
    ins[idx].value=String(v);
    ins[idx].dispatchEvent(new w.Event("change",{bubbles:true}));
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="spend"]'); if(t) t.click(); },
    function(){ var b=d.querySelector('[data-smode="quick"]'); if(b) b.click(); },
    function(){
      L.push("الشارة: "+((d.querySelector(".syncchip")||{innerText:"-"}).innerText
             .replace(/\\s+/g," ").trim()));
      L.push("النقطة: "+((d.querySelector(".syncdot")||{textContent:"-"}).textContent.trim()));
      var q=d.querySelectorAll("input[data-quick]").length;
      L.push("حقولٌ سريعة: "+q);
      setq(0, 50);
    },
    function(){ setq(0, 200); },
    function(){ var op=d.querySelector("[data-qsub]"); if(op) op.click(); },
    function(){
      var sub=d.querySelector("[data-qsubspend]");
      L.push("حقلُ الفرع:"+!!sub);
      if(sub){ sub.value="30"; sub.dispatchEvent(new w.Event("change",{bubbles:true})); }
    },
    function(){
      L.push("الأسطر: "+rows().join(" ‖ "));
      L.push("الأيّام: "+[].slice.call(d.querySelectorAll(".mrow.subh"))
             .map(function(e){ return e.textContent.trim(); }).join(","));
      var _s = d.querySelector(".lgr .sub");
      L.push("الشطب: " + (_s && /line-through/.test(
        w.getComputedStyle(_s).textDecorationLine) ? "نعم" : "لا"));
      var o=S2(), mk=Object.keys(o.months||{})[0];
      L.push("المخزون: "+((o.months[mk].log||[]).map(function(e){
        return e.k+":"+e.f+"→"+e.o; }).join(",")));
      var cb=d.querySelector("[data-logclr]"); L.push("زرّ المسح:"+!!cb);
      if(cb) cb.click();
    },
    function(){ var ok=d.querySelector("[data-dok]"); if(ok) ok.click(); },
    function(){
      var o=S2(), mk=Object.keys(o.months||{})[0];
      L.push("بعد المسح: سجل="+((o.months[mk].log||[]).length)
             +" عمليات="+((o.months[mk].items||[]).length)
             +" مجموع="+((o.months[mk].items||[]).reduce(function(t,x){ return t+x.a; },0)));
      document.title="G:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1300); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_lg.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_lg_%d' % int(time.time())),
     '--window-size=1300,1700', '--dump-dom', BASE + '/_lg.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>G:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_lg.html'))
except OSError:
    pass
if not mm:
    raise SystemExit('لا عنوان :: ' + r.stdout[-260:])
L = json.loads(mm.group(1))
for x in L:
    print('  ' + str(x))

j = '\n'.join(L)
bad = []


def has(pat, why):
    if not re.search(pat, j):
        bad.append(why)


has(r'الشارة: ⊘ درايف غير مربوط', 'حالُ المزامنة لا تُعرض في الشريط')
has(r'النقطة: ⊘', 'لا نقطةَ حالٍ في رأس الشاشة')
has(r'الأسطر: .*مطاعم.*إدخالٌ سريع.*كان 50 ← صار 200.*\+150',
    'الزيادةُ لا تُقيَّد بفرقها، أو سقطت تسميةُ «كان/صار»')
has(r'الأسطر: .*كان 0 ← صار 50.*\+50', 'أوّلُ إدخالٍ لا يُقيَّد')
has(r'الشطب: لا', 'تفصيلُ السطر يُعرض مشطوباً — يُقرأ كأنّه مُلغى')
has(r'الأسطر: .*صرفُ فرع', 'صرفُ الفرع لا يُقيَّد')
has(r'الأيّام: اليوم', 'الأسطرُ لا تُجمع باليوم')
has(r'المخزون: .*q:0→50.*q:50→200', 'السجلُّ لا يُحفظ في بيانات الشهر')
has(r'زرّ المسح:true', 'لا زرَّ لمسح السجلّ')
has(r'بعد المسح: سجل=0 عمليات=2 مجموع=230',
    'المسحُ يمسّ العمليات أو لا يمسح السجلّ')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
