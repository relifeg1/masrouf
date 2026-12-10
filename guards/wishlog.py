# -*- coding: utf-8 -*-
"""«مصدرُ المبلغ» يتبع البند · والأمنيةُ تُعرَف في السجلّين.

يُقاس على حالٍ فيها أمنيةٌ ثمنُها ٨٠٠، وفي الشهر خمسُ عمليّات: ثلاثٌ في
«شخصي» — إحداها ٨٠٠ — واثنتان في «بقالة». وأمنيةٌ أخرى اشتُريت قديماً
**بلا وسمٍ في عمليّتها** (كبيانات من سبقهم):

  ■ بلا بندٍ: **لا حقلَ للمصدر أصلاً** — القائمةُ تضيق تحت اختيارك
  ■ فإذا اختير «شخصي»: **ثلاثةُ خيارات** لا خمسة، **الأحدثُ أوّلاً**
  ■ **والإدخالُ السريع ليس منها** — وهو أحدثُها جميعاً: بقيّةُ مجموع
    البند لا عمليّةٌ بعينها، ومعرّفُه يزول كلّما بُدِّل الإجمالي
  ■ وإذا بُدّل إلى «بقالة»: **اثنان** — واقتراحُ الثمن يسقط معه.
    ثمّ يُرجَع إلى «شخصي» فيعود الاقتراحُ: القائمةُ والاقتراحُ يُشتقّان
    من البند كلَّ مرّة، لا يُحمَل عنه ما لا يخصّه
  ■ وسطرُ الشراء في سجلّ المصروف **موسومٌ ذهبيّاً** باسم الأمنية
  ■ **والقديمةُ توسَم كذلك** — تُعرف من عمليّتها لا من وسمٍ لم يُكتب
  ■ وفي «أمنياتك» سجلٌّ بأبوابه ورؤوسِ أيّامه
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
SRC = os.environ.get('WL_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
D = 86400000

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 9000, 'extra': 0}, 'accts': [], 'invest': [],
    'goals': [], 'year': CURM[:4],
    'wish': [
        {'id': 'w1', 'n': 'سمّاعة', 'e': '🎧', 'price': 800, 'bought': False,
         'at': NOW - 30 * D},
        # اشتُريت قبل الوسم: عمليّتُها لا تحمل `wish` — وتُعرف منها
        {'id': 'w0', 'n': 'ساعة', 'e': '⌚', 'price': 300, 'bought': True,
         'bm': CURM, 'paid': 300, 'itm': 'k5', 'at': NOW - 90 * D,
         'bat': NOW - 3 * D, 'use': 4, 'useAt': NOW - 1 * D}]})
for c in st['cats']:
    c['p'] = 2000 if c['k'] == 'grocery' else (900 if c['k'] == 'personal' else 0)
    c['hidden'] = c['k'] not in ('grocery', 'personal')
st['months'] = {CURM: {'items': [
    {'id': 'k1', 'c': 'grocery', 'a': 400, 't': '', 'd': CURM + '-02',
     'at': NOW - 500000},
    {'id': 'k2', 'c': 'personal', 'a': 800, 't': 'سمّاعة من المعرض',
     'd': CURM + '-04', 'at': NOW - 400000},
    {'id': 'k3', 'c': 'personal', 'a': 120, 't': 'حلاقة', 'd': CURM + '-05',
     'at': NOW - 100000},
    {'id': 'k4', 'c': 'grocery', 'a': 60, 't': 'خبز', 'd': CURM + '-06',
     'at': NOW - 300000},
    {'id': 'k5', 'c': 'personal', 'a': 300, 't': 'ساعة', 'd': CURM + '-01',
     'at': NOW - 3 * D},
    # إدخالٌ سريع: بقيّةُ مجموع البند لا عمليّةٌ بعينها — لا يُعرض للربط
    {'id': 'kq', 'c': 'personal', 'a': 200, 't': 'إدخال سريع', 'q': True,
     'd': CURM + '-01', 'at': NOW - 50000}],
    'dist': {}, 'distAt': NOW, 'setup': True, 'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:2800px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={ err: [] };
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,120)); };
  function fld(lab){
    var out=null;
    [].slice.call(d.querySelectorAll(".dlg .f2")).forEach(function(f){
      var l=f.querySelector("label");
      if(!out && l && l.textContent.indexOf(lab)>=0)
        out=f.querySelector("select,input,textarea");
    });
    return out;
  }
  function opts(el){
    return el ? [].slice.call(el.options).map(function(o){
      return String(o.value); }) : null;
  }
  function fire(el){ el.dispatchEvent(new w.Event("change",{bubbles:true})); }

  var t=d.querySelector('[data-tab="wish"]'); if(t) t.click();
  setTimeout(function(){
    /* ● سجلُّ الأمنيات — قبل أيِّ شراء */
    O.wlogFils = [].slice.call(d.querySelectorAll("[data-wlogfil]")).map(function(x){
      return x.innerText.replace(/\\s+/g," ").trim(); });
    O.wlogRows = [].slice.call(d.querySelectorAll(".sec"))
      .filter(function(s2){ return /سجلُّ أمنياتك/.test(s2.textContent); }).length;
    var s0=d.querySelector('[data-wsel="w1"]'); if(s0) s0.click();
    setTimeout(function(){
      var b=d.querySelector('[data-wbuy="w1"]');
      if(!b){ O.err.push("لا زرَّ شراء"); done(); return; }
      b.click();
      setTimeout(function(){
        /* ١ · بلا بندٍ: لا حقلَ للمصدر */
        O.srcNoCat = !!fld("مصدرُ المبلغ");
        var cat=fld("البند");
        if(!cat){ O.err.push("لا حقلَ للبند"); done(); return; }
        cat.value="personal"; fire(cat);
        setTimeout(function(){
          var src=fld("مصدرُ المبلغ");
          O.persOpts = opts(src);
          O.persSel  = src ? String(src.value) : null;
          var cat2=fld("البند");
          cat2.value="grocery"; fire(cat2);
          setTimeout(function(){
            var src2=fld("مصدرُ المبلغ");
            O.groOpts = opts(src2);
            O.groSel  = src2 ? String(src2.value) : null;
            /* ٢ · يُرجَع إلى «شخصي» ويُحفظ على المقترَح */
            var cat3=fld("البند"); cat3.value="personal"; fire(cat3);
            setTimeout(function(){
              var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
              setTimeout(function(){
                /* ٣ · سجلُّ المصروف: السطران موسومان */
                var sp=d.querySelector('[data-tab="spend"]'); if(sp) sp.click();
                setTimeout(function(){
                  O.gold = [].slice.call(d.querySelectorAll(".lgr.itr.wsh"))
                    .map(function(r){
                      var tg=r.querySelector(".wshtag");
                      return r.getAttribute("data-edit") + "|"
                        + (tg ? tg.textContent.replace(/\\s+/g," ").trim() : "@لا وسم");
                    });
                  O.plain = [].slice.call(d.querySelectorAll(".lgr.itr:not(.wsh)")).length;
                  var t2=d.querySelector('[data-tab="wish"]'); if(t2) t2.click();
                  setTimeout(function(){
                    var fa=null;
                    [].slice.call(d.querySelectorAll("[data-wfil]")).forEach(function(x){
                      if(x.getAttribute("data-wfil")==="all") fa=x; });
                    if(fa) fa.click();
                    setTimeout(function(){
                      O.wlogFils2 = [].slice.call(d.querySelectorAll("[data-wlogfil]"))
                        .map(function(x){ return x.innerText.replace(/\\s+/g," ").trim(); });
                      O.wlogDays = d.querySelectorAll(".sec ~ .card .subh .mn").length;
                      var buy=null;
                      [].slice.call(d.querySelectorAll("[data-wlogfil]")).forEach(function(x){
                        if(x.getAttribute("data-wlogfil")==="buy") buy=x; });
                      if(!buy){ O.err.push("لا بابَ شراءٍ في سجلّ الأمنيات"); done(); return; }
                      buy.click();
                      setTimeout(function(){
                        O.buyRows = [].slice.call(d.querySelectorAll(".row.lgr.wsh"))
                          .map(function(r){ return r.innerText.replace(/\\s+/g," ").trim().slice(0,90); });
                        done();
                      }, 800);
                    }, 800);
                  }, 900);
                }, 1000);
              }, 1000);
            }, 700);
          }, 700);
        }, 700);
      }, 900);
    }, 800);
  }, 1300);
  function done(){ document.title="L:"+JSON.stringify(O); }
};
</script></body>"""

