# -*- coding: utf-8 -*-
"""المحاكاة: أيُقال من أين يأتي المال؟

دخلٌ 10,000 · معيشة 2,000 صُرف منها 500 · ترفيه 800 · هدفٌ 1,000 شهرياً.
فالباقي الآن 6,200، والمحجوز لبنودٍ لم تُصرف 2,300.

  أمنيةٌ 3,000  → لا تحذيرَ فيها فلا يُعرض لها تحليل
  أمنيةٌ 7,000  → يأكل المحجوز: 6,200 حرٌّ و800 محجوز
                  ولها بندٌ «ترفيه» فيُقال تجاوزُه · ولها كلفةٌ شهريّةٌ
                  50 فتُحسب سنتُها الأولى 7,600
  أمنيةٌ 9,000  → يكسر ادّخارك: 2,300 محجوزٌ و500 من الادّخار

وحوارُ الشراء إن اختير فيه بندٌ فرعيّ كُتبت العمليةُ ببندها وفرعها
مفصولين — لا «بند|فرع» في خانةٍ واحدة.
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
SRC = os.environ.get('MT_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}, 'invest': [],
           'goals': [{'id': 'g1', 'n': 'الطوارئ', 'e': '🛟', 'c': '#0F7355',
                      'mode': 'fixed', 'target': 60000, 'mult': 1, 'saved': 0,
                      'm': 1000, 'date': '', 'arch': False}]})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
c0, c1 = st['cats'][0], st['cats'][1]
c0.update({'hidden': False, 'n': 'معيشة', 'p': 2000, 't': 'var'})
c1.update({'hidden': False, 'n': 'ترفيه', 'p': 800, 't': 'var',
           'subs': [{'id': 'sx', 'n': 'ألعاب', 'p': 0, 't': 'var'}]})
st['wish'] = [
    {'id': 'wa', 'n': 'ساعة', 'e': '⌚', 'price': 3000, 'bought': False, 'at': NOW},
    {'id': 'wb', 'n': 'حاسوب', 'e': '💻', 'price': 7000, 'bought': False,
     'at': NOW, 'cat': c1['k'], 'run': 50},
    {'id': 'wc', 'n': 'رحلة', 'e': '✈️', 'price': 9000, 'bought': False, 'at': NOW},
]
st['months'] = {CURM: {'items': [{'id': 'x1', 'c': c0['k'], 'a': 500, 't': 'صرف',
                                  'd': CURM + '-05'}],
                       'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:1500px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, i=0, L=[];
  function open(id){ var b=d.querySelector('[data-wsel="'+id+'"]'); if(b) b.click(); }
  function sim(tag){
    var c=d.querySelector(".wcard.open");
    if(!c){ L.push(tag+": لا بطاقة"); return; }
    var chip=(c.querySelector(".simchip")||{textContent:"-"}).textContent.trim();
    var rows=[].slice.call(c.querySelectorAll(".simr")).map(function(r){
      return (r.querySelector("b")||{textContent:""}).textContent.trim()+" "
           + SAR((r.querySelector("s")||{textContent:""}).textContent).trim().slice(0,60); });
    var head=(c.querySelector(".simnum")||{textContent:""}).textContent
             .replace(/\\s+/g," ").trim();
    L.push(tag+" ["+chip+"] "+head+" ‖ "+rows.join(" ‖ "));
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); if(t) t.click(); },
    function(){ open("wa"); },
    function(){ sim("ساعة"); open("wb"); },
    function(){ sim("حاسوب"); open("wc"); },
    function(){ sim("رحلة"); open("wc"); open("wb"); },
    /* الشراء ببندٍ فرعيّ: تُفصل خانتاه */
    function(){ var b=d.querySelector('[data-wbuy="wb"]'); if(b) b.click(); },
    function(){
      var sel=d.getElementById("df0");
      L.push("خيارات:"+(sel?sel.options.length:0));
      if(sel){
        for(var j=0;j<sel.options.length;j++)
          if(/ألعاب/.test(sel.options[j].text)) sel.value=sel.options[j].value;
        L.push("اختير:"+sel.value);
      }
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
    },
    function(){
      var s2={}; try{ s2=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
      var its=[]; for(var mk in (s2.months||{})) (s2.months[mk].items||[]).forEach(function(it){
        its.push(it.t+" c="+it.c+" s="+(it.s||"-")+" a="+it.a); });
      L.push("العمليات: "+its.join(" · "));
      var subs=[]; (s2.cats||[]).forEach(function(c){
        (c.subs||[]).forEach(function(x){ subs.push(c.n+"/"+x.n+":"+x.t+":"+x.p); }); });
      L.push("الفروع: "+subs.join(" · "));
      document.title="M:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1300); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_mt.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_mt_%d' % int(time.time())),
     '--window-size=1300,1500', '--dump-dom', BASE + '/_mt.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>M:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_mt.html'))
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


if not re.search(r'ساعة \[-\]', j):
    bad.append('التحليلُ يُعرض لشراءٍ لا تحذيرَ فيه')
has(r'حاسوب \[يأكل المحجوز\]', 'ما يتجاوز الباقي لا يُوسم')
has(r'حاسوب .*6,200 من فائضٍ حرٍّ', 'الجزءُ الحرُّ لا يُفصل')
has(r'حاسوب .*800 من مالٍ محجوز', 'المأخوذُ من المحجوز لا يُقال')
has(r'حاسوب .*ترفيه.*خطّتُه 800 · صُرف 0 · بعدها 7,000 — تجاوزٌ 6,200',
    'تجاوزُ البند لا يُحسب')
has(r'حاسوب .*7,600.*سنتها الأولى', 'كلفةُ السنة الأولى لا تُحسب')
has(r'رحلة \[يكسر ادّخارك\]', 'ما يمسّ الادّخار لا يُوسم')
has(r'رحلة .*500 من ادّخارك', 'المأخوذُ من الادّخار لا يُقال')
has(r'حاسوب c=[A-Za-z0-9_]+ s=sx a=7000', 'الشراء لا يفصل البند عن فرعه')
has(r'الفروع: .*ترفيه/حاسوب:fix:50', 'الكلفةُ اللاحقة لا تصير بندًا ثابتاً')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
