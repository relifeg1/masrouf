# -*- coding: utf-8 -*-
"""(ج) الرمزُ والملاحظةُ والرابط · و«في متناولك» تُحسب معاً.

دخلٌ 10,000 · بندٌ 9,500 — فالباقي 500 لا غير. وثلاثُ أمنياتٍ بأربعمئةٍ
كلٌّ، فلا يسعُ الباقي إلّا واحدة: أهمُّهنّ.

  الشريطُ يذكر «سمّاعة» وحدَها — لا الثلاث
  والنقطةُ على تبويبها ١

ثمّ يُعدَّل رمزُها إلى 🎧 وتُكتب ملاحظةٌ ورابطٌ غيرُ صريح:
  فيُحفظ الرمزُ والملاحظة · ولا يُعرض زرُّ فتحٍ لرابطٍ لا يبدأ بـ http
ثمّ يُكتب رابطٌ صريح: فيُعرض الزرُّ بعنوانه.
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
SRC = os.environ.get('SM_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}, 'invest': [], 'goals': []})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
st['cats'][0].update({'hidden': False, 'n': 'معيشة', 'p': 9500, 't': 'var'})
st['wish'] = [
    {'id': 'a1', 'n': 'سمّاعة', 'e': '\U0001F381', 'price': 400, 'imp': 5,
     'bought': False, 'at': NOW - 5 * 86400000},
    {'id': 'a2', 'n': 'محفظة', 'e': '\U0001F381', 'price': 400, 'imp': 3,
     'bought': False, 'at': NOW - 5 * 86400000},
    {'id': 'a3', 'n': 'قلم', 'e': '\U0001F381', 'price': 400, 'imp': 1,
     'bought': False, 'at': NOW - 5 * 86400000},
]
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:1900px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  /* الحقلُ يُطلب باسمه المكتوب فوقه لا بموضعه — فالمواضعُ تنزاح
     كلَّما زِيد حقل، والأسماءُ عهدٌ يراه صاحبُه. */
  function fld(lbl){
    var out = null;
    [].slice.call(d.querySelectorAll(".dlg .f2")).forEach(function(b){
      var l = b.querySelector("label");
      if(!out && l && l.textContent.indexOf(lbl) >= 0)
        out = b.querySelector("input,select,textarea");
    });
    if(!out) [].slice.call(d.querySelectorAll(".dlg input[type=hidden]"))
      .forEach(function(e){ if(!out && e.getAttribute("data-emofield")
                               && lbl === "الرمز") out = e; });
    return out;
  }
  function putL(lbl, v){
    var e = fld(lbl);
    if(!e){ L.push("لا حقل «" + lbl + "»"); return; }
    e.value = v; e.dispatchEvent(new fr.contentWindow.Event("change", { bubbles: true }));
  }
  /* وما خلف «تفاصيل أكثر» يُفتح قبل أن يُكتب فيه */
  function openMore(){
    var b = d.querySelector(".dlg [data-dmore]");
    if(b && d.querySelector(".dlg .f2more") && d.querySelector(".dlg .f2more").hidden)
      b.click();
  }
  function W1(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
    var w=null; (o.wish||[]).forEach(function(x){ if(x.id==="a1") w=x; });
    return w||{}; }
  function noteRow(){
    var c=d.querySelector(".wcard.open .wnote");
    if(!c) return "لا سطر";
    var a=c.querySelector("a");
    return c.innerText.replace(/\\s+/g," ").trim().slice(0,40)
         + " ‖ رابط=" + (a ? a.getAttribute("href") : "لا زرّ");
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); if(t) t.click(); },
    function(){
      var r=d.querySelector(".wrdy");
      L.push("الشريط: "+(r?r.innerText.replace(/\\s+/g," ").trim():"لا شريط"));
      var dot=d.querySelector('[data-tab="wish"] .ndot');
      L.push("النقطة: "+(dot?dot.textContent.trim():"-"));
      var b=d.querySelector('[data-wsel="a1"]'); if(b) b.click();
    },
    function(){ var e=d.querySelector('[data-wedit="a1"]'); L.push("زرّ التعديل:"+!!e);
      if(e) e.click(); },
    function(){
      L.push("لوحةُ الرموز في الحوار:"+(!!d.querySelector(".dlg .emopick") && !!d.querySelector(".dlg .covpick"))
             +" حقول="+d.querySelectorAll(".dlg input,.dlg select").length
             +" مدى="+(!!fld("أدنى ثمنٍ") && !!fld("أعلى ثمنٍ")));
      openMore();
      var f0=fld("الرمز");
      if(f0) f0.value="🎧";
      putL("ملاحظة","مقاس L · من المعرض");
      putL("رابطها","javascript:alert(1)");
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
    },
    function(){
      var w=W1();
      L.push("بعد التعديل: رمز="+(w.e||"-")+" ملاحظة="+(w.note||"-")
             +" رابط="+(w.url||"-"));
      var b=d.querySelector('[data-wsel="a1"]');
      if(!d.querySelector(".wcard.open") && b) b.click();
    },
    function(){ L.push("السطر١: "+noteRow());
      var e=d.querySelector('[data-wedit="a1"]'); if(e) e.click(); },
    function(){ openMore(); putL("رابطها","https://shop.test/p");
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click(); },
    function(){ var b=d.querySelector('[data-wsel="a1"]');
      if(!d.querySelector(".wcard.open") && b) b.click(); },
    function(){ L.push("السطر٢: "+noteRow());
      document.title="M:"+JSON.stringify(L); }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1300); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_sm.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
     '--user-data-dir=' + os.path.abspath('_sm_%d' % int(time.time())),
     '--window-size=1300,1900', '--dump-dom', BASE + '/_sm.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>M:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_sm.html'))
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


has(r'الشريط: .*سمّاعة · 400', 'أهمُّ ما يسعه الباقي لا يُذكر')
if re.search(r'الشريط: .*محفظة', j) or re.search(r'الشريط: .*قلم', j):
    bad.append('«في متناولك» تعدّ كلَّ أمنيةٍ على حدة')
has(r'النقطة: 1', 'النقطةُ لا تعدّ ما يسعه الباقي')
has(r'زرّ التعديل:true', 'لا زرَّ تعديل')
has(r'لوحةُ الرموز في الحوار:true حقول=14 مدى=true',
    'حوارُ التعديل بلا رمزٍ أو غلافٍ، أو ناقصُ الحقول، أو بلا حقلَي مدى الثمن')
has(r'بعد التعديل: رمز=🎧 ملاحظة=مقاس L · من المعرض رابط=javascript:alert\(1\)',
    'الرمزُ أو الملاحظة لا يُحفظان')
has(r'السطر١: ملاحظتُك مقاس L · من المعرض ‖ رابط=لا زرّ',
    'يُعرض زرُّ فتحٍ لرابطٍ غير صريح')
has(r'السطر٢: .*‖ رابط=https://shop\.test/p', 'الرابطُ الصريح لا يُفتح')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