io.open(os.path.join(ROOT, '_wl.html'), 'w', encoding='utf-8').write(
    PAGE.replace('%KEY%', json.dumps(KEY))
        .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
        .replace('%SRC%', SRC))
r = subprocess.run(
    [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
     '--user-data-dir=' + os.path.abspath('_wl_%d' % int(time.time())),
     '--window-size=1300,2800', '--dump-dom', BASE + '/_wl.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace')
try:
    os.remove(os.path.join(ROOT, '_wl.html'))
except OSError:
    pass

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

m = re.search(r'<title>L:(.*?)</title>', r.stdout, re.S)
if not m:
    raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
o = json.loads(m.group(1))

print('  بلا بند · حقلُ المصدر : %s' % o.get('srcNoCat'))
print('  «شخصي»  : %s ← المقترَح %r' % (o.get('persOpts'), o.get('persSel')))
print('  «بقالة» : %s ← المقترَح %r' % (o.get('groOpts'), o.get('groSel')))
print('  الموسومُ ذهبيّاً      : %s' % ' · '.join(o.get('gold') or []))
print('  وغيرُ الموسوم        : %s سطراً' % o.get('plain'))
print('  أبوابُ سجلّ الأمنيات : %s' % ' · '.join(o.get('wlogFils2') or []))
print('  سطرُ الشراء فيه      : %s' % ' ‖ '.join(o.get('buyRows') or []))

bad = list(o['err'])
if o.get('srcNoCat'):
    bad.append('حقلُ المصدر ظهر بلا بند — والقائمةُ تضيق تحت اختيارك')
# kq إدخالٌ سريعٌ وهو أحدثُها — فغيابُه دليلُ الاستثناء لا الترتيب
if o.get('persOpts') != ['', 'k3', 'k2', 'k5']:
    bad.append('عمليّاتُ «شخصي» %s والمنتظَر [«جديدة», k3, k2, k5] — '
               'بندُها وحدَه، الأحدثُ أوّلاً، بلا إدخالٍ سريع'
               % (o.get('persOpts'),))
if o.get('persSel') != 'k2':
    bad.append('لم تُقترح عمليّةُ الثمن في «شخصي» (%r)' % o.get('persSel'))
# k4 أحدثُ من k1 — والأحدثُ أوّلاً
if o.get('groOpts') != ['', 'k4', 'k1']:
    bad.append('عمليّاتُ «بقالة» %s والمنتظَر [«جديدة», k4, k1]' % (o.get('groOpts'),))
if o.get('groSel'):
    bad.append('اقتراحُ الثمن لم يسقط عند تبديل البند (%r)' % o.get('groSel'))
gold = o.get('gold') or []
ids = sorted([g.split('|')[0] for g in gold])
if ids != ['k2', 'k5']:
    bad.append('الموسومُ ذهبيّاً %s والمنتظَر k2 (الجديدة) وk5 (القديمة بلا وسم)'
               % (ids,))
if not [g for g in gold if 'سمّاعة' in g] or not [g for g in gold if 'ساعة' in g]:
    bad.append('الوسمُ لا يحمل اسمَ الأمنية: %s' % (gold,))
# غيرُ الموسوم: k1 · k3 · k4 (والإدخالُ السريع لا يُعرض في السجلّ أصلاً)
if o.get('plain') != 3:
    bad.append('غيرُ الموسوم %s والمنتظَر ٣' % o.get('plain'))
fl = o.get('wlogFils2') or []
if len(fl) < 3:
    bad.append('أبوابُ سجلّ الأمنيات %s — والمنتظَر الكلّ وأُضيفت واشتُريت' % (fl,))
if not o.get('buyRows'):
    bad.append('بابُ «اشتُريت» في سجلّ الأمنيات فارغ')
elif not [x for x in o['buyRows'] if 'تحت' in x]:
    bad.append('سطرُ الشراء لا يقول تحت أيِّ بند: %s' % (o['buyRows'],))

print()
print('النتيجة: ' + ('القائمةُ تضيق تحت بندك · والأمنيةُ تُعرَف'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
