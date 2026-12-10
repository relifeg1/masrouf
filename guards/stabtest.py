# -*- coding: utf-8 -*-
"""قفزةُ العمودين · ورصدُ المراقب.

■ القفزة
الشاشة العريضة عمودان، وكان التوزيع يُعاد في كلّ رسمٍ بموازنة
الارتفاعين. فمن فتح بنداً ليرى فروعه طال قسمُه فانقلبت الموازنة،
فانتقلت القائمة كلُّها إلى العمود الآخر تحت يده.

فيُقاس: في أيّ عمودٍ قائمةُ البنود قبل الفتح، وفي أيّها بعده. والمطلوب
أن يكون واحداً.

■ والرصد
يُضغط ويُفتح ويُغيَّر، ثمّ يُسأل الأثر: أفيه ما وقع؟ ولا يجوز أن يحمل
مبلغاً أو اسمَ بندٍ كتبه صاحبه — يُسجَّل أنّ حقلاً تغيّر لا ما فيه.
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
SRC = os.environ.get('ST_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
SECRET = 'بندٌ سرّيٌّ للقياس'

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 14000, 'extra': 0}})
for c in st['cats']:
    c['p'] = 400
    c['at'] = NOW
st['cats'][0]['n'] = SECRET
st['cats'][0]['subs'] = [
    {'id': 's1', 'n': 'فرعٌ أوّل', 'p': 120, 't': 'var'},
    {'id': 's2', 'n': 'فرعٌ ثانٍ', 'p': 90, 't': 'var'},
]
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); localStorage.removeItem("kh_diag_beta");
     localStorage.removeItem("kh_diag"); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1500px;height:1000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  function sideOf(re){
    /* في أيّ عمودٍ يقع القسم الذي عنوانه يطابق؟ */
    var a=d.querySelector(".colA"), b=d.querySelector(".colB");
    function has(box){
      if(!box) return false;
      return [].slice.call(box.querySelectorAll("h2")).some(function(h){
        return re.test(h.textContent||""); });
    }
    return has(a) ? "A" : (has(b) ? "B" : "-");
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="plan"]'); if(t) t.click(); },
    function(){ L.push("قبل الفتح: قائمة البنود في العمود " + sideOf(/بنود|المصروف مقابل/)); },
    function(){
      /* فتحُ بندٍ ليرى فروعه — وهو ما كان يقفز */
      var x=d.querySelector("[data-open]");
      L.push("مقبض الفتح:"+!!x); if(x) x.click();
    },
    function(){ L.push("بعد الفتح: قائمة البنود في العمود " + sideOf(/بنود|المصروف مقابل/)); },
    /* الذهابُ والعودة: ذاكرةٌ واحدة تُمحى مرّتين فتُحسب القسمة من
       جديد والبندُ مفتوح — وهو ما كان يقفز ولا يعود إلا بتحديث. */
    function(){ var t=d.querySelector('[data-tab="spend"]'); if(t) t.click(); },
    function(){ var t=d.querySelector('[data-tab="plan"]'); if(t) t.click(); },
    function(){ L.push("بعد العودة: قائمة البنود في العمود " + sideOf(/بنود|المصروف مقابل/)); },
    function(){ var t=d.querySelector("[data-settab]"); if(t) t.click(); },
    /* «للمطوّر» مطويّةٌ افتراضياً — تُفتح ليُوصل إلى المراقب */
    function(){ var g=d.querySelector('[data-setdev][aria-expanded="false"]'); if(g) g.click(); },
    function(){ var a=d.querySelectorAll("[data-setsec]");
      for(var j=0;j<a.length;j++) if(/مراقب/.test(a[j].textContent||"")){ a[j].click(); break; } },
    function(){
      var box=d.querySelector(".diagbox");
      var t=box?box.textContent:"";
      L.push("أسطر الأثر:"+t.split("\\n").length);
      L.push("فيه ضغط:"+/\\[ضغط\\]/.test(t));
      L.push("فيه حقل أو حفظ:"+(/\\[حقل\\]/.test(t)||/\\[حفظ\\]/.test(t)));
      L.push("السرّ مسرَّب:"+(t.indexOf(%SECRET%)>=0));
      L.push("مرشِّح:"+!!d.querySelector("[data-diagfilter]"));
      L.push("عيّنة:"+t.split("\\n").slice(-4).join(" ¶ ").slice(0,200));
      document.title="S:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1400); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_st.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SECRET%', json.dumps(SECRET))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_st_%d' % int(time.time())),
     '--window-size=1600,1100', '--dump-dom', BASE + '/_st.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
m = re.search(r'<title>S:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_st.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
L = json.loads(m.group(1))
for x in L:
    print('  ' + str(x))

j = ' '.join(L)
before = re.search(r'قبل الفتح: قائمة البنود في العمود (\S)', j)
after = re.search(r'بعد الفتح: قائمة البنود في العمود (\S)', j)
bad = []
back = re.search(r'بعد العودة: قائمة البنود في العمود (\S)', j)
if before and after and before.group(1) != after.group(1):
    bad.append('القائمة قفزت عند الفتح: %s ← %s' % (before.group(1), after.group(1)))
if before and back and before.group(1) != back.group(1):
    bad.append('القائمة قفزت بعد العودة: %s ← %s' % (before.group(1), back.group(1)))
if 'فيه ضغط:true' not in j:
    bad.append('المراقب لا يسجّل الضغطات')
if 'السرّ مسرَّب:true' in j:
    bad.append('اسمُ بندٍ تسرّب إلى الأثر')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
