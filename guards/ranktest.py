# -*- coding: utf-8 -*-
"""المفاضلة: أتُرتَّب بالأهمّ؟ وأيوزَّع الجدولُ على الأشهر؟

دخلٌ 10,000 · بندٌ 7,000 — فالفائض 3,000 شهرياً.

  سمّاعة 500   أهمّيّة ٢ · سُجّلت اليوم        → «حديثة»
  أسنان 2,000  أهمّيّة ٥ · قبل سبعين يوماً     → «صمدت»
  رحلة 9,000   أهمّيّة ٣ · قبل أربعين يوماً    → بلا وسم

  بالأهمّ: أسنان ثمّ رحلة ثمّ سمّاعة — لا بالأرخص.
  والجدول: أسنان هذا الشهر (3,000 يسعها)، ورحلة بعد ثلاثة أشهر
  (تراكمُ 12,000 يسعها بعد طرح الأولى)، وسمّاعة معها.
  فإن وُضع سقفُ كماليّاتٍ 1,000 تباطأ الجدولُ كلُّه بقدره.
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
SRC = os.environ.get('RT_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
DAY = 86400000
CURM = time.strftime('%Y-%m')


def sh(k, by):
    y, m = int(k[:4]), int(k[5:]) + by
    while m > 12:
        m -= 12
        y += 1
    return '%04d-%02d' % (y, m)


AR_M = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
        "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def nm(k):
    return AR_M[int(k[5:]) - 1] + " " + k[:4]


st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}, 'invest': [], 'goals': []})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
st['cats'][0].update({'hidden': False, 'n': 'معيشة', 'p': 7000, 't': 'var'})
st['wish'] = [
    {'id': 'w1', 'n': 'سمّاعة', 'e': '🎧', 'price': 500, 'imp': 2,
     'bought': False, 'at': NOW},
    {'id': 'w2', 'n': 'أسنان', 'e': '🦷', 'price': 2000, 'imp': 5,
     'bought': False, 'at': NOW - 70 * DAY},
    {'id': 'w3', 'n': 'رحلة', 'e': '✈️', 'price': 9000, 'imp': 3,
     'bought': False, 'at': NOW - 40 * DAY},
]
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:1700px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  function order(tag){
    L.push(tag+": "+[].slice.call(d.querySelectorAll(".wgrid .wcard .wnm3"))
      .map(function(e){ return e.textContent.trim(); }).join(" · "));
  }
  function sched(tag){
    L.push(tag+": "+[].slice.call(d.querySelectorAll(".schr")).map(function(r){
      return (r.querySelector("b")||{textContent:""}).textContent.trim()+"→"
           + (r.querySelector("i")||{textContent:""}).textContent.trim(); }).join(" · "));
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); if(t) t.click(); },
    function(){
      order("بالقيمة"); sched("الجدول");
      L.push("الوسوم: "+[].slice.call(d.querySelectorAll(".wcard")).map(function(c){
        var n=(c.querySelector(".wnm3")||{textContent:""}).textContent.trim();
        var t=c.querySelector(".wtag");
        return n+"="+(t?t.textContent.trim():"-"); }).join(" · "));
      L.push("السقف: "+((d.querySelector(".sec .hint")||{innerText:"-"}).innerText
             .replace(/\\s+/g," ").trim().slice(0,60)));
      var b=d.querySelector('[data-wsel="w2"]'); if(b) b.click();
    },
    function(){
      L.push("نقاطُ أسنان: "+d.querySelectorAll(".wcard.open .dot.on").length
             +"/"+d.querySelectorAll(".wcard.open .dot").length);
      var b=d.querySelector("[data-wcap]"); if(b) b.click();
    },
    function(){ var f=d.getElementById("df0"); if(f) f.value="1000";
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click(); },
    function(){ sched("بعد السقف");
      L.push("السقف٢: "+((d.querySelector(".sec .hint")||{innerText:"-"}).innerText
             .replace(/\\s+/g," ").trim().slice(0,40)));
      var b=d.querySelector('[data-wsort="price"]'); if(b) b.click(); },
    function(){ order("بالثمن");
      var b=d.querySelector('[data-wsort="value"]'); if(b) b.click(); },
    function(){ var b=d.querySelector('[data-wsel="w1"]'); if(b) b.click(); },
    function(){ var b=d.querySelector('[data-wimp="w1|5"]'); L.push("نقطة:"+!!b);
      if(b) b.click(); },
    function(){ order("بعد الرفع");
      document.title="R:"+JSON.stringify(L); }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1300); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_rt.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_rt_%d' % int(time.time())),
     '--window-size=1300,1700', '--dump-dom', BASE + '/_rt.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>R:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_rt.html'))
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


has(r'بالقيمة: أسنان · رحلة · سمّاعة', 'الترتيب ليس بالأهمّ')
has(r'الجدول: .*أسنان→' + re.escape(nm(CURM)), 'الأولى لا تُحجز لشهرها')
has(r'الجدول: .*رحلة→' + re.escape(nm(sh(CURM, 3))), 'الجدول لا يتراكم على الأشهر')
has(r'الوسوم: .*سمّاعة=حديثة · اليوم', 'الحديثةُ لا تُوسم')
has(r'الوسوم: .*أسنان=صمدت شهرين', 'ما صمد لا يُوسم')
has(r'الوسوم: .*رحلة=-', 'ما بين الحدّين يُوسم بلا سبب')
has(r'السقف: بلا سقف', 'حالُ «بلا سقف» لا تُقال')
has(r'نقاطُ أسنان: 5/5', 'النقاطُ لا تعكس أهمّيّتها')
has(r'السقف٢: سقفُ الكماليّات 0 من 1,000', 'السقفُ لا يُحفظ')
has(r'بعد السقف: .*أسنان→' + re.escape(nm(sh(CURM, 1))), 'السقفُ لا يبطّئ الجدول')
has(r'بالثمن: سمّاعة · أسنان · رحلة', 'الترتيبُ بالأرخص لا يعمل')
has(r'نقطة:true', 'لا نقاطَ تُضغط')
has(r'بعد الرفع: سمّاعة · أسنان · رحلة', 'رفعُ الأهمّيّة لا يقدّمها')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
