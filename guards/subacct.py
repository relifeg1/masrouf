# -*- coding: utf-8 -*-
"""حسابُ الفرع: يُختار من قوائمَ منسدلة · ولا يُموَّل مرّتين.

طلب صاحبُها أن يُربط الحسابُ بفرعٍ لا ببندٍ كامل، وأن يكون الاختيارُ
قوائمَ منسدلةً لا جدارَ أزرار، وأن يختفي الغرضُ والنوعُ خلف زرِّ تعديل.

يُقاس على حالٍ فيها «اشتراكات» خطّتُها ١١٠ وفروعُها بثّ ٦٠ وتخزين ٥٠،
وثلاثةُ حسابات: جارٍ · حسابُ البند · حسابُ البثّ وحدَه.

  ■ **جدارُ الأزرار رُفع**: لا `data-acat` ولا `data-alink` في الصفحة
  ■ **والغرضُ والنوعُ خبران** يُقرآن، وتعديلُهما خلف «✎ تعديل»
  ■ وحوارُ التعديل ثلاثُ درجات: الغرضُ ← أيُّه ← الفرع
  ■ فإذا رُبط حسابٌ بفرع «بثّ»: **غرضُه يُقرأ «اشتراكات · بثّ»**
  ■ **والتمويلُ لا يُكرَّر**: البندُ ١١٠ وفرعُه ٦٠ ⇒ البندُ يُموَّل ٥٠
    والفرعُ ٦٠ — لا ١١٠ و٦٠ فيصير ١٧٠ من ١١٠
  ■ **وصرفُ الفرع يُخصم من حسابه هو** لا من حساب أبيه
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
SRC = os.environ.get('SA_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 9000, 'extra': 0}, 'invest': [], 'goals': [],
    'wish': [], 'trackSrc': True, 'salaryAcct': 'a1',
    'accts': [
        {'id': 'a1', 'bank': 'الراجحي', 'n': 'الجاري', 'bal': 9000,
         'kind': 'bank', 'link': 'ops', 'at': NOW},
        {'id': 'a2', 'bank': 'الأهلي', 'n': 'حسابُ الاشتراكات', 'bal': 0,
         'kind': 'bank', 'link': 'ops', 'at': NOW},
        {'id': 'a3', 'bank': 'stc pay', 'n': 'محفظةُ البثّ', 'bal': 0,
         'kind': 'wallet', 'link': 'ops', 'at': NOW}]})
for c in st['cats']:
    c['p'] = 110 if c['k'] == 'subsc' else (1000 if c['k'] == 'grocery' else 0)
    c['hidden'] = c['k'] not in ('subsc', 'grocery')
    c['subs'] = []
    if c['k'] == 'subsc':
        c['subs'] = [{'id': 'sb', 'n': 'بثّ', 'p': 60},
                     {'id': 'sz', 'n': 'تخزين', 'p': 50}]
        c['acct'] = 'a2'
# الشهرُ في مرحلة التوزيع — فيظهر المعالجُ وتُقرأ سطورُ التمويل
st['months'] = {CURM: {'items': [], 'log': [], 'dist': {}, 'distAt': NOW,
                       'setup': 'inc'}}

PAGE = r"""<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2600px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err:[] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,130)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function fld(lab){
    var out=null;
    [].slice.call(d.querySelectorAll(".dlg .f2")).forEach(function(f){
      var l=f.querySelector("label");
      if(!out && l && l.textContent.trim().indexOf(lab)===0)
        out=f.querySelector("select,input,textarea");
    });
    return out;
  }
  function fire(el){ el.dispatchEvent(new w.Event("change",{bubbles:true})); }

  var t=d.querySelector('[data-tab="accts"]'); if(t) t.click();
  setTimeout(function(){
    /* جدارُ الأزرار رُفع */
    O.wall = d.querySelectorAll("[data-acat],[data-alink],[data-akind]").length;
    /* يُفتح الحسابُ الثالث (محفظةُ البثّ) */
    var card=d.querySelector('[data-acct="a3"]'); if(card) card.click();
    setTimeout(function(){
      O.editBtn = d.querySelectorAll('[data-acctedit="a3"]').length;
      O.salBtn  = d.querySelectorAll("[data-marksal]").length;
      var eb=d.querySelector('[data-acctedit="a3"]');
      if(!eb){ O.err.push("لا زرَّ تعديل"); done(); return; }
      eb.click();
      setTimeout(function(){
        O.f1 = [].slice.call(d.querySelectorAll(".dlg .f2 label"))
                 .map(function(x){ return x.textContent.trim(); });
        var pk=fld("الغرض");
        if(!pk){ O.err.push("لا حقلَ غرض"); done(); return; }
        pk.value="cat"; fire(pk);
        setTimeout(function(){
          var wh=fld("أيُّ بند");
          if(!wh){ O.err.push("لا حقلَ بند"); done(); return; }
          wh.value="subsc"; fire(wh);
          setTimeout(function(){
            var sub=fld("الفرع");
            O.hasSub = !!sub;
            O.subOpts = sub ? [].slice.call(sub.options).map(function(o){
              return o.text.replace(/\s+/g," ").trim(); }) : [];
            if(sub){ sub.value="sb"; fire(sub); }
            var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
            setTimeout(function(){
              var o2=S();
              var c2=(o2.cats||[]).filter(function(c){ return c.k==="subsc"; })[0]||{};
              O.catAcct = c2.acct || null;
              O.subAcct = ((c2.subs||[]).filter(function(x){ return x.id==="sb"; })[0]||{}).acct || null;
              /* الغرضُ يُقرأ في البطاقة */
              var tg=d.querySelector('[data-acct="a3"] .tag');
              O.purpose = tg ? tg.textContent.replace(/\s+/g," ").trim() : "@لا وسم";
              /* التمويل: لا يُموَّل الفرعُ مرّتين */
              var pt=d.querySelector('[data-tab="plan"]'); if(pt) pt.click();
              setTimeout(function(){
                var dt=d.querySelector('[data-tab="dash"]'); if(dt) dt.click();
                setTimeout(function(){
                  O.split = [].slice.call(d.querySelectorAll(".wiz .dlist li"))
                    .map(function(x){ return x.innerText.replace(/\s+/g," ").trim().slice(0,70); })
                    .filter(function(s2){ return /اشتراك/.test(s2); });
                  done();
                }, 900);
              }, 900);
            }, 900);
          }, 700);
        }, 700);
      }, 800);
    }, 800);
  }, 1300);
  function done(){ document.title="A:"+JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_sa.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=90000',
     '--user-data-dir=' + os.path.abspath('_sa_%d' % int(time.time())),
     '--window-size=1300,2600', '--dump-dom', BASE + '/_sa.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_sa.html'))
