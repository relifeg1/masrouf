# -*- coding: utf-8 -*-
"""بعد الشراء: أيُسأل بعد شهر، ويشهد السجلُّ على صاحبه؟

خمسُ أمنياتٍ مشتراة:
  ثلاثٌ اشتُريت في أسبوع تسجيلها — أُجيب عنها: اثنتان لا تُستعملان
  وواحدةٌ انتُظرت شهرين قبل شرائها وتُستعمل
  وواحدةٌ مضى على شرائها أربعون يوماً ولم يُسأل عنها  → تُسأل
  وواحدةٌ اشتُريت قبل خمسة أيّام                        → لا تُسأل بعد

  فسجلُّه: «في أسبوعها ٣ منها ٢ لا تستعملها» · «انتظرتَها ١ منها ٠».
  وأمنيةٌ حديثةٌ مفتوحةٌ يُذكَّر فيها بدفتره لا بنصيحة.
  والتقريرُ يقول كم أُنفق على الأمنيات في المدّة.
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
SRC = os.environ.get('AT_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
D = 86400000
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}, 'invest': [], 'goals': []})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
c0 = st['cats'][0]
c0.update({'hidden': False, 'n': 'معيشة', 'p': 6000, 't': 'var'})


def bought(i, n, price, bat_days, haste_days, use=None, px=None, paid=None):
    bat = NOW - bat_days * D
    o = {'id': i, 'n': n, 'e': '🎁', 'price': price, 'bought': True,
         'at': bat - haste_days * D, 'bat': bat, 'bm': CURM,
         'paid': paid if paid is not None else price}
    if use is not None:
        o['use'] = use
    if px:
        o['px'] = px
    return o


st['wish'] = [
    bought('b1', 'محفظة', 300, 45, 2, use=0),
    bought('b2', 'ساعة', 700, 50, 1, use=0),
    bought('b3', 'سمّاعة', 400, 60, 5, use=2),
    bought('b4', 'كرسي', 900, 70, 60, use=2,
           px=[{'v': 1200, 'd': CURM + '-01', 's': 'متجر'}], paid=900),
    bought('b5', 'حقيبة', 250, 40, 3),
    bought('b6', 'مصباح', 150, 5, 1),
    {'id': 'lw', 'n': 'جوّال', 'e': '📱', 'price': 4000, 'bought': False,
     'at': NOW, 'imp': 3},
]
st['months'] = {CURM: {'items': [{'id': 'x1', 'c': c0['k'], 'a': 800, 't': 'صرف',
                                  'd': CURM + '-03'}],
                       'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1200px;height:1800px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, L=[];
  function txt(sel){ var e=d.querySelector(sel);
    return e ? e.innerText.replace(/\\s+/g," ").trim() : "-"; }
  function secCard(name){
    var secs=[].slice.call(d.querySelectorAll(".sec"));
    for(var j=0;j<secs.length;j++){
      if((secs[j].textContent||"").indexOf(name)>=0){
        var c=secs[j].nextElementSibling;
        return c ? c.innerText.replace(/\\s+/g," ").trim() : "-";
      }
    }
    return "لا قسم";
  }
  var S=[
    function(){ var t=d.querySelector('[data-tab="wish"]'); if(t) t.click(); },
    function(){
      L.push("السؤال: "+secCard("سؤالٌ بعد شهر").slice(0,150));
      L.push("السجل: "+secCard("سجلُّك").slice(0,160));
      var b=d.querySelector('[data-wuse="b5|0"]'); L.push("زرّ لا:"+!!b);
      if(b) b.click();
    },
    function(){
      L.push("بعد الإجابة: "+secCard("سؤالٌ بعد شهر").slice(0,60));
      L.push("السجل٢: "+secCard("سجلُّك").slice(0,120));
      var b=d.querySelector('[data-wsel="lw"]'); if(b) b.click();
    },
    function(){
      [].slice.call(d.querySelectorAll(".wway")).forEach(function(r){
        var t=(r.querySelector("b")||{textContent:""}).textContent.trim();
        if(/سجلُّك/.test(t)) L.push("شهادة: "+r.innerText.replace(/\\s+/g," ").trim());
      });
      var t2=d.querySelector('[data-tab="rep"]'); if(t2) t2.click();
      /* التقاريرُ تفتح على «تحليل» منذ أن صارت تبويبين — وأقسامُ العرض
         خلف تبويبها. فيُبدَّل قبل أن تُقرأ. */
      var sw=d.querySelector('[data-reptab="show"]'); if(sw) sw.click();
    },
    function(){
      L.push("التقرير: "+secCard("الأمنيات").slice(0,220));
      document.title="A:"+JSON.stringify(L);
    }
  ];
  (function t(){ if(i>=S.length) return; try{ S[i++](); }catch(e){ L.push("ERR:"+e.message);} setTimeout(t,1400); })();
};
</script></body>"""

io.open(os.path.join(ROOT, '_at.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_at_%d' % int(time.time())),
     '--window-size=1300,1800', '--dump-dom', BASE + '/_at.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
mm = re.search(r'<title>A:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_at.html'))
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


has(r'السؤال: .*حقيبة', 'ما مضى شهرٌ على شرائه لا يُسأل عنه')
if re.search(r'السؤال: .*مصباح', j):
    bad.append('يُسأل عن شراءٍ عمرُه أيّام')
if re.search(r'السؤال: .*محفظة', j):
    bad.append('يُسأل عمّا أُجيب عنه')
has(r'السجل: .*اشتريتَها في أسبوعها 3 أمنية 2 لا تستعملها', 'سجلُّ العجلة خطأ')
has(r'السجل: .*انتظرتَها شهراً فأكثر 1 أمنية 0 لا تستعملها', 'سجلُّ الانتظار خطأ')
has(r'زرّ لا:true', 'لا أزرارَ للإجابة')
has(r'بعد الإجابة: (لا قسم|-)', 'يُسأل مرّتين')
has(r'السجل٢: .*في أسبوعها 4 أمنية 3 لا تستعملها', 'الإجابةُ لا تدخل السجلّ')
has(r'شهادة: ◑ سجلُّك يشهد من 4 أمنيةٍ اشتريتَها في أسبوعها، 3 لا تستعملها اليوم',
    'السجلُّ لا يشهد عند الحديثة')
has(r'شهادة: .*هذا دفترُك لا نصيحتي', 'لا يُصرَّح بمصدر الحكم')
has(r'التقرير: .*أنفقتَ عليها 6 أمنيةً', 'التقرير لا يعدّ الأمنيات')
has(r'التقرير: .*2,700', 'التقرير لا يجمع ما أُنفق')
print()
print('النتيجة: ' + ('سليم' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
