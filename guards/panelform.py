# -*- coding: utf-8 -*-
"""لوحُ المحفظة: الأزرارُ في صفِّها، والمفتوحُ تحتها بعرضِ اللوح.

بُني صفُّ المقابض بـ`flex` فانقلب ما يفتحه كلُّ زرٍّ **عنصراً في
الصفّ**: انضغط جدولُ السجلّ وقائمةُ الحركات في عمودٍ ضيّقٍ بين
الأزرار — ورآه صاحبُه قبل أن يراه حارس. فهذا حارسُه.

يُقاس على شاشةٍ عريضة (١٢٤٠) وعلى ضيّقة (٣٩٠):

  ■ ما يفتحه زرٌّ **ليس** ابناً لـ`.itogs`
  ■ ولوحُ السجلّ والحركات بعرضِ اللوح — لا أقلَّ من ٩٠٪ منه
  ■ وعلى السعة لا يُمطُّ الزرُّ: أربعتُها لا تملأ الصفَّ
  ■ وعلى الضيق يملأ ما لفَّ منها سطرَه — فلا يتدلّى واحدٌ نصفَ سطر
  ■ ولا يبقى في اللوح مقبضان لشيءٍ واحد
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
SRC = os.environ.get('PF_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')
PRV = time.strftime('%Y-%m', time.localtime(time.time() - 32 * 86400))

st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
    'income': {'salary': 18000, 'extra': 0}, 'goals': [], 'wish': [],
    'accts': [], 'invest': [
        {'id': 'v1', 'n': 'محفظةُ الأسهم', 'e': '📈', 'kind': 'self', 'mng': 'self',
         'type': 'stock', 'risk': 'high', 'track': 'total', 'm': 700,
         'val': 24800, 'in': 21000, 'zak': True,
         'hist': {PRV: 23900, CURM: 24800},
         'mv': [{'k': 'in', 'a': 700, 'm': CURM, 't': NOW - 86400000},
                {'k': 'val', 'a': 24800, 'm': CURM, 't': NOW - 3600000}]}]})
for c in st['cats']:
    c['hidden'] = c['k'] != 'invest'
    c['p'] = 700 if c['k'] == 'invest' else 0
st['months'] = {CURM: {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True,
                       'log': []}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var fr=document.createElement("iframe");
fr.style.cssText="width:%W%px;height:2400px;border:0";
document.body.style.margin="0";
document.body.appendChild(fr); fr.src="./%SRC%";
var once=false;
fr.onload=function(){ if(once) return; once=true;
  var d=fr.contentDocument, O={ err: [] };
  fr.contentWindow.onerror=function(m){ if(O.err.length<4) O.err.push(String(m).slice(0,110)); };
  var t=d.querySelector('[data-tab="inv"]'); if(t) t.click();
  setTimeout(function(){
    var b=d.querySelector("[data-invopen]");
    if(!b){ O.err.push("لا محفظةَ تُفتح"); done(); return; }
    b.click();
    setTimeout(function(){
      var lg=d.querySelector("[data-invlog]"), mv=d.querySelector("[data-invmv]");
      if(!lg || !mv){ O.err.push("لا زرَّ سجلٍّ أو حركات"); done(); return; }
      lg.click(); mv.click();
      setTimeout(function(){
        var togs=d.querySelector(".itogs");
        if(!togs){ O.err.push("لا صفَّ مقابض"); done(); return; }
        var kids=[].slice.call(togs.children);
        O.togKinds = kids.map(function(e){ return e.tagName; });
        O.togW = kids.map(function(e){ return Math.round(e.getBoundingClientRect().width); });
        O.rowW = Math.round(togs.getBoundingClientRect().width);
        /* أسطرُ الصفّ، ولكلِّ سطرٍ ما يملؤه */
        var lines = {};
        kids.forEach(function(e){
          var r=e.getBoundingClientRect(), k=Math.round(r.top);
          lines[k] = (lines[k] || 0) + r.width;
        });
        O.lines = Object.keys(lines).map(function(k){ return Math.round(lines[k]); });
        /* ألواحُ المفتوح: جدولُ السجلّ وبطاقةُ الحركات */
        var body = togs.parentElement;
        var tbl = d.querySelector(".ipanel table");
        var mvc = [].slice.call(body.children).filter(function(e){
          return e.classList.contains("card"); })[0];
        O.tblW = tbl ? Math.round(tbl.closest("div").getBoundingClientRect().width) : 0;
        O.tblInRow = !!(tbl && togs.contains(tbl));
        O.mvW = mvc ? Math.round(mvc.getBoundingClientRect().width) : 0;
        O.mvInRow = !!(mvc && togs.contains(mvc));
        O.bodyW = Math.round(body.getBoundingClientRect().width);
        /* المزدوَجان المرفوعان */
        O.dupKind = d.querySelectorAll(".ipanel [data-kind]").length;
        O.dupVal = [].slice.call(d.querySelectorAll('.ipanel [data-inv]'))
          .filter(function(e){ return /\\|val$/.test(e.getAttribute("data-inv")); }).length;
        done();
      }, 700);
    }, 700);
  }, 900);
  function done(){ document.title="P:"+JSON.stringify(O); }
};
</script></body>"""


