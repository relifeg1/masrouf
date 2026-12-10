# -*- coding: utf-8 -*-
"""اختبار دخان: كل زرّ في كل شاشة

يجمع محدِّدات الأزرار لا مراجعها — لأن كل نقرة تعيد بناء الشاشة فتبطل
المراجع، وهو ما أفسد المحاولة الأولى فلم تُنقَر إلا تسع مرات.

والأفعال الهادمة تُستثنى بقائمة صريحة: الاختبار يفحص الاستقرار لا يهدم
البيانات. ويُشغَّل على حالتين — مملوءة وفارغة — لأن أكثر الأعطال تسكن
في الطرفين.
"""
import io
import os
import re
import json
import time
import subprocess
import _sar  # رمز الريال داخل المبالغ يُنزع من خرج المتصفّح قبل القراءة

CH = os.environ.get("MASROUF_CHROME", '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'masrouf.html')
PAT = re.compile(r'(<script id="app-state" type="application/json">)(.*?)(</script>)', re.S)

DANGER = ['wipe', 'restore', 'clearmonth', 'delcat', 'delinv', 'delacct', 'delgoal',
          'rmcat', 'rmrule', 'unify', 'rmgoal', 'unseen', 'planreset', 'planbase',
          'increset', 'incdef', 'rewiz', 'oneplan', 'qfill', 'cloudpull', 'cloudpush',
          'snapback', 'snapdrop', 'authout', 'archacct', 'unarch', 'togglearch', 'lockm', 'dok', 'seen', 'backup']

TABS = ['dash', 'rep', 'year', 'plan', 'env', 'spend', 'accts', 'inv', 'set']

PROBE = r"""<script>
window.__err = [];
window.onerror = function (m) { window.__err.push('onerror: ' + m); };
window.addEventListener('unhandledrejection', function (e) {
  window.__err.push('reject: ' + ((e.reason && e.reason.message) || e.reason));
});
addEventListener('load', function () { setTimeout(function () {
  var DANGER = __DANGER__, TABS = __TABS__;
  var clicked = 0, screens = 0, perScreen = {};

  function safe(el) {
    for (var i = 0; i < el.attributes.length; i++) {
      var n = el.attributes[i].name;
      if (n.indexOf('data-') !== 0) continue;
      if (DANGER.indexOf(n.slice(5)) >= 0) return false;
    }
    return true;
  }
  function closeDlg() {
    var c = document.querySelector('[data-dcancel]');
    if (c) { c.click(); return; }
    var o = document.querySelector('[data-ovl]');
    if (o) o.click();
  }
  function goto(tb) {
    var t = document.querySelector('[data-tab="' + tb + '"]');
    if (!t && tb === 'set') t = document.querySelector('[data-settab]');
    if (t) { t.click(); return true; }
    return false;
  }

  TABS.forEach(function (tb) {
    if (!goto(tb)) return;
    screens++;
    var sels = [];
    [].forEach.call(document.querySelectorAll('#root button'), function (e) {
      if (!safe(e)) return;
      for (var i = 0; i < e.attributes.length; i++) {
        var a = e.attributes[i];
        if (a.name.indexOf('data-') !== 0) continue;
        if (a.value.indexOf('"') >= 0) return;
        sels.push('#root [' + a.name + '="' + a.value + '"]');
        return;
      }
    });
    sels = sels.filter(function (v, i, z) { return z.indexOf(v) === i; });
    var n = 0;
    sels.forEach(function (sel) {
      var e;
      try { e = document.querySelector(sel); } catch (err) { return; }
      if (!e) return;
      try { e.click(); clicked++; n++; }
      catch (err) { window.__err.push('click ' + sel + ': ' + err.message); }
      closeDlg();
      goto(tb);
    });
    perScreen[tb] = n;
  });

  document.title = 'S:' + JSON.stringify({
    screens: screens, clicked: clicked, per: perScreen,
    errCount: window.__err.length, errors: window.__err.slice(0, 6)
  });
}, 1200); });
</script>"""


def run(tag, state_json):
    src = io.open(SRC, encoding='utf-8').read()
    m = PAT.search(src)
    doc = src[:m.start(2)] + state_json + src[m.end(2):]
    M = '<script id="app-script">'
    i = doc.index(M)
    probe = (PROBE.replace('__DANGER__', json.dumps(DANGER))
                  .replace('__TABS__', json.dumps(TABS)))
    f = os.path.abspath('_smoke_%s.html' % tag)
    io.open(f, 'w', encoding='utf-8').write(doc[:i] + probe + doc[i:])
    r = subprocess.run([CH, '--headless', '--disable-gpu', '--no-sandbox',
                        '--virtual-time-budget=40000',
                        '--user-data-dir=' + os.path.abspath('_psm_%s_%d' % (tag, int(time.time()))),
                        '--window-size=1200,1000', '--dump-dom', f],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    mm = re.search(r'<title>S:(.*?)</title>', r.stdout, re.S)
    return mm.group(1) if mm else ('NO TITLE :: ' + r.stdout[:200])


src = io.open(SRC, encoding='utf-8').read()
full = PAT.search(src).group(2)
dist = io.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'index.html'), encoding='utf-8').read()
blank = dist.split('<script id="app-state" type="application/json">')[1].split('</script>')[0]

out = ['حالة مملوءة:\n  ' + run('full', full),
       'حالة فارغة:\n  ' + run('blank', blank)]
io.open('_smoke.txt', 'w', encoding='utf-8').write('\n\n'.join(out))

# يخرج بغير صفرٍ حين يجد خطأً — وإلا مضى تسلسل الأوامر على بناءٍ مكسور،
# وقد وقع: شُحن #32 وفيه ReferenceError في كل رسمٍ للإعدادات.
bad = sum(int(m) for m in re.findall(r'"errCount":(\d+)', chr(10).join(out)))
print('smoke ok' if not bad else ('smoke FAILED · %d خطأ' % bad))
if bad:
    raise SystemExit(1)
