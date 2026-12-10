# -*- coding: utf-8 -*-
"""جاهزيّةُ الشاشات: أيُرى كلُّ زرٍّ ويُضغط؟ وهل لكلّ شاشةٍ بابُ عملها؟

عيبٌ لا يلتقطه فحصُ سلوكٍ ولا فحصُ حواف: الزرُّ موجودٌ في الشيفرة، ويُقاس
موضعُه فيُقال صحيح — ثمّ يغطّيه شريطُ التنقّل فلا يراه صاحبُه ولا يبلغه
إصبعُه. وقع هذا في زرّ إضافة الأمنية: على الجوّال يُرى، وعلى الحاسوب
مدفونٌ تحت القائمة.

فيُقاس لكلّ شاشةٍ أمران:

■ الأزرارُ المغطّاة
  يُؤخذ لكلّ زرٍّ مركزُه، ويُسأل المتصفّح: من عندك في هذه النقطة؟ فإن
  أجاب بغير الزرّ ولا بشيءٍ منه فالزرُّ مدفون.

■ بابُ العمل
  لكلّ شاشةٍ فعلُها الأوّل — إضافةُ أمنيةٍ أو بندٍ أو هدفٍ أو حساب — فإن
  غاب مقبضُه فالشاشةُ ناقصة.

ويُقاس بحالتين: مملوءةٌ وفارغةٌ تماماً — فالفارغةُ حالُ صديقٍ يفتح
التطبيق أوّلَ مرّة.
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
SRC = os.environ.get('RD_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

# ── حالةٌ مملوءةٌ كحال مستعملٍ حقيقيّ ──
full = json.loads(json.dumps(blank))
full.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 12000, 'extra': 0},
    'goals': [{'id': 'g1', 'n': 'الطوارئ', 'e': '🛟', 'c': '#0F7355',
               'mode': 'fixed', 'target': 30000, 'mult': 1, 'saved': 4000,
               'm': 800, 'date': '', 'arch': False}],
    'invest': [{'id': 'v1', 'n': 'محفظة', 'e': '📈', 'm': 400, 'val': 12000}],
    'accts': [{'id': 'a1', 'n': 'الراجحي', 'bank': 'الراجحي', 'bal': 9000,
               'open': 8000, 'log': [], 'link': 'ops', 'kind': 'bank'}],
    'wish': [{'id': 'w1', 'n': 'سمّاعة', 'e': '🎧', 'price': 400, 'imp': 4,
              'bought': False, 'at': NOW - 3 * 86400000},
             {'id': 'w2', 'n': 'رحلة', 'e': '✈️', 'price': 9000, 'imp': 2,
              'bought': False, 'at': NOW - 40 * 86400000}],
})
for i, c in enumerate(full['cats']):
    c['p'] = [1500, 900, 400][i] if i < 3 else 0
    c['hidden'] = i >= 3
    c['at'] = NOW
full['cats'][1]['subs'] = [{'id': 'sx', 'n': 'نتفلكس', 'p': 40, 't': 'fix'}]
full['months'] = {CURM: {'items': [
    {'id': 'i1', 'c': full['cats'][0]['k'], 'a': 320, 't': 'إدخال سريع',
     'd': CURM + '-02', 'q': True},
    {'id': 'i2', 'c': full['cats'][1]['k'], 'a': 40, 't': 'نتفلكس',
     'd': CURM + '-03', 's': 'sx'}],
    'dist': {}, 'distAt': NOW, 'setup': True, 'log': []}}

empty = json.loads(json.dumps(blank))
empty.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW})

# لكلّ شاشةٍ: اسمُها · ومقبضُ فعلها الأوّل
NEED = {
    'dash':  ('اللوحة',     ''),
    'plan':  ('الخطة',      '[data-addcat],[data-newcat],[data-catnew]'),
    'wish':  ('أمنياتك',    '[data-addwish]'),
    'env':   ('الأظرف',     ''),
    'spend': ('المصروف',    '[data-quick],[data-addcat]'),
    'accts': ('الحسابات',   '[data-addacct],[data-newacct]'),
    'inv':   ('الاستثمار',  '[data-addinv],[data-newinv]'),
    'rep':   ('التقارير',   ''),
    'year':  ('السنة',      ''),
}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var NEED = %NEED%, OUT = [], done = false;
var fr = document.createElement("iframe");
fr.style.cssText="width:%W%px;height:%H%px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
var once=false;
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, w=fr.contentWindow, keys=Object.keys(NEED), i=0;
  function covered(){
    var out=[];
    [].slice.call(d.querySelectorAll("#root button, #root a, .wfab, .nav button"))
      .forEach(function(e){
        var b0=e.getBoundingClientRect();
        if(b0.width<6 || b0.height<6) return;
        /* ما يُمرَّر إليه يُرى — فيُمرَّر أوّلاً. والثابتُ لا يتحرّك،
           فإن بقي مغطّىً بعد التمرير فهو مدفونٌ حقّاً. */
        try{ e.scrollIntoView({ block: "center" }); }catch(err){}
        var b=e.getBoundingClientRect();
        if(b.width<6 || b.height<6) return;
        if(b.bottom<0 || b.top>w.innerHeight || b.right<0 || b.left>w.innerWidth) return;
        var x=Math.round(b.left+b.width/2), y=Math.round(b.top+b.height/2);
        var hit=d.elementFromPoint(x, y);
        if(!hit) return;
        if(hit === e || e.contains(hit) || hit.contains(e)) return;
        var lbl="";
        for(var j=0;j<e.attributes.length;j++){ var a=e.attributes[j];
          if(a.name.indexOf("data-")===0){ lbl=a.name.slice(5)+"="+a.value; break; } }
        if(!lbl) lbl=(e.textContent||"").trim().slice(0,12);
        out.push(lbl+" ← "+((hit.className||hit.tagName)+"").toString().slice(0,18));
      });
    return out;
  }
  (function step(){
    if(i>=keys.length){ done=true; document.title="R:"+JSON.stringify(OUT); return; }
    var t=keys[i++];
    /* أوّلُ زيارةٍ يستلم فيها عاملُ الخدمة الصفحةَ فيُعيد تحميلها
       (controllerchange) فيبقى المستندُ القديم بلا مقابض. يُقرأ
       الجديدُ في كلّ خطوة لا مرّةً عند التحميل. */
    d=fr.contentDocument; w=fr.contentWindow;
    var b=d.querySelector('[data-tab="'+t+'"]');
    if(b) b.click();
    setTimeout(function(){
      var root=d.getElementById("root");
      var sec=[].slice.call(d.querySelectorAll("#root .sec h2"))
                .map(function(e){ return e.textContent.trim(); });
      var need=NEED[t][1];
      var act = need ? need.split(",").some(function(s){ return !!d.querySelector(s); }) : true;
      /* الشريطُ الميّت: كم من عرض الصفحة تشغله بطاقاتُها */
      var band = 100, wr = d.querySelector("#root > .wrap");
      if(wr && w.innerWidth >= 1180){
        var wb = wr.getBoundingClientRect(), lo = 1e9, hi = -1e9;
        [].slice.call(wr.querySelectorAll(".card, .kpis, .qtab, .colwrap"))
          .forEach(function(e){
            var b = e.getBoundingClientRect();
            if(b.width < 40 || b.height < 8) return;
            if(b.left < lo) lo = b.left;
            if(b.right > hi) hi = b.right;
          });
        if(hi > lo && wb.width > 0) band = Math.round((hi - lo) / wb.width * 100);
      }
      OUT.push({ t: t, n: NEED[t][0], band: band,
                 alive: !!(root && root.children.length),
                 sec: sec.slice(0, 8),
                 btns: d.querySelectorAll("#root button").length,
                 act: act, cov: covered() });
      step();
    }, 900);   /* كان ٤٢٠: تحت حِمل الحرّاس مجتمعين لم تكتمل الشاشةُ فيُحكم عليها ناقصة */
  })();
};
</script></body>"""


