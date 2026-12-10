# -*- coding: utf-8 -*-
"""القناتان: أجارتان أم شريكتان؟

التخزين في المتصفّح يتبع النطاق لا المسار. فالسؤال ليس نظرياً: تُملأ
النسخةُ الحيّة ببياناتٍ لها بصمةٌ فريدة، ثمّ تُفتح التجريبيةُ في
المتصفّح نفسه — أتراها؟

وتُملأ التجريبيةُ ببصمةٍ أخرى، ثمّ تُفتح الحيّة — أتراها؟

والجواب المطلوب: لا، ولا. وإلّا فتجربةٌ واحدة تُفسد شهوراً.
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
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)


def state(sal, mark):
    st = json.loads(json.dumps(blank))
    st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW,
               'income': {'salary': sal, 'extra': 0}})
    st['months'] = {'2026-08': {'items': [
        {'id': mark, 'c': 'grocery', 'a': sal, 't': mark, 'd': '2026-08-10',
         'at': NOW}], 'dist': {}, 'distAt': NOW, 'setup': True}}
    return st


PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ %SEED% }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1000px;height:800px;border:0"; fr.src="%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var i=0;
  var S=[ function(){}, function(){}, function(){
    var ls={}, k;
    for(var n=0;n<localStorage.length;n++){
      k = localStorage.key(n);
      if(/khettati/.test(k)){
        var v={}; try{ v=JSON.parse(localStorage.getItem(k)||"{}"); }catch(e){}
        var ids=[]; for(var mk in (v.months||{}))
          (v.months[mk].items||[]).forEach(function(x){ ids.push(x.id); });
        ls[k] = { راتب:(v.income||{}).salary, حركات:ids.sort() };
      }
    }
    document.title="C:"+JSON.stringify({ مفاتيح:Object.keys(ls).sort(), تفصيل:ls });
  }];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){} setTimeout(t,1300); })();
};
</script></body>"""


def run(src, seed, prof):
    io.open(os.path.join(ROOT, '_ch.html'), 'w', encoding='utf-8').write(
        PAGE.replace('%SEED%', seed).replace('%SRC%', src))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=40000',
         '--user-data-dir=' + os.path.abspath(prof), '--window-size=1100,900',
         '--dump-dom', BASE + '/_ch.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'<title>C:(.*?)</title>', r.stdout, re.S)
    return json.loads(m.group(1)) if m else {'خطأ': r.stdout[-150:]}


ST = str(int(time.time()))
PROF = '_pch_' + ST          # ملفٌّ واحد: المتصفّح نفسه، كما يقع فعلاً

seed_live = 'localStorage.setItem("khettati_v3", %s);' % json.dumps(
    json.dumps(state(9000, 'LIVE9000'), ensure_ascii=False))
a = run('./index.html', seed_live, PROF)
print('١ · فُتحت الحيّة وفيها LIVE9000')
print('   ' + json.dumps(a, ensure_ascii=False)[:220])

b = run('./beta/index.html', '', PROF)
print('٢ · ثمّ التجريبية في المتصفّح نفسه')
print('   ' + json.dumps(b, ensure_ascii=False)[:300])

seed_beta = 'localStorage.setItem("khettati_v3_beta", %s);' % json.dumps(
    json.dumps(state(3000, 'BETA3000'), ensure_ascii=False))
c = run('./beta/index.html', seed_beta, PROF)
print('٣ · وملئت التجريبية بـ BETA3000')
print('   ' + json.dumps(c, ensure_ascii=False)[:300])

d = run('./index.html', '', PROF)
print('٤ · ثمّ عُدنا إلى الحيّة')
print('   ' + json.dumps(d, ensure_ascii=False)[:300])

live = (d.get('تفصيل') or {}).get('khettati_v3') or {}
beta = (d.get('تفصيل') or {}).get('khettati_v3_beta') or {}
ok = (live.get('راتب') == 9000 and 'LIVE9000' in (live.get('حركات') or [])
      and 'BETA3000' not in (live.get('حركات') or [])
      and beta.get('راتب') == 3000)
print()
print('الحكم: %s' % ('جارتان — لا تختلط' if ok else 'شريكتان — اختلطت'))

try:
    os.remove(os.path.join(ROOT, '_ch.html'))
except OSError:
    pass
raise SystemExit(0 if ok else 1)
