# -*- coding: utf-8 -*-
"""استديو الأمنيات: أتُسجَّل من الزرّ العائم؟ وأتُحسب الطرق؟

دخلٌ 10000 · بندٌ خطّته 2000 صُرف منه 500 → فائض الشهر 8000، وما بقي
الآن 8000. وشهرٌ ماضٍ صُرف فيه 1200 من 2000 — فمتروكُه 800.

  الزرُّ العائمُ يفتح حواراً: «سمّاعة» بـ300
      → تُسجَّل · وتُفتح بطاقتُها على طرقها
      → «اشترِها اليوم» لأنّ الباقي يسعها
  ثمّ «رحلة» بـ30000
      → «ادّخرها على 4 أشهر» · 7500 شهرياً
      → «قلّص ما لا تصرفه أصلاً» لأنّ له متروكاً في ماضيه
      → وزرُّ «اجعلها هدفاً» يُنشئ هدفاً بـ7500 شهرياً

والشبكةُ ثلاثةُ أعمدةٍ على العريض، وفلاترُها تعدّ الحالات، وبطاقةٌ لا
تحوي بطاقة.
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
SRC = os.environ.get('WT_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
y, m = int(CURM[:4]), int(CURM[5:])
PRV = '%04d-%02d' % ((y, m - 1) if m > 1 else (y - 1, 12))

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': PRV,
           'income': {'salary': 10000, 'extra': 0}, 'wish': [],
           'goals': [], 'invest': []})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
c0 = st['cats'][0]
c0['hidden'] = False
c0['n'] = 'مطاعم'
c0['p'] = 2000
c0['t'] = 'var'
st['months'] = {
    PRV: {'items': [{'id': 'p1', 'c': c0['k'], 'a': 1200, 't': 'ماضٍ',
                     'd': PRV + '-05'}], 'dist': {}, 'distAt': NOW, 'setup': True},
    CURM: {'items': [{'id': 'x1', 'c': c0['k'], 'a': 500, 't': 'صرف',
                      'd': CURM + '-05'}], 'dist': {}, 'distAt': NOW, 'setup': True},
}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:1500px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, i=0, L=[];
  function st2(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function put(id,v){ var e=d.getElementById(id); if(!e){ L.push("لا حقل "+id); return; }
    e.value=v; e.dispatchEvent(new w.Event("change",{bubbles:true})); }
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

  function ways(){ return [].slice.call(d.querySelectorAll(".wway")).map(function(r){
      var b=(r.querySelector("b")||{textContent:""}).textContent.trim();
      var s=(r.querySelector("s")||{textContent:""}).textContent.trim().slice(0,90);
      return r.className.replace("wway ","")+" · "+b+" · "+s; }); }
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); L.push("تبويب:"+!!t); if(t) t.click(); },
    function(){
      L.push("زرٌّ عائم:"+!!d.querySelector(".wfab")
             +" شبكة:"+!!d.querySelector(".wgrid,.empty")
             +" فلاتر:"+d.querySelectorAll("[data-wfil]").length);
      var f=d.querySelector(".wfab"); if(f) f.click();
    },
    function(){
      L.push("حوارُ الإضافة:"+!!d.querySelector(".dlg")
             +" رموز:"+!!d.querySelector(".dlg .emopick"));
      putL("ما الذي تريده؟","سمّاعة"); putL("أدنى ثمنٍ","300");
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
    },
    function(){ var o=st2(); L.push("سُجّلت:"+JSON.stringify((o.wish||[]).map(function(x){
        return x.n+"|"+x.price; })));
      L.push("طرق(سمّاعة): "+ways().join(" ‖ "));
      var f=d.querySelector(".wfab"); if(f) f.click(); },
    function(){ putL("ما الذي تريده؟","رحلة"); putL("أدنى ثمنٍ","30000");
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click(); },
    function(){ L.push("طرق(رحلة): "+ways().join(" ‖ "));
      var g=d.querySelector("[data-wgoal]"); L.push("زرّ الهدف:"+!!g); if(g) g.click(); },
    function(){ var o=st2();
      L.push("الأهداف: "+JSON.stringify((o.goals||[]).map(function(x){
        return x.n+"|"+x.m+"|"+x.target; })));
      var g=d.querySelector(".wgrid");
      L.push("أعمدة: "+(g?w.getComputedStyle(g).gridTemplateColumns.split(" ").length:0));
      L.push("عدد البطاقات: "+d.querySelectorAll(".wgrid .wcard").length);
      L.push("تداخل: "+d.querySelectorAll(".wcard .wcard").length+" ");
      L.push("الفلاتر: "+[].slice.call(d.querySelectorAll("[data-wfil]")).map(function(b){
        return b.innerText.replace(/\\s+/g,""); }).join("|"));
      document.title="W:"+JSON.stringify(L); }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1300); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_wt.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_wt_%d' % int(time.time())),
     '--window-size=1300,1500', '--dump-dom', BASE + '/_wt.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>W:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_wt.html'))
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


has(r'زرٌّ عائم:true شبكة:true فلاتر:4', 'الاستديو ناقص: زرٌّ أو شبكةٌ أو فلاتر')
has(r'حوارُ الإضافة:true رموز:true', 'الزرُّ العائم لا يفتح حوار الإضافة')
has(r'سُجّلت:\["سمّاعة\|300', 'الأمنية لا تُسجَّل من الحوار')
has(r'طرق\(سمّاعة\).*اشترِها اليوم', 'لا يُقال إنّ الباقي يسعها')
has(r'طرق\(رحلة\).*ادّخرها على 4 أشهر', 'لا تُقسَّم على أشهرها')
has(r'طرق\(رحلة\).*7,?500 شهرياً', 'لا يُقال كم شهرياً')
has(r'طرق\(رحلة\).*قلّص ما لا تصرفه', 'لا يُقترح المتروك من البنود')
has(r'الأهداف: \["رحلة\|7500\|30000"\]', 'زرّ الهدف لا يُنشئ هدفاً بقسطها')
has(r'أعمدة: 3', 'الشبكةُ ليست ثلاثةَ أعمدةٍ على العريض')
has(r'عدد البطاقات: 2', 'البطاقاتُ لا تُعرض في الشبكة')
has(r'تداخل: 0 ', 'بطاقةٌ داخل بطاقة — وسمُ إغلاقٍ ناقص')
has(r'الفلاتر: نشطة2\|مؤجَّلة0\|مشتراة0\|الكلّ2', 'الفلاترُ لا تعدّ الحالات')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
