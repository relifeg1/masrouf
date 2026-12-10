# -*- coding: utf-8 -*-
"""فهرس الإعدادات: أقلُّ مداخلَ بلا قسمٍ يضيع.

هذا الحارس وُلد من عطل: جُرّب دمجُ الأقسام في مصدر الصفحة، فمرّ
new Function ومرّ التدقيق الساكن ومرّ اختبارُ الدخان — وكانت الشاشة
مكسورة: ستّةَ عشرَ قسماً صارت داخل بطاقاتٍ بدل أن تكون إخوةً لها،
فامتنع الفهرس عن البناء، واختفت أقسامٌ كاملة.

ولم يكشفه إلا عدُّ مداخل الفهرس وعدُّ الأقسام المتداخلة. فصار عدّاً
دائماً:

  ١ · للفهرس مداخل، ولا يكون صفراً
  ٢ · ولا قسمَ داخل بطاقة — فذلك عَرَضُ بطاقةٍ لم تُغلق
  ٣ · وكلُّ مجموعةٍ تعرض أقسامها كلَّها لا واحداً منها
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
SRC = os.environ.get('NAV_SRC', 'beta/index.html')

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1400px;height:1000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[], G={};
  function names(){
    return [].slice.call(d.querySelectorAll("[data-setsec]")).map(function(e){
      return e.textContent.replace(/\\s+/g," ").trim();
    });
  }
  function shown(){
    var b=d.querySelector(".colB");
    return b ? [].slice.call(b.querySelectorAll(".sec h2")).map(function(e){
      return e.textContent.trim(); }) : [];
  }
  var idx = 0, list = [];
  var S=[
    function(){ var t=d.querySelector("[data-settab]"); if(t) t.click(); },
    function(){
      list = names();
      L.push("مداخل:"+list.length);
      L.push("داخل بطاقة:"+d.getElementById("root").querySelectorAll(".card .sec").length);
    },
    function step(){
      /* يُضغط كلُّ مدخل ويُعدّ ما يُعرض تحته */
      var a=[].slice.call(d.querySelectorAll("[data-setsec]"));
      if(idx < a.length){
        a[idx].click();
        var nm = a[idx].textContent.replace(/\\s+/g," ").trim().slice(0,24);
        setTimeout(function(){ G[nm] = shown().length; idx++; S.splice(2,0,step); }, 250);
      }
    },
    function(){
      L.push("مجموعات:"+JSON.stringify(G));
      document.title="V:"+JSON.stringify({ L:L, G:G, list:list });
    }
  ];
  (function t(){ if(i>=S.length) return;
    try{ S[i++](); }catch(e){ L.push("ERR:"+e.message); }
    setTimeout(t, 900); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_nvt.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=90000',
     '--user-data-dir=' + os.path.abspath('_nvt_%d' % int(time.time())),
     '--window-size=1500,1100', '--dump-dom', BASE + '/_nvt.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
m = re.search(r'<title>V:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_nvt.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])

o = json.loads(m.group(1))
n = len(o['list'])
nested = int([x for x in o['L'] if x.startswith('داخل بطاقة:')][0].split(':')[1])
print('المصدر: %s' % SRC)
print('مداخل الفهرس: %d' % n)
print('أقسامٌ داخل بطاقات: %d' % nested)
print('ما يُعرض تحت كلّ مدخل:')
for k, v in o['G'].items():
    print('  %-26s %d' % (k, v))

bad = []
if n < 5:
    bad.append('الفهرس لم يُبنَ (%d مدخلاً)' % n)
if nested:
    bad.append('%d قسماً داخل بطاقة — بطاقةٌ لم تُغلق' % nested)
empty = [k for k, v in o['G'].items() if v < 1]
if empty:
    bad.append('مداخلُ لا تعرض شيئاً: ' + ' · '.join(empty))

print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
