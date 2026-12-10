# -*- coding: utf-8 -*-
"""الإيداعُ يصل إلى المحفظة — بالفرق لا بالمجموع.

كتب صاحبُه خمسين ريالاً في «أبيان» من شاشة المصروف، ثمّ نظر في شاشة
الاستثمار فلم يجد للخمسين أثراً: «ما ساهمتَ به» كما هو، و«قيمتُها
اليوم» كما هي، والربحُ كما هو. فقُيّد الإيداعُ في توزيع الشهر ولم يصل
إلى المحفظة نفسِها.

وأخطرُ من عدم الوصول أن يصل مرّتين: من كتب خمسين ثمّ صحّحها سبعين لا
يريد مئةً وعشرين. فيُقاس الثلاثة:

  · يصل: خمسون تزيد ما ساهمتَ به وقيمتَها خمسين
  · ويُصحَّح بالفرق: سبعون بعد خمسين تزيد عشرين لا سبعين
  · ويُرفع بالتصفير: صفرٌ يردّ الرقمين كما كانا

■ وما كان مربوطاً بحساب لا يُمسّ: قيمتُه رصيدُ حسابه، والرصيدُ
  يتحرّك بالتحويل لا بالكتابة.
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
SRC = os.environ.get('DP_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
_Y, _M = int(CURM[:4]), int(CURM[5:])
PRV = '%04d-%02d' % ((_Y, _M - 1) if _M > 1 else (_Y - 1, 12))

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 12000, 'extra': 0}, 'goals': [], 'wish': [],
           'accts': [{'id': 'a1', 'n': 'محفظة مربوطة', 'bank': 'الراجحي',
                      'bal': 5000, 'open': 5000, 'log': [], 'link': 'i:v2',
                      'kind': 'wallet'}],
           'invest': [{'id': 'v1', 'n': 'أبيان', 'e': '📈', 'kind': 'auto',
                       'm': 400, 'val': 12400, 'in': 11000,
                       'hist': {PRV: 12400}},
                      {'id': 'v2', 'n': 'مربوطة بحساب', 'e': '📊', 'kind': 'self',
                       'm': 300, 'val': 0, 'in': 4000}]})
for i, c in enumerate(st['cats']):
    c['p'] = [1500, 900][i] if i < 2 else 0
    c['hidden'] = i >= 2 and c['k'] != 'invest'
    if c['k'] == 'invest':
        c['p'] = 700
        c['hidden'] = False
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:1600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ steps: [] };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function snap(tag){
    var o=S();
    O.steps.push(tag + " :: " + (o.invest||[]).map(function(v){
      return v.n + " in=" + v["in"] + " val=" + v.val
           + " dist=" + (((o.months||{})["%M%"]||{}).dist||{})["i:"+v.id];
    }).join(" | "));
  }
  function put(id, val){
    var f=d.querySelector('input[data-iquick="' + id + '"]');
    if(!f){ O.steps.push("لا حقلَ إيداعٍ لـ" + id); O.missed=(O.missed||0)+1; return false; }
    f.value=String(val); f.dispatchEvent(new w.Event("change",{bubbles:true}));
    return true;
  }
  var t=d.querySelector('[data-tab="spend"]'); if(t) t.click();
  setTimeout(function(){
    /* بندُ الاستثمار يتفرّع فتظهر حقولُ المحافظ */
    var op=[].slice.call(d.querySelectorAll("[data-qsub]")).filter(function(e){
      return /استثمار/.test(e.textContent); })[0];
    if(op) op.click(); else O.steps.push("لا مقبضَ تفرّعٍ لبند الاستثمار");
    setTimeout(function(){
      O.fields=d.querySelectorAll("input[data-iquick]").length;
      function parent(){
        var p=[].slice.call(d.querySelectorAll(".qtab")).filter(function(e){
          return /استثمار/.test(e.textContent) && !e.classList.contains("qsub"); })[0];
        if(!p) return "لا صفَّ لبند الاستثمار";
        return [].slice.call(p.children).map(function(c){
          return c.tagName === "INPUT" ? c.value
               : c.innerText.replace(/\s+/g," ").trim().slice(0,10); }).join(" | ");
      }
      function head(){
        return [].slice.call(d.querySelectorAll(".qinc .qs")).map(function(e){
          return e.innerText.replace(/\s+/g," ").trim(); }).join(" · ");
      }
      snap("قبل");
      O.parentBefore = parent();
      put("v1", 50);
      setTimeout(function(){
        snap("بعد 50");
        put("v1", 70);
        setTimeout(function(){
          snap("بعد تصحيحها 70");
          put("v1", 0);
          setTimeout(function(){
            snap("بعد التصفير");
            put("v2", 300);          /* المربوطةُ بحساب */
            setTimeout(function(){
              snap("مربوطة +300");
            O.parentAfter = parent();
            O.head = head();
            /* شاشةُ الاستثمار: الخانةُ تحمل رقمَها، والربحُ لا يتغيّر
               بالإيداع — يُقاس على المحفظة نفسِها قبلَه وبعده. */
            function invRow(){
              var r=[].slice.call(d.querySelectorAll(".qtab")).filter(function(e){
                return /أبيان/.test(e.textContent); })[0];
              if(!r) return { txt: "لا صفَّ لأبيان", field: "", gain: "" };
              var cs=[].slice.call(r.children);
              return {
                txt: cs.map(function(c){
                  return c.tagName === "INPUT" ? ("حقل=" + (c.value || "فارغ"))
                       : c.innerText.replace(/\s+/g," ").trim().slice(0,26);
                }).join(" | "),
                field: (cs[1] && cs[1].value) || "فارغ",
                gain: (cs[2] && cs[2].innerText.replace(/\s+/g," ").trim()) || ""
              };
            }
            var iv=d.querySelector('[data-tab="inv"]'); if(iv) iv.click();
            setTimeout(function(){
              var a=invRow();
              O.invBefore=a.txt; O.gainBefore=a.gain;
              O.bars = d.querySelectorAll(".ispark.big .sb").length;
              /* يُودَع ثمّ يُعاد النظر: الرقمُ يظهر والربحُ لا يتحرّك */
              var sp=d.querySelector('[data-tab="spend"]'); if(sp) sp.click();
              setTimeout(function(){
                /* الضغطةُ تفتح وتغلق — فلا تُضغط إن كانت الفروعُ ظاهرة */
                if(!d.querySelector('input[data-iquick]')){
                  var op2=[].slice.call(d.querySelectorAll("[data-qsub]")).filter(function(e){
                    return /استثمار/.test(e.textContent); })[0];
                  if(op2) op2.click();
                }
                setTimeout(function(){
                  O.put2 = put("v1", 500);
                  setTimeout(function(){
                    var iv2=d.querySelector('[data-tab="inv"]'); if(iv2) iv2.click();
                    setTimeout(function(){
                      var b=invRow();
                      O.invAfter=b.txt; O.gainAfter=b.gain; O.fieldAfter=b.field;
                      document.title="D:"+JSON.stringify(O);
                    }, 700);
                  }, 600);
                }, 600);
              }, 600);
            }, 700);
            return;
            }, 500);
          }, 500);
        }, 500);
      }, 500);
    }, 600);
  }, 900);
};
</script></body>"""

