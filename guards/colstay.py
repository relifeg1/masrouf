# -*- coding: utf-8 -*-
"""عمودُ «بنود المصروف» لا يتزحزح حين يظهر قسمٌ جديد.

قال صاحبُها: أضفتُ فرعاً في «أقساط» فظهرت بطاقةُ «التزاماتك» — فانتقل
عمودُ البنود إلى الجهة الأخرى. وليست أوّلَ مرّة.

يُقاس بالمقارنة: تُرسم شاشةُ الخطة **بلا قسطٍ نشط**، ويُقرأ عمودُ كلِّ
قسم. ثمّ يُضاف القسطُ فتظهر «التزاماتك»، وتُرسم ثانيةً:

  ■ **«بنود المصروف» في العمود نفسِه** قبلَ ظهورها وبعدَه
  ■ **ولا يتزحزح قسمٌ كان موضوعاً** — الجديدُ يُوضع، والقديمُ يثبت
  ■ ويُقاس في عرضين (١٣٠٠ و١٦٠٠) فالسلوكُ واحد

وحالٌ ثانية أخطر — وهي التي أفلتت من الحارس أوّلَ مرّة: **أوّلُ رسمٍ
يقع والقائمةُ قصيرةٌ** (بندٌ واحدٌ ظاهر)، ثمّ تطول من واجهة التطبيق.
فالذاكرةُ التي تمنع القفزَ كانت تسجن القرارَ الأوّل طولَ الجلسة —
والقائمةُ صارت جسدَ الصفحة وهي في العمود الضيّق.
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
SRC = os.environ.get('CS_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
YY, MM = int(CURM[:4]), int(CURM[5:])
END = '%04d-%02d' % (YY + (1 if MM + 3 > 12 else 0), ((MM + 2) % 12) + 1)

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 5467, 'extra': 0}, 'accts': [], 'wish': [],
    'year': CURM[:4], 'invCap': 470,
    'goals': [{'id': 'g1', 'n': 'صندوق الطوارئ', 'e': '🛟', 'c': '#3b82f6',
               'm': 200, 'tg': 2, 'saved': 0},
              {'id': 'g2', 'n': 'الزواج', 'e': '💍', 'c': '#a855f7',
               'm': 1000, 'tg': 100000, 'saved': 0}],
    'invest': [{'id': 'v1', 'n': 'محفظتي', 'e': '📈', 'kind': 'self',
                'mng': 'self', 'type': 'other', 'risk': 'mid', 'track': 'total',
                'm': 470, 'val': 470, 'in': 470, 'zak': True,
                'hist': {CURM: 470}, 'mv': []}]})
PLAN = {'fuel': 400, 'grocery': 200, 'telecom': 442, 'food': 200,
        'health': 400, 'personal': 500, 'family': 200, 'charity': 60,
        'install': 200}
for c in st['cats']:
    c['p'] = PLAN.get(c['k'], 0)
    c['hidden'] = c['k'] not in PLAN and c['k'] != 'invest'
    c['subs'] = []
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW,
                       'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:%W%px;height:2600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  /* أين وقع كلُّ قسم: A أو B أو «عابر» */
  function sides(){
    var out={};
    [].slice.call(d.querySelectorAll(".sec h2")).forEach(function(h){
      var nm=h.textContent.trim(), el=h.parentNode, side="عابر";
      while(el){
        if(el.classList && el.classList.contains("colA")){ side="A"; break; }
        if(el.classList && el.classList.contains("colB")){ side="B"; break; }
        el=el.parentNode;
      }
      /* أيُّ صندوقِ عمودين؟ — فقد يكون في الصفحة أكثرُ من واحد */
      var bx=[].slice.call(d.querySelectorAll(".colwrap"));
      var b=el; while(b && !(b.classList && b.classList.contains("colwrap"))) b=b.parentNode;
      out[nm]=side+(b?("#"+bx.indexOf(b)):"");
    });
    return out;
  }
  function fld(lab){
    var out=null;
    [].slice.call(d.querySelectorAll(".dlg .f2")).forEach(function(f){
      var l=f.querySelector("label");
      if(!out && l && l.textContent.indexOf(lab)>=0)
        out=f.querySelector("select,input,textarea");
    });
    return out;
  }
  function fire(el, ev){ el.dispatchEvent(new w.Event(ev||"change",{bubbles:true})); }
  var t=d.querySelector('[data-tab="plan"]'); if(t) t.click();
  setTimeout(function(){
    O.before = sides();
    /* يُفتح «أقساط» ثمّ يُضاف فرعُ قسطٍ — كما فعل صاحبُها، حيّاً بلا
       إعادةِ تحميلٍ تمحو ذاكرةَ التوزيع */
    var op=d.querySelector('[data-open="install"], [data-cat="install"], [data-opencat="install"]');
    if(!op){
      [].slice.call(d.querySelectorAll("[data-addsub]")).length;
    }
    if(op) op.click();
    setTimeout(function(){
      var ab=d.querySelector('[data-addsub="install"]');
      if(!ab){ O.err.push("لا زرَّ إضافةِ فرعٍ في أقساط"); done(); return; }
      ab.click();
      setTimeout(function(){
        var nm=fld("الاسم"), ty=fld("النوع"), am=fld("المبلغ");
        if(!nm){ O.err.push("لا حقلَ اسمٍ في حوار الفرع"); done(); return; }
        nm.value="تقسيم الاشتراك نادي"; fire(nm,"input");
        if(ty){ ty.value="inst"; fire(ty); }
        setTimeout(function(){
          var nm2=fld("الاسم"); if(nm2 && !nm2.value){ nm2.value="تقسيم الاشتراك نادي"; fire(nm2,"input"); }
          var am2=fld("المبلغ"); if(am2){ am2.value="140"; fire(am2,"input"); }
          /* قسطٌ حقيقيّ: ثلاثةُ أشهرٍ متبقّية — وبها تظهر «التزاماتك» */
          var lf=fld("عدد الأشهر"); if(lf){ lf.value="3"; fire(lf,"input"); }
          O.hasLeft = !!lf;
          var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
          setTimeout(function(){
            O.after = sides();
            /* ثمّ رسماتٌ متتابعةٌ من واجهته: ترتيبٌ · فتحُ بندٍ ·
               مقارنةٌ بشهرٍ ماضٍ · ذهابٌ وإياب. وبعد كلٍّ منها يُقرأ
               موضعُ «بنود المصروف» — فالذاكرةُ لا تسجنه في الضيّق. */
            var steps = [
              '[data-sort="least"]', '[data-open="grocery"]',
              '[data-sort="mine"]', '[data-tab="dash"]', '[data-tab="plan"]'
            ];
            O.walk = [];
            (function nxt(i){
              if(i >= steps.length){ done(); return; }
              var b2 = d.querySelector(steps[i]);
              if(b2) b2.click();
              setTimeout(function(){
                var sd = sides();
                O.walk.push(steps[i] + "=" + (sd["بنود الخطة"] || sd["بنود المصروف"] || "—"));
                nxt(i + 1);
              }, 700);
            })(0);
          }, 1400);
        }, 700);
      }, 900);
    }, 900);
  }, 1500);
  function done(){ document.title="C:"+JSON.stringify(O); }
};
</script></body>"""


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