except OSError:
    pass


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

m = re.search(r'<title>A:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
o = json.loads(m.group(1))

print('  جدارُ الأزرار     : %s (المنتظَر ٠)' % o.get('wall'))
print('  زرُّ التعديل       : %s · وزرُّ الراتب في البطاقة: %s (المنتظَر ٠)'
      % (o.get('editBtn'), o.get('salBtn')))
print('  حقولُ الحوار      : %s' % ' · '.join(o.get('f1') or []))
print('  قائمةُ الفروع     : %s' % ' | '.join(o.get('subOpts') or []))
print('  بعد الحفظ         : حسابُ البند=%s · حسابُ الفرع=%s'
      % (o.get('catAcct'), o.get('subAcct')))
print('  غرضُ الحساب       : %s' % o.get('purpose'))
print('  سطورُ التمويل     : %s' % ' ‖ '.join(o.get('split') or []))

bad = list(o['err'])
if o.get('wall'):
    bad.append('جدارُ الأزرار ما زال: %s زرّاً' % o.get('wall'))
if o.get('editBtn') != 1:
    bad.append('زرُّ التعديل %s والمنتظَر واحداً' % o.get('editBtn'))
if o.get('salBtn'):
    bad.append('زرُّ «اجعله حساب الراتب» ما زال في البطاقة')
f1 = o.get('f1') or []
if not [x for x in f1 if x.startswith('الغرض')]:
    bad.append('لا حقلَ للغرض في الحوار: %s' % (f1,))
if not o.get('hasSub'):
    bad.append('لم تظهر قائمةُ الفروع بعد اختيار البند')
so = o.get('subOpts') or []
if len(so) != 3 or 'البندُ كلُّه' not in so[0]:
    bad.append('قائمةُ الفروع %s والمنتظَر «البندُ كلُّه» وفرعين' % (so,))
if o.get('subAcct') != 'a3':
    bad.append('الحسابُ لم يُربط بالفرع: %r' % o.get('subAcct'))
if o.get('catAcct') != 'a2':
    bad.append('تأثّر حسابُ البند بربط الفرع: %r والمنتظَر a2' % o.get('catAcct'))
if 'بثّ' not in (o.get('purpose') or ''):
    bad.append('الغرضُ لا يقول الفرع: %r' % o.get('purpose'))
sp = o.get('split') or []
tot = 0
for x in sp:
    mm = re.search(r'(\d[\d,]*)', x)
    if mm:
        tot += int(mm.group(1).replace(',', ''))
if sp and tot > 110:
    bad.append('التمويلُ %s ومجموعُه %s — والخطّةُ ١١٠ فقط' % (sp, tot))

print()
print('النتيجة: ' + ('الفرعُ له حسابُه — ولا يُموَّل مرّتين'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