io.open(os.path.join(ROOT, '_dp.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC).replace('%M%', CURM))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_dp_%d' % int(time.time())),
     '--window-size=1340,1600', '--dump-dom', BASE + '/_dp.html'],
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

m = re.search(r'<title>D:(.*?)</title>', r.stdout, re.S)
try:
    os.remove(os.path.join(ROOT, '_dp.html'))
except OSError:
    pass
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-240:])
o = json.loads(m.group(1))
print('  حقولُ الإيداع: %s' % o.get('fields'))
print('  صفُّ الأب قبل : %s' % o.get('parentBefore'))
print('  صفُّ الأب بعد : %s' % o.get('parentAfter'))
print('  الصدر        : %s' % o.get('head'))
print('  صفُّ الاستثمار قبل الإيداع: %s' % o.get('invBefore'))
print('  وبعد إيداع ٥٠٠            : %s' % o.get('invAfter'))
print('  أعمدةُ الرسم              : %s' % o.get('bars'))
for x in o['steps']:
    print('  ' + x)

j = '\n'.join(o['steps'])
bad = []
if o.get('fields', 0) < 2:
    bad.append('بندُ الاستثمار لا يتفرّع إلى محافظه')
if 'بعد 50 :: أبيان in=11050 val=12450' not in j:
    bad.append('الإيداعُ لا يصل إلى المحفظة')
