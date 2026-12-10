# -*- coding: utf-8 -*-
"""مرشدُ الترقية: أيعرف ما بُني بأدواتٍ أقدم؟ وأينقله سليماً؟

يُبنى حالُ صاحبٍ على ١.٣.٠ بنى ما احتاجه بما كان عنده:

  · «الزواج» بنداً في الخطة — ٥٠٠ شهرياً، ولم يُصرف منه ريال
  · «صندوق الطواري» بنداً كذلك — باسمٍ غير مطابق (بلا همزة)
  · «مشروعي» بنداً بلا اسمٍ دالٍّ — يُعرف بالبنية وحدَها
  · «استثمار شهري» هدفاً بلا نهاية
  · «بقالة» بنداً حقيقيّاً يُصرف — **يجب ألّا يُمسّ**
  · «أقساط» بنداً بفروعٍ يُصرف — **يجب ألّا يُمسّ**

فيُقاس ثلاثة:

■ أيجد الأربعة ولا يجد البندين الحقيقيّين؟
■ وهل النقلُ يحفظ المال — المُدَّخر والقسط كما هما؟
■ وهل «اتركه» يسكته و«انقله» لا يحذف شيئاً؟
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
SRC = os.environ.get('MG_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
Y, M = int(CURM[:4]), int(CURM[5:])


def shift(n):
    y, m = Y, M - n
    while m < 1:
        m += 12
        y -= 1
    return '%04d-%02d' % (y, m)


st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': shift(3),
           'income': {'salary': 9000, 'extra': 0},
           'goals': [{'id': 'gv', 'n': 'محفظة الأسهم', 'e': '📈', 'c': '#0F7355',
                      'mode': 'endless', 'mult': 1, 'saved': 7000, 'm': 600,
                      'date': '', 'arch': False},
                     {'id': 'gf', 'n': 'صندوق الطوارئ', 'e': '🛟', 'c': '#0F7355',
                      'mode': 'fixed', 'target': 30000, 'mult': 1, 'saved': 5000,
                      'm': 500, 'date': '', 'arch': False},
                     {'id': 'ge', 'n': 'ادخار مفتوح', 'e': '💰', 'c': '#0F7355',
                      'mode': 'endless', 'mult': 1, 'saved': 900, 'm': 100,
                      'date': '', 'arch': False}],
           'invest': [], 'wish': []})
# بنودُه كما بناها بيده
st['cats'] = [
    {'k': 'groc', 'n': 'بقالة', 'e': '🛒', 'c': '#C9A227', 'p': 900, 'subs': [], 't': 'need'},
    {'k': 'zwj', 'n': 'الزواج', 'e': '💍', 'c': '#4C3AE3', 'p': 500, 'subs': [], 't': 'need'},
    {'k': 'twr', 'n': 'صندوق الطواري', 'e': '🛟', 'c': '#0F7355', 'p': 300,
     'subs': [], 't': 'need'},
    {'k': 'msh', 'n': 'مشروعي', 'e': '🎯', 'c': '#B4530A', 'p': 400, 'subs': [], 't': 'need'},
    {'k': 'aqs', 'n': 'أقساط', 'e': '📅', 'c': '#8B1E3F', 'p': 700,
     'subs': [{'id': 'q1', 'n': 'تابي', 'p': 300, 't': 'fix'},
              {'id': 'q2', 'n': 'تمارا', 'p': 400, 't': 'fix'}], 't': 'need'},
]
st['months'] = {}
for n in (3, 2, 1, 0):
    mk = shift(n)
    items = [{'id': 'g%d' % n, 'c': 'groc', 'a': 880, 't': 'بقالة', 'd': mk + '-05'},
             {'id': 'a%d' % n, 'c': 'aqs', 'a': 700, 't': 'أقساط', 'd': mk + '-01',
              'auto': True}]
    if n == 1:                      # ريالٌ واحدٌ خرج من الزواج — لا يكفي لنفيه
        items.append({'id': 'z1', 'c': 'zwj', 'a': 40, 't': 'عربون', 'd': mk + '-09'})
    st['months'][mk] = {'items': items, 'dist': {}, 'distAt': NOW,
                        'setup': True, 'log': []}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:1500px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={ found:[], steps:[] };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function card(){ return d.querySelector(".flag.mig"); }
  function name(){ var c=card(); return c ? (c.querySelector(".nm")||{textContent:"—"}).textContent.trim() : ""; }
  function why(){ var c=card(); return c ? (c.querySelector(".sub")||{textContent:""}).textContent.trim() : ""; }
  var t=d.querySelector('[data-tab="dash"]'); if(t) t.click();
  setTimeout(function(){
    /* يُمشى على ما وجده: يُنقل الأوّلُ ثمّ يُترك الثاني ثمّ يُنقل الباقي */
    var i=0;
    (function step(){
      var c=card();
      if(!c || i>8){ finish(); return; }
      O.found.push(name()+" — "+why().slice(0,60));
      var b = (i===1) ? c.querySelector("[data-migno]") : c.querySelector("[data-migok]");
      O.steps.push((i===1?"ترك ":"نقل ")+name());
      i++;
      if(b) b.click();
      setTimeout(step, 500);
    })();
  }, 800);
  function finish(){
    var o=S();
    O.goals=(o.goals||[]).map(function(g){ return g.n+"="+g.saved+"/"+g.m+(g.arch?" [مؤرشف]":""); });
    O.invest=(o.invest||[]).map(function(v){ return v.n+"="+v.val+"/"+v.m; });
    O.cats=(o.cats||[]).map(function(c){ return c.n+(c.hidden?"[مخفي]":""); });
    O.items=0; for(var mk in (o.months||{})) O.items+=(o.months[mk].items||[]).length;
    document.title="M:"+JSON.stringify(O);
  }
};
</script></body>"""