def probe(w):
    p = os.path.join(ROOT, '_pf.html')
    io.open(p, 'w', encoding='utf-8').write(
        PAGE.replace('%KEY%', json.dumps(KEY))
            .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
            .replace('%SRC%', SRC).replace('%W%', str(w)))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox',
         '--virtual-time-budget=60000', '--hide-scrollbars',
         '--user-data-dir=' + os.path.abspath('_pf_%d' % int(time.time() * 1000)),
         '--window-size=%d,2400' % (w + 40), '--dump-dom', BASE + '/_pf.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    try:
        os.remove(p)
    except OSError:
        pass
    m = re.search(r'<title>P:(.*?)</title>', r.stdout, re.S)
    if not m:
        raise SystemExit('لا عنوان عند %d :: %s' % (w, r.stdout[-200:]))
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
for w, wide in ((1240, True), (390, False)):
    o = probe(w)
    tag = 'العريضة' if wide else 'الضيّقة'
    print('  %s (%d) :: أزرار=%s صفّ=%d جدول=%d حركات=%d لوح=%d أسطر=%s'
          % (tag, w, o.get('togW'), o.get('rowW', 0), o.get('tblW', 0),
             o.get('mvW', 0), o.get('bodyW', 0), o.get('lines')))
    bad += [tag + ' :: ' + e for e in o['err']]
    kinds = o.get('togKinds') or []
    if [k for k in kinds if k != 'BUTTON']:
        bad.append('%s :: في صفِّ المقابض ما ليس زرّاً (%s)' % (tag, ','.join(kinds)))
    if o.get('tblInRow') or o.get('mvInRow'):
        bad.append('%s :: المفتوحُ داخلَ صفِّ المقابض فينضغط' % tag)
    body = o.get('bodyW') or 0
    for nm, got in (('جدولُ السجلّ', o.get('tblW') or 0),
                    ('بطاقةُ الحركات', o.get('mvW') or 0)):
        if not got:
            bad.append('%s :: %s لم يُفتح' % (tag, nm))
        elif body and got < body * 0.9:
            bad.append('%s :: %s %d من لوحٍ عرضُه %d — منضغط'
                       % (tag, nm, got, body))
    if o.get('dupKind'):
        bad.append('%s :: عاد زرُّ الإدارة المزدوَج' % tag)
    if o.get('dupVal'):
        bad.append('%s :: عاد حقلُ القيمة المزدوَج' % tag)
    row = o.get('rowW') or 1
    fill = sum(o.get('togW') or [])
    if wide and fill > row * 0.85:
        bad.append('العريضة :: الأزرارُ ممطوطةٌ تملأ %d من %d' % (fill, row))
    if not wide:
        for ln in (o.get('lines') or []):
            if ln < row * 0.8:
                bad.append('الضيّقة :: سطرٌ نصفُ ممتلئ (%d من %d)' % (ln, row))

print()
print('النتيجة: ' + ('الأزرارُ في صفِّها والمفتوحُ بعرضِ اللوح'
                     if not bad else ' · '.join(bad[:3])))
raise SystemExit(0 if not bad else 1)