if 'بعد تصحيحها 70 :: أبيان in=11070 val=12470' not in j:
    bad.append('التصحيحُ يُضاف بالمجموع لا بالفرق')
if 'بعد التصفير :: أبيان in=11000 val=12400' not in j:
    bad.append('التصفيرُ لا يردّ الرقمين كما كانا')
if not re.search(r'مربوطة \+300 :: .*مربوطة بحساب in=4000 ', j):
    bad.append('المربوطةُ بحسابٍ مُسّت — وقيمتُها رصيدُ حسابها')
# الأبُ يقرأ ما يقرأ أبناؤه: خطّتُه ٧٠٠ وقد أُودع ٣٠٠ فيبقى ٤٠٠
pa = o.get('parentAfter') or ''
if '300' not in pa:
    bad.append('صفُّ بند الاستثمار لا يرى ما أُودع في محافظه (%s)' % pa)
if '400' not in pa:
    bad.append('متبقّي بند الاستثمار لا ينقص بالإيداع (%s)' % pa)
# ولا يُعدّ الإيداعُ مرّتين: «صُرف» في الصدر إنفاقٌ لا ادّخار
hd = o.get('head') or ''
if not re.search(r'صُرف\s*0', hd):
    bad.append('الإيداعُ عُدّ في «صُرف» — فيُطرح مرّتين من يبقى من دخلك (%s)' % hd)
if not re.search(r'ادّ?خار\s*300', hd):
    bad.append('الإيداعُ لا يُعدّ في «ادخار» (%s)' % hd)
# خانةُ «قيمتها اليوم» تحمل رقمَها بعد الإيداع — وإلّا قُرئ أنّه لم يصل
if (o.get('fieldAfter') or 'فارغ') == 'فارغ':
    bad.append('خانةُ «قيمتها اليوم» فارغةٌ بعد الإيداع — تُقرأ كأنّه لم يصل')
# والربحُ لا يتحرّك بالإيداع: مالٌ وضعتَه ليس ربحاً.
# أمّا نسبتُه فتنقص بحقّ — لأنّ مقامَها (ما ساهمتَ به) كبر.
def _amt(t):
    m2 = re.search(r'[+−-]\s*[\d,]+', t or '')
    return m2.group(0).replace(' ', '') if m2 else (t or '')


if _amt(o.get('gainBefore')) != _amt(o.get('gainAfter')):
    bad.append('مبلغُ الربح تغيّر بالإيداع (%s ← %s) — والمالُ الذي وضعتَه '
               'ليس ربحاً' % (o.get('gainBefore'), o.get('gainAfter')))
if not o.get('bars'):
    bad.append('الرسمُ الجامع بلا أعمدة')
# ولا يُقبل نجاحٌ فارغ: إن لم يُكتب في حقلٍ فالقياسُ لم يجرِ
if o.get('missed'):
    bad.append('%d حقلَ إيداعٍ لم يوجد — القياسُ لم يجرِ فلا يُعتدّ بنجاحه'
               % o['missed'])
if not o.get('put2'):
    bad.append('الإيداعُ الثاني لم يقع — فمقارنةُ الربح قبلَه وبعده لا تعني شيئاً')
print()
print('النتيجة: ' + ('الإيداعُ يصل بالفرق ولا يمسّ المربوط' if not bad
                     else ' · '.join(bad)))
raise SystemExit(0 if not bad else 1)