def run(state, w, h, tag):
    io.open(os.path.join(ROOT, '_rd.html'), 'w', encoding='utf-8').write(
        PAGE.replace('%KEY%', json.dumps(KEY))
            .replace('%SEED%', json.dumps(json.dumps(state, ensure_ascii=False)))
            .replace('%NEED%', json.dumps(NEED, ensure_ascii=False))
            .replace('%SRC%', SRC).replace('%W%', str(w)).replace('%H%', str(h)))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox',
         '--virtual-time-budget=70000',
         '--user-data-dir=' + os.path.abspath('_rd_%d' % int(time.time() * 1000)),
         '--window-size=%d,%d' % (w + 60, h), '--dump-dom', BASE + '/_rd.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'<title>R:(.*?)</title>', r.stdout, re.S)
    if not m:
        print('  %s → لا نتيجة' % tag)
        return [{'t': '?', 'n': tag, 'alive': False, 'sec': [], 'btns': 0,
                 'act': False, 'cov': ['لا نتيجة']}]
    return json.loads(m.group(1))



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
for state, w, h, tag in ((full, 1280, 900, 'مملوءة · حاسوب'),
                         (full, 420, 850, 'مملوءة · جوّال'),
                         (empty, 1280, 900, 'فارغة · حاسوب')):
    print('  ── %s ──' % tag)
    for o in run(state, w, h, tag):
        mark = []
        if not o['alive']:
            mark.append('فرغت')
            bad.append(tag + ' · ' + o['n'] + ': الشاشة فرغت')
        if not o['act']:
            mark.append('لا بابَ للعمل')
            bad.append(tag + ' · ' + o['n'] + ': مقبضُ الفعل الأوّل مفقود')
        if o.get('band', 100) < 70:
            mark.append('شريطٌ ميّت %d٪' % o['band'])
            bad.append(tag + ' · ' + o['n'] + ': البطاقاتُ تشغل %d٪ من العرض فقط'
                       % o['band'])
        for c in o['cov']:
            mark.append('مغطّى: ' + c)
            bad.append(tag + ' · ' + o['n'] + ': زرٌّ مغطّى — ' + c)
        print('     %-10s أزرار=%-3d عرض=%-4s %s%s' % (
            o['n'], o['btns'], str(o.get('band', '-')) + '٪',
            ' · '.join(o['sec'][:3]),
            ('   ⟵ ' + ' | '.join(mark)) if mark else ''))
try:
    os.remove(os.path.join(ROOT, '_rd.html'))
except OSError:
    pass
print()
print('النتيجة: ' + ('الشاشاتُ جاهزة' if not bad
                     else ('%d ملحوظة' % len(bad))))
for b in bad[:12]:
    print('   ✗ ' + b)
raise SystemExit(0 if not bad else 1)
