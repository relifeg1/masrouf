# -*- coding: utf-8 -*-
"""شاشةُ التحليل: تقيسك على نفسك · وتأمر برقمٍ يُنفَّذ.

تُبذَر ستّةُ أشهرٍ مصنوعةٌ بحيث يكون لكلِّ حكمٍ شاهدُه:

  ■ **بقالة**: خطّتُها ١٠٠٠ وصرفُها ١٣٠٠±، وهذا الشهرُ ١٣٥٠
    ⇒ **متجاوزة** · والأمرُ: **ارفع خطّتَها** إلى نحو متوسّطها
  ■ **صدقات**: خطّتُها ٦٠٠ وصرفُها ٥٠ لا غير
    ⇒ والأمرُ: **اخفض خطّتَها** — مالٌ محبوسٌ بلا صرف
  ■ **مطاعم**: معدّلُها ٣٠٠ وهذا الشهرُ ٩٠٠ ⇒ **شاذّ**، وهي **المشكلة**
  ■ **بنزين**: ثابتةٌ داخلَ خطّتها ⇒ **طبيعيّ**
  ■ **صحة**: أصفارٌ ستّةَ أشهرٍ ثمّ ١٢٠ ⇒ **شاذّة** («لم تصرف فيه شيئاً
    في ٦ أشهر») — لا «داخلَ معدّلك صفر». **ولا يُؤمَر بخفضها إلى صفر**
    وهو يصرف فيها اليوم

ثمّ يُقاس:

  ■ التبويبان [تحليل] [عرض] · ومدًى سنويٌّ تقويميّ
  ■ **«نفّذه» يكتب الرقم فعلاً** في خطّة الشهر — لا يقولها ويسكت
  ■ **و«لا شأنَ لي به» يُسكت البند** فيخرج من الأوامر
  ■ **وحكمُ الراتب فوق البنود**: «يكفيك» ورقمُ ما يفضل، وطبقاتُ خطّته
    في شريطٍ، وكم من كلِّ مئةٍ مرهونٌ قبل أن يبدأ شهرُه

وبذرةٌ ثانيةٌ راتبُها ٢٥٠٠ والصرفُ نفسُه — لتُقاس الضفّةُ الأخرى:
**«تصرف أكثرَ ممّا يدخل»**. فحكمٌ لا يعرف إلّا ضفّةً واحدةً ليس حكماً.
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
SRC = os.environ.get('AN_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')


def shift(mk, by):
    y, m = int(mk[:4]), int(mk[5:]) + by
    while m < 1:
        m += 12
        y -= 1
    while m > 12:
        m -= 12
        y += 1
    return '%04d-%02d' % (y, m)


PLAN = {'grocery': 1000, 'charity': 600, 'food': 400, 'fuel': 500, 'health': 300}
st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW,
           'planFrom': shift(CURM, -6), 'income': {'salary': 9000, 'extra': 0},
           'accts': [], 'invest': [], 'goals': [], 'wish': [], 'mute': {}})
for c in st['cats']:
    c['p'] = PLAN.get(c['k'], 0)
    c['hidden'] = c['k'] not in PLAN
    c['subs'] = []

# ستّةُ أشهرٍ ماضيةٍ + الجاري
GRO = [1280, 1320, 1290, 1350, 1300, 1310]
FOOD = [300, 290, 310, 300, 305, 295]
FUEL = [460, 470, 450, 465, 455, 460]
months = {}
for i in range(6):
    mk = shift(CURM, -(6 - i))
    its = [
        {'id': '%s-g' % mk, 'c': 'grocery', 'a': GRO[i], 'q': True,
         't': 'إدخال سريع', 'd': mk + '-01', 'at': NOW},
        {'id': '%s-c' % mk, 'c': 'charity', 'a': 50, 'q': True,
         't': 'إدخال سريع', 'd': mk + '-01', 'at': NOW},
        {'id': '%s-f' % mk, 'c': 'food', 'a': FOOD[i], 'q': True,
         't': 'إدخال سريع', 'd': mk + '-01', 'at': NOW},
        {'id': '%s-u' % mk, 'c': 'fuel', 'a': FUEL[i], 'q': True,
         't': 'إدخال سريع', 'd': mk + '-01', 'at': NOW}]
    months[mk] = {'items': its, 'log': [], 'dist': {}, 'distAt': NOW,
                  'setup': True, 'inc': {'salary': 9000, 'extra': 0}}
# الشهرُ الجاري: بقالةٌ متجاوزة · مطاعمُ شاذّة · بنزينُ طبيعيّ · صحّةٌ فتيّة
months[CURM] = {'items': [
    {'id': 'now-g', 'c': 'grocery', 'a': 1350, 'q': True, 't': 'إدخال سريع',
     'd': CURM + '-01', 'at': NOW},
    {'id': 'now-f', 'c': 'food', 'a': 900, 'q': True, 't': 'إدخال سريع',
     'd': CURM + '-01', 'at': NOW},
    {'id': 'now-u', 'c': 'fuel', 'a': 460, 'q': True, 't': 'إدخال سريع',
     'd': CURM + '-01', 'at': NOW},
    {'id': 'now-c', 'c': 'charity', 'a': 50, 'q': True, 't': 'إدخال سريع',
     'd': CURM + '-01', 'at': NOW},
    {'id': 'now-h', 'c': 'health', 'a': 120, 'q': True, 't': 'إدخال سريع',
     'd': CURM + '-01', 'at': NOW}],
    'log': [], 'dist': {}, 'distAt': NOW, 'setup': True,
    'inc': {'salary': 9000, 'extra': 0}}
st['months'] = months

PAGE = r"""<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:1280px;height:3000px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, O={err:[]};
  w.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,130)); };
  function S(){ var o={}; try{ o=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){} return o; }
  function txt(sel){
    var e=d.querySelector(sel);
    return e ? e.innerText.replace(/\s+/g," ").trim() : "";
  }
  var t=d.querySelector('[data-tab="rep"]'); if(t) t.click();
  setTimeout(function(){
    O.tabs = [].slice.call(d.querySelectorAll("[data-reptab]")).map(function(x){
      return x.innerText.replace(/\s+/g," ").trim(); });
    O.year = !!d.querySelector('[data-repn="y"]');
    /* بطاقتان: حكمُ الراتب أوّلاً ثمّ بندُ المشكلة (`sub2`) */
    O.sal  = txt(".anhead:not(.sub2)");
    O.segs = [].slice.call(d.querySelectorAll(".sallg span")).map(function(x){
      return x.className + "=" + x.innerText.replace(/\s+/g," ").trim(); });
    O.bar  = [].slice.call(d.querySelectorAll(".salbar i")).map(function(x){
      return x.className; });
    O.head = txt(".anhead.sub2");
    /* الأوامر */
    O.orders = [].slice.call(d.querySelectorAll("[data-anfix]")).map(function(x){
      var r=x.closest(".row");
      return x.getAttribute("data-anfix") + " :: "
           + (r ? r.innerText.replace(/\s+/g," ").trim().slice(0,80) : "");
    });
    /* أحكامُ البنود */
    O.verd = [].slice.call(d.querySelectorAll(".row .nm")).map(function(x){
      return x.textContent.replace(/\s+/g," ").trim(); })
      .filter(function(s2){ return /بقالة|صدقات|مطاعم|بنزين|صحة/.test(s2); });
    /* ينفَّذ أمرُ البقالة */
    var fx=null;
    [].slice.call(d.querySelectorAll("[data-anfix]")).forEach(function(x){
      if(!fx && x.getAttribute("data-anfix").indexOf("grocery|")===0) fx=x; });
    O.hasGro = !!fx;
    if(!fx){ done(); return; }
    O.groTo = fx.getAttribute("data-anfix").split("|")[1];
    fx.click();
    setTimeout(function(){
      var ok=d.querySelector("[data-dok]"); if(ok) ok.click();
      setTimeout(function(){
        var m2=(S().months||{})["%CURM%"]||{};
        O.groPlan = (m2.plan||{})["grocery"];
        /* ثمّ يُسكت بندُ المشكلة */
        var mu=d.querySelector("[data-anmute]");
        O.hasMute = !!mu;
        if(!mu){ done(); return; }
        O.muted = mu.getAttribute("data-anmute");
        mu.click();
        setTimeout(function(){
          O.mute = S().mute || {};
          O.head2 = txt(".anhead.sub2");
          /* والتبويبُ الآخر يعرض ما كان */
          var sh=d.querySelector('[data-reptab="show"]'); if(sh) sh.click();
          setTimeout(function(){
            O.showSecs = [].slice.call(d.querySelectorAll(".sec h2")).map(function(x){
              return x.textContent.trim(); }).slice(0, 4);
            done();
          }, 900);
        }, 900);
      }, 900);
    }, 900);
  }, 1400);
  function done(){ document.title="N:"+JSON.stringify(O); }
};
</script></body>"""

def drive(page, seed, tag):
    """يُشغَّل المتصفّحُ على بذرةٍ واحدة، ويُقرأ عنوانُ الصفحة."""
    f = os.path.join(ROOT, '_an%s.html' % tag)
    io.open(f, 'w', encoding='utf-8').write(
        page.replace('%KEY%', json.dumps(KEY))
            .replace('%SEED%', json.dumps(json.dumps(seed, ensure_ascii=False)))
            .replace('%CURM%', CURM)
            .replace('%SRC%', SRC))
    rr = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox',
         '--virtual-time-budget=90000',
         '--user-data-dir=' + os.path.abspath('_an_%d%s' % (int(time.time()), tag)),
         '--window-size=1300,3000', '--dump-dom', BASE + '/_an%s.html' % tag],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    try:
        os.remove(f)
    except OSError:
        pass
    mm = re.search(r'<title>N:(.*?)</title>', rr.stdout, re.S)
    if not mm:
        raise SystemExit('لا عنوان (%s) :: %s' % (tag, rr.stdout[-220:]))
    return json.loads(mm.group(1))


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


o = drive(PAGE, st, '1')

# ── بذرةٌ ثانيةٌ: راتبٌ لا يكفي — لتُقاس ضفّةُ الحكم الأخرى ──
# الدخلُ ٢٠٠٠ والصرفُ ٢١١٠ ⇒ عجزٌ في كلِّ شهر. وتُصفَّر الخطط عمداً
# كيلا يسبق حكمُ «خطّتُك أكبرُ من دخلك» حكمَ العجز — فالتُقَط السلوكُ
# لا البنية. ولا يُقرأ منها إلّا بطاقةُ الراتب.
lean = json.loads(json.dumps(st))
lean['income'] = {'salary': 2000, 'extra': 0}
for c in lean['cats']:
    c['p'] = 0
for mk in lean['months']:
    lean['months'][mk]['inc'] = {'salary': 2000, 'extra': 0}
LEAN = re.sub(r'  var t=d\.querySelector.*?\n  \}, 1400\);',
              """  var t=d.querySelector('[data-tab="rep"]'); if(t) t.click();
  setTimeout(function(){
    O.sal = txt(".anhead:not(.sub2)");
    done();
  }, 1400);""", PAGE, flags=re.S)
o2 = drive(LEAN, lean, '2')
_sweep()

print('  التبويبان      : %s · ومدى السنة: %s'
      % (' | '.join(o.get('tabs') or []), o.get('year')))
print('  حكمُ الراتب     : %s' % (o.get('sal') or '—')[:170])
print('  طبقاتُه        : %s' % ' | '.join(o.get('segs') or []))
print('  وحين لا يكفي   : %s' % (o2.get('sal') or '—')[:150])
print('  الحكمُ الأعلى   : %s' % (o.get('head') or '—')[:150])
print('  الأوامر        :')
for x in (o.get('orders') or []):
    print('     %s' % x)
print('  أحكامُ البنود   :')
for x in (o.get('verd') or []):
    print('     %s' % x)
print('  نُفّذ أمرُ البقالة: إلى %s ⇒ الخطّةُ صارت %s'
      % (o.get('groTo'), o.get('groPlan')))
print('  الإسكات        : %s ⇒ %s · والحكمُ بعده: %s'
      % (o.get('muted'), json.dumps(o.get('mute'), ensure_ascii=False),
         (o.get('head2') or '—')[:70]))
print('  تبويبُ العرض    : %s' % ' · '.join(o.get('showSecs') or []))

bad = list(o['err']) + list(o2.get('err') or [])
sal = o.get('sal') or ''
if 'راتبُك يكفيك' not in sal:
    bad.append('لا حكمَ على الراتب: %r' % sal[:90])
if '6,876' not in sal:
    bad.append('حكمُ الراتب بلا رقمِ ما يفضل: %r' % sal[:110])
if 'من كلِّ مئة' not in sal:
    bad.append('لا يُقال كم مرهونٌ من الدخل: %r' % sal[:110])
seg = ' | '.join(o.get('segs') or [])
for want in ('التزام', 'احتياج', 'خارجَ الخطّة'):   # الطبقةُ صارت التصنيف (٣٠ أكتوبر ٢٠٢٦)
    if want not in seg:
        bad.append('طبقةٌ غائبةٌ من شريط الراتب: %s ⇐ %s' % (want, seg))
if len(o.get('bar') or []) < 3:
    bad.append('شريطُ الراتب %s قطعةً والمنتظَر ثلاثاً فأكثر' % len(o.get('bar') or []))
sal2 = o2.get('sal') or ''
if 'تصرف أكثرَ ممّا يدخل' not in sal2:
    bad.append('العجزُ لا يُقال حين يقع: %r' % sal2[:110])
if len(o.get('tabs') or []) != 2:
    bad.append('التبويبان %s والمنتظَر اثنين' % (o.get('tabs'),))
if not o.get('year'):
    bad.append('لا مدًى سنويّ')
hd = o.get('head') or ''
if 'مطاعم' not in hd:
    bad.append('الحكمُ الأعلى لا يسمّي المشكلة (مطاعم): %r' % hd[:90])
if 'زيادةٌ' not in hd:
    bad.append('الحكمُ الأعلى بلا نسبة: %r' % hd[:90])
orders = o.get('orders') or []
if not [x for x in orders if x.startswith('grocery|')]:
    bad.append('لا أمرَ برفع خطّة البقالة: %s' % (orders,))
if not [x for x in orders if x.startswith('charity|')]:
    bad.append('لا أمرَ بخفض خطّة الصدقات: %s' % (orders,))
# ولا يُؤمَر بخفضِ «صحة» إلى صفرٍ وهو يصرف فيها اليوم
bad += ['أمرٌ بخفضٍ يخالف صرفَ الشهر: %s' % x
        for x in orders if x.startswith('health|0')]
V = o.get('verd') or []


def vof(name):
    for x in V:
        if name in x:
            return x
    return ''


if 'متجاوز' not in vof('بقالة'):
    bad.append('حكمُ البقالة %r والمنتظَر «متجاوز»' % vof('بقالة'))
# ٩٠٠ فوق خطّةِ ٤٠٠ ⇒ «متجاوز» وهو الحكمُ الأقوى والأقطع، لا «شاذّ»
if 'متجاوز' not in vof('مطاعم'):
    bad.append('حكمُ المطاعم %r والمنتظَر «متجاوز»' % vof('مطاعم'))
if 'طبيعيّ' not in vof('بنزين'):
    bad.append('حكمُ البنزين %r والمنتظَر «طبيعيّ»' % vof('بنزين'))
# «صحة» لها ستّةُ أشهرٍ أصفار ثمّ صُرف فيها — فهي «شاذّة» لا «طبيعيّة»،
# و«داخلَ معدّلك (٠)» حكمٌ يُضحك
if 'شاذّ' not in vof('صحة'):
    bad.append('حكمُ الصحة %r والمنتظَر «شاذّ» — لا «داخلَ معدّلك صفر»'
               % vof('صحة'))
if str(o.get('groPlan')) != str(o.get('groTo')):
    bad.append('«نفّذه» لم يكتب الرقم: الخطّةُ %s والمنتظَر %s'
               % (o.get('groPlan'), o.get('groTo')))
if not (o.get('mute') or {}).get(o.get('muted')):
    bad.append('الإسكاتُ لم يُكتب: %s' % (o.get('mute'),))
if 'مسار الريال' not in ' '.join(o.get('showSecs') or []):
    bad.append('تبويبُ العرض لا يُري التقاريرَ القديمة: %s' % (o.get('showSecs'),))

print()
print('النتيجة: ' + ('يقيسك على نفسك · ويأمر برقمٍ يُنفَّذ'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