bad = []
report = []
for W in (1300, 1600):
    io.open(os.path.join(ROOT, '_cs.html'), 'w', encoding='utf-8').write(
        PAGE.replace('%KEY%', json.dumps(KEY))
            .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
            .replace('%CURM%', CURM).replace('%END%', END)
            .replace('%W%', str(W - 40))
            .replace('%SRC%', SRC))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox',
         '--virtual-time-budget=60000',
         '--user-data-dir=' + os.path.abspath('_cs_%d_%d' % (W, int(time.time()))),
         '--window-size=%d,2600' % W, '--dump-dom', BASE + '/_cs.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'<title>C:(.*?)</title>', r.stdout, re.S)
    if not m:
        raise SystemExit('لا عنوان عند %d :: %s' % (W, r.stdout[-200:]))
    o = json.loads(m.group(1))
    bad += o['err']
    B, A = o.get('before') or {}, o.get('after') or {}
    report.append('  عرض %d' % W)
    report.append('    قبل  : %s' % ' · '.join(
        '%s=%s' % (k, v) for k, v in B.items()))
    report.append('    بعد  : %s' % ' · '.join(
        '%s=%s' % (k, v) for k, v in A.items()))
    if 'التزاماتك' in B:
        bad.append('عرض %d: «التزاماتك» ظاهرةٌ قبل إضافة القسط — القياسُ باطل' % W)
    if 'التزاماتك' not in A:
        bad.append('عرض %d: «التزاماتك» لم تظهر بعد إضافة القسط — القياسُ باطل' % W)
    moved = []
    for k in B:
        if k in A and A[k] != B[k]:
            moved.append('%s: %s ← %s' % (k, B[k], A[k]))
    if moved:
        bad.append('عرض %d: تزحزح %s' % (W, ' · '.join(moved)))
    walk = o.get('walk') or []
    report.append('    مسيرٌ : %s' % ' · '.join(walk))
    # شاشةٌ لا قسمَ فيها لا تُحاسَب — «—» غيابٌ لا تزحزح
    # وجدولُ البنود بأعمدة النموذج يعبر العمودين على العريض — «عابر» ثباتٌ لا تزحزح
    stray = [x for x in walk if not x.endswith('=A#0') and not x.endswith('=—')
             and not x.endswith('=عابر')]
    if stray:
        bad.append('عرض %d: خرج عمودُ البنود من العريض بعد %s'
                   % (W, ' · '.join(stray)))

print('\n'.join(report))
print()
print('النتيجة: ' + ('العمودُ ثابتٌ وإن ظهر جارُه'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
