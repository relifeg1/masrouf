# -*- coding: utf-8 -*-
"""الأمنيةُ ذاتُ الخطّة: أتقول البطاقةُ قولاً واحداً؟ وأتتمّ دورتُها؟

دخلٌ 10,000 · معيشة 4,000 · خطةٌ لحاسوبٍ ثمنُه 7,000 اجتمع فيها 1,500
وقسطُها 1,000 — فالباقي الآن 5,000، والمطلوبُ بعد المُدَّخر 5,500.

(أ) الاتّساق:
  شريطُ البطاقة 21٪ = شريطُ خطّتها — لا نسبةُ الجيب
  الشارة   «تكتمل في …» — لأنّ لها خطّةً تقول متى
  المحاكاة صفٌّ «1,500 من خطّتها»
  التقسيط  1,375 = المطلوب ÷ 4 — لا الثمن ÷ 4
  ولا طريقَ يقترح إيقافَ خطّتها لتُشترى

(ب) الدورة:
  الشراءُ من خطّتها  → المُدَّخر يُسحب · والخطةُ تُؤرشف · وعمليةٌ تُسجَّل
  والتراجعُ         → يردُّ المال والخطة ويرفع العملية
  و«أخفِها»          → تُرفع من القائمة ولا تُمحى
  والحذفُ           → يُستأذن ويُبقي الهدفَ في مكانه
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
           'income': {'salary': 10000, 'extra': 0}, 'invest': [],
           'goals': [{'id': 'gw', 'n': 'حاسوب', 'e': '\U0001F4BB', 'c': '#4C3AE3',
                      'mode': 'fixed', 'target': 7000, 'mult': 1, 'saved': 1500,
                      'm': 1000, 'date': '', 'arch': False}]})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
st['cats'][0].update({'hidden': False, 'n': 'معيشة', 'p': 4000, 't': 'var'})
st['wish'] = [
    {'id': 'wb', 'n': 'حاسوب', 'e': '\U0001F4BB', 'price': 7000, 'imp': 4,
     'bought': False, 'at': NOW, 'goal': 'gw'},
    {'id': 'bo', 'n': 'ساعة', 'e': '\u231A', 'price': 400, 'bought': True,
     'bm': CURM, 'paid': 400, 'at': NOW - 60 * 86400000,
     'bat': NOW - 20 * 86400000},
]
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
/* رمزُ الريال داخل المبالغ «⁦⃁ 1,400⁩» يُردّ إلى رقمه قبل القراءة — في الحارس لا في التطبيق */
function SAR(t){ return String(t==null?"":t).replace(/⁦[⃁﷼][  ]?(−?)([^⁦⁩]*)⁩/g,"$1$2"); }

try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:2000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  function S2(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function snap(tag){
    var o=S2(), g=null, w=null, bo=null, its=[];
    (o.goals||[]).forEach(function(x){ if(x.id==="gw") g=x; });
    (o.wish||[]).forEach(function(x){ if(x.id==="wb") w=x; if(x.id==="bo") bo=x; });
    for(var mk in (o.months||{})) (o.months[mk].items||[]).forEach(function(it){
      its.push(it.t+":"+it.a); });
    L.push(tag+" ‖ هدف="+(g?("saved="+g.saved+" m="+g.m+" arch="+!!g.arch):"محذوف")
           +" ‖ أمنية="+(w?("bought="+!!w.bought+" ug="+(w.ug||0)):"محذوفة")
           +" ‖ ساعة="+(bo?("arch="+!!bo.arch):"محذوفة")
           +" ‖ عمليات="+(its.join(",")||"لا شيء"));
  }
  function fil(n){ var b=d.querySelector('[data-wfil="'+n+'"]'); if(b) b.click(); }
  function open(id){ var b=d.querySelector('[data-wsel="'+id+'"]'); if(b) b.click(); }
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); if(t) t.click(); },
    function(){ open("wb"); },
    function(){
      var c=d.querySelector(".wcard.open");
      var tb=c.querySelector(".wtile .track i"), pb=c.querySelector(".wplan .track i");
      L.push("شريطُ البطاقة: "+(tb?tb.style.width:"-")
             +" ‖ شريطُ الخطة: "+(pb?pb.style.width:"-"));
      L.push("الشارة: "+[].slice.call(c.querySelectorAll(".wchip"))
             .map(function(e){ return e.textContent.trim(); }).join(" · "));
      L.push("المحاكاة: "+[].slice.call(c.querySelectorAll(".simr")).map(function(r){
        return r.innerText.replace(/\\s+/g," ").trim().slice(0,42); }).join(" ‖ "));
      L.push("الطرق: "+[].slice.call(c.querySelectorAll(".wway b")).map(function(e){
        return e.textContent.trim(); }).join(" ‖ "));
      [].slice.call(c.querySelectorAll(".wway")).forEach(function(r){
        var t=(r.querySelector("b")||{textContent:""}).textContent.trim();
        if(/قسّمها/.test(t)) L.push("تقسيط: "+r.innerText.replace(/\\s+/g," ").trim().slice(0,60));
      });
      snap("قبل");
      var bb=d.querySelector('[data-wbuy="wb"]'); if(bb) bb.click();
    },
    function(){
      var sel=d.getElementById("df3");
      L.push("حقلُ الدفع: "+(sel?[].slice.call(sel.options).map(function(o){
        return SAR(o.text).slice(0,30); }).join(" | "):"لا حقل"));
      /* البندُ يبدأ فارغاً ولا يُقبل الحفظُ بدونه — فيُختار كما يختار
         صاحبُه. وكان الحوارُ يفتح على أوّل بندٍ فيمرّ بلا اختيار. */
      var cs=d.getElementById("df0");
      if(cs){ var pick="";
        [].slice.call(cs.options).forEach(function(o){
          if(!pick && String(o.value)) pick=String(o.value); });
        cs.value=pick;
        L.push("بندُ الشراء: "+(pick||"لم يُختر")); }
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
    },
    function(){ snap("بعد الشراء"); fil("bought"); },
    function(){ open("wb"); },
    function(){
      var c=d.querySelector(".wcard.open");
      L.push("بطاقةُ المشتراة: "+(c?c.querySelector(".wtile").innerText
             .replace(/\\s+/g," ").trim().slice(0,60):"لا بطاقة"));
      var u=d.querySelector('[data-wundo="wb"]'); L.push("زرّ التراجع:"+!!u);
      if(u) u.click();
    },
    function(){ var ok=d.querySelector("[data-dok]"); if(ok) ok.click(); },
    function(){ snap("بعد التراجع"); fil("bought"); },
    function(){ var cb=d.querySelector("[data-wclear]"); L.push("زرّ الإخفاء:"+!!cb);
      if(cb) cb.click(); },
    function(){ snap("بعد الإخفاء"); fil("live"); },
    function(){ open("wb"); },
    function(){ var db=d.querySelector('[data-wdel="wb"]'); L.push("زرّ الحذف:"+!!db);
      if(db) db.click(); },
    function(){
      var dlg=d.querySelector(".dlg");
      L.push("حوارُ الحذف: "+(dlg?dlg.innerText.replace(/\\s+/g," ").trim().slice(0,80):"لا حوار"));
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
    },
    function(){ snap("بعد الحذف");
      L.push("تداخل: "+d.querySelectorAll(".wcard .wcard").length+" ");
      document.title="C:"+JSON.stringify(L); }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1200); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_ct.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=90000',
     '--user-data-dir=' + os.path.abspath('_ct_%d' % int(time.time())),
     '--window-size=1300,2000', '--dump-dom', BASE + '/_ct.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>C:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_ct.html'))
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


# (أ) الاتّساق
has(r'شريطُ البطاقة: 21% ‖ شريطُ الخطة: 21%', 'شريطُ البطاقة يخالف شريطَ الخطة')
has(r'الشارة: تكتمل في', 'شارةُ ذاتِ الخطّة لا تقول متى تكتمل')
has(r'الطرق: انتظر آخر', 'لا يُقال إنّ فائض الشهر يسعُ ما بقي')
has(r'المحاكاة: 1,500 من خطّتها', 'المحاكاة لا تُنفق المُدَّخر أوّلاً')
has(r'تقسيط: .*1,375', 'التقسيط يُقسّم الثمن لا المطلوب')
if re.search(r'الطرق: .*أوقف «حاسوب»', j):
    bad.append('يُقترح إيقافُ خطّتها لتُشترى')
# (ب) الدورة
has(r'حقلُ الدفع: من خطّتها · اجتمع فيها 1,500', 'لا يُسأل من أين يُدفع')
has(r'بعد الشراء ‖ هدف=saved=0 m=0 arch=true ‖ أمنية=bought=true ug=1500',
    'الشراءُ لا يُسوّي الخطّة')
has(r'بعد الشراء .*عمليات=.*حاسوب:7000', 'الشراءُ لا يسجّل عمليةً')
has(r'بطاقةُ المشتراة: .*حاسوب', 'المشتراةُ لا تُعرض في فلترها')
has(r'زرّ التراجع:true', 'لا تراجعَ عن شراء')
has(r'بعد التراجع ‖ هدف=saved=1500 m=1000 arch=false ‖ أمنية=bought=false ug=0',
    'التراجعُ لا يردّ المال والخطة')
has(r'بعد التراجع .*عمليات=لا شيء', 'التراجعُ لا يرفع العملية')
has(r'زرّ الإخفاء:true', 'لا زرَّ إخفاء')
has(r'بعد الإخفاء ‖ .*ساعة=arch=true', 'الإخفاءُ لا يُخفي')
if re.search(r'بعد الإخفاء ‖ .*ساعة=محذوفة', j):
    bad.append('«أخفِها» تمحو المشتراة')
has(r'حوارُ الحذف: .*لها خطّةٌ اجتمع فيها 1,500', 'الحذفُ لا يقول ما يخلّفه')
has(r'بعد الحذف ‖ هدف=saved=1500 .*‖ أمنية=محذوفة', 'الحذفُ يُيتّم الهدفَ أو يمحوه')
if not re.search(r'تداخل: 0 ', j):
    bad.append('بطاقةٌ داخل بطاقة — وسمُ إغلاقٍ ناقص')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