io.open(os.path.join(ROOT, '_mg.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_mg_%d' % int(time.time())),
     '--window-size=1340,1500', '--dump-dom', BASE + '/_mg.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')

# ── كنسُ مجلّدات المتصفّح: يتراكم ألوفاً فيخنق القرصَ ويُسقط الحرّاس ──
def _sweep(_d=os.path.dirname(os.path.abspath(__file__))):
    import shutil
    import glob
    now = time.time()
    for p in glob.glob(os.path.join(_d, "_*_1*")):
        if not os.path.isdir(p):
            continue
        try:
            if now - os.path.getmtime(p) < 120:
                continue
            shutil.rmtree(p, ignore_errors=True)
        except OSError:
            pass


_sweep()

m = re.search(r'<title>M:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_mg.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))
for x in o['found']:
    print('  وجد: ' + x)
print('  الخطوات: ' + ' · '.join(o['steps']))
print('  الأهداف: ' + ' | '.join(o['goals']))
print('  المحافظ: ' + ' | '.join(o['invest']))
print('  البنود: ' + ' | '.join(o['cats']))
print('  العمليات: %d' % o['items'])

j = ' '.join(o['found'])
bad = []
for want in ('الزواج', 'صندوق الطواري', 'مشروعي', 'محفظة الأسهم'):
    if want not in j:
        bad.append('لم يجد «%s»' % want)
for never in ('بقالة', 'أقساط'):
    if never in j:
        bad.append('عرض نقلَ «%s» وهو بندُ صرفٍ حقيقيّ' % never)
# العطبُ الذي وقع: هدفٌ اسمُه «صندوق» عُرض محفظةً
if 'صندوق الطوارئ' in j:
    bad.append('عرض «صندوق الطوارئ» محفظةً — وهو هدفٌ قبل كلّ شيء')
if 'ادخار مفتوح' in j:
    bad.append('عرض ادّخاراً مفتوحاً محفظةً — «بلا نهاية» ليست دليلاً')
gj = ' '.join(o['goals'])
if 'الزواج=40/500' not in gj:
    bad.append('المُدَّخر أو القسط تغيّر في النقل')
if 'محفظة الأسهم' not in ' '.join(o['invest']):
    bad.append('لم يُنشأ وعاءُ الهدف')
if '7000' not in ' '.join(o['invest']):
    bad.append('مالُ الهدف لم يصل إلى وعائه')
# ويبقى هدفاً: لا يُؤرشف ولا يُحذف
if 'محفظة الأسهم=7000/600' not in ' '.join(o['goals']):
    bad.append('الهدفُ لم يبقَ هدفاً بمالِه وقسطه بعد الوصل')
if 'محفظة الأسهم' in ' '.join(o['goals']) and '[مؤرشف]' in    [g for g in o['goals'] if 'محفظة الأسهم' in g][0]:
    bad.append('الهدفُ أُرشف — والمطلوب أن يبقى')
if 'الزواج[مخفي]' not in ' '.join(o['cats']):
    bad.append('البندُ لم يُخفَ (أو حُذف)')
if o['items'] != 9:
    bad.append('العملياتُ تغيّر عددُها (%d بدل 9)' % o['items'])
print()
print('النتيجة: ' + ('المرشدُ يعرف وينقل بلا فقد' if not bad else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
