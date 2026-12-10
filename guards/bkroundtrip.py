# -*- coding: utf-8 -*-
"""النسخة الاحتياطية: دورةٌ كاملة، ومقارنةٌ مفتاحاً مفتاحاً.

قيل «شاملة» — والقول لا يكفي. فتُملأ حالةٌ يُلمس فيها كلُّ ركنٍ يمكن
أن يدخله مستخدم: بنودٌ وفروعها · حساباتٌ وسجلّاتها · أهداف · جهاتُ
استثمارٍ وسجلّاتها · قواعد · شهرٌ بحركاته وتوزيعه وخطّته ودخله وإقفاله
وإعادةِ فتحه · وكلُّ إعدادٍ يقبل التغيير.

ثمّ:
  ١ · تُؤخذ النسخة من الزرّ نفسه لا من دالّةٍ تُستدعى في الاختبار
  ٢ · ويُفتح جهازٌ نظيفٌ لا شيء فيه
  ٣ · وتُستعاد النسخة فيه
  ٤ · وتُقارن حالتُه بالأصل مفتاحاً مفتاحاً وقيمةً قيمة

فإن سقط حرفٌ ظهر. ولا يُقال «شاملة» بعدها إلا بأثر.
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
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)

# المصدرُ يُقرأ مرّةً واحدةً هنا ومرّةً في التشغيل — وكان الأوّلُ
# مثبَّتاً على `index.html` والثاني يتبع المتغيّر. فكان الحارسُ يختبر
# الحيّةَ وحدَها مهما وُجّه، وبقيت دورةُ النسخ في التجربة بلا حارس.
SRC = os.environ.get('BK_SRC', 'index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
idx = io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()
blank = json.loads(PAT.search(idx).group(1))

NOW = 1788000000000
st = json.loads(json.dumps(blank))
st.update({
    'onboard': True, 'savedAt': NOW, 'setAt': NOW,
    'income': {'salary': 12000, 'extra': 500},
    'salaryAcct': 'a1',
    'cur': 'ر.س', 'theme': 'dark', 'arDigits': True, 'hijri': True,
    'zakat': True, 'nisab': 8500, 'monthStart': 27, 'carryMode': 'all',
    'startTab': 'rep', 'startMonth': 'last', 'hideTabs': ['inv'],
    'nearPct': 85, 'autoDay': 3, 'trackSrc': 'acct', 'onePlan': True,
    'seen': {'tip1': True}, 'gone': [{'id': 'x9', 'at': NOW}],
    'wish': [{'id': 'w1', 'n': 'شنطة', 'e': '👜', 'price': 900,
              'bought': False, 'at': NOW}],
    'rules': [{'id': 'r1', 't': 'grocery', 'op': '%', 'pct': 12}],
    'goals': [{'id': 'g1', 'n': 'طوارئ', 'e': '🛟', 'm': 900, 'saved': 4000,
               'target': 30000, 'arch': False, 'at': NOW}],
    'invest': [{'id': 'i1', 'n': 'صندوق', 'kind': 'auto', 'm': 700,
                'in': 9000, 'val': 9800,
                'log': [{'d': '2026-07-01', 'a': 700}]}],
    'accts': [{'id': 'a1', 'n': 'الجاري', 'bank': 'الراجحي', 'bal': 15400,
               'link': 'ops',
               'log': [{'d': '2026-08-01', 'a': 12000, 't': 'راتب'}]}],
})
st['cats'][0].update({'p': 1500, 'at': NOW,
                      'subs': [{'id': 's1', 'n': 'خضار', 'p': 400, 't': 'var'}]})
st['cats'][1].update({'p': 700, 'at': NOW})
st['months'] = {'2026-08': {
    'items': [{'id': 'it1', 'c': st['cats'][0]['k'], 'a': 240, 't': 'ملاحظة',
               'd': '2026-08-04', 'acct': 'a1', 'at': NOW}],
    'dist': {'g:g1': 900}, 'distAt': NOW, 'setup': True,
    'plan': {'grocery': 1500}, 'inc': {'salary': 12000},
    'locked': True, 'reopened': 1}}

HEAD = """<!doctype html><meta charset="utf-8"><body><script>
try{ %SEED% }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:1300px;height:900px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, i=0, log=[];
  function q(s){ return d.querySelector(s); }
  function sec(re){
    var t=q('[data-tab="set"]')||q("[data-settab]"); if(t) t.click();
    var a=d.querySelectorAll("[data-setsec]");
    for(var j=0;j<a.length;j++) if(re.test(a[j].textContent||"")){ a[j].click(); return true; }
    return false;
  }
  var S = %STEPS%;
  (function t(){ if(i>=S.length) return;
    try{ S[i++](); }catch(e){ log.push("ERR:"+e.message); }
    setTimeout(t, 1300); })();
};
</script></body>"""


def run(page, prof, tag):
    io.open(os.path.join(ROOT, '_bk.html'), 'w', encoding='utf-8').write(
        page.replace('%SRC%', SRC).replace('%KEY%', json.dumps(KEY)))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=70000',
         '--user-data-dir=' + os.path.abspath(prof), '--window-size=1400,1000',
         '--dump-dom', BASE + '/_bk.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'<title>B:(.*?)</title>', r.stdout, re.S)
    if not m:
        raise SystemExit('%s: لا عنوان :: %s' % (tag, r.stdout[-250:]))
    return json.loads(m.group(1))


NL = chr(10)
SCRIPT_OPEN = chr(60) + 'script>' + NL

ST = str(int(time.time()))

# ── ١ · جهازٌ ممتلئ يأخذ نسخته من الزرّ ──
TAKE = """[
  function(){ log.push("قسم النسخة:" + sec(/النسخة الاحتياطية/)); },
  function(){ var b=q("[data-backup]"); log.push("زرّ:"+!!b); if(b) b.click(); },
  function(){ var b=q("[data-bkshow]"); log.push("أظهر:"+!!b); if(b) b.click(); },
  function(){
    var a=d.querySelector(".dlg textarea") || d.getElementById("df0");
    document.title="B:"+JSON.stringify({ log:log, text:(a?a.value:"") });
  }
]"""
seed = ('localStorage.setItem(%s, %s);'
        % (json.dumps(KEY), json.dumps(json.dumps(st, ensure_ascii=False))))
r1 = run(HEAD.replace('%SEED%', seed).replace('%STEPS%', TAKE), '_bk1_' + ST, 'الأخذ')
text = r1.get('text') or ''
print('الأخذ: %s · حجم النصّ %d' % (' · '.join(r1['log']), len(text)))
if not text:
    raise SystemExit('لم يُلتقط نصُّ النسخة')

env = json.loads(text)
print('  نوعه: %s · إصدار: %s' % (env.get('kind'), env.get('appVer')))
print('  البيان: %s' % json.dumps(env.get('بيان', {}), ensure_ascii=False))
print('  ملحقات: %s' % ', '.join(sorted((env.get('extras') or {}).keys())))
print('  أيحوي رمزاً؟ %s'
      % ('نعم — عطل' if ('kh_gd' in text or 'access_token' in text) else 'لا'))

# ── ٢ · جهازٌ نظيف يستعيدها ──
PUT = """[
  function(){ log.push("قسم الاسترجاع:" + sec(/لو ضاعت|النسخة الاحتياطية/)); },
  function(){ var b=q("[data-restore]"); log.push("زرّ:"+!!b); if(b) b.click(); },
  function(){ var a=d.getElementById("df0"); log.push("حقل:"+!!a);
    if(a){ a.value = window.__BK; } },
  function(){ var ok=q("[data-dok]"); if(ok) ok.click(); },
  function(){
    /* المعاينة: أتعرض الأقسام كلَّها أم شهوراً وحركات وحدها؟ */
    var dl = q(".dlg");
    var t = dl ? (dl.textContent || "").replace(/\s+/g, " ") : "";
    ["بنود","حسابات","أهداف","جهات استثمار","قواعد","إعدادات"].forEach(function(w){
      if(t.indexOf(w) < 0) log.push("المعاينة تُغفل: " + w);
    });
    log.push("أقسام المعاينة: " + (dl ? dl.querySelectorAll(".gdvals div").length : 0));
    var ok=q("[data-dok]"); log.push("تأكيد:"+!!ok); if(ok) ok.click();
  },
  function(){}, function(){},
  function(){
    var out={}; try{ out=JSON.parse(localStorage.getItem(%KEY%)||"{}"); }catch(e){}
    var ls=[]; for(var k=0;k<localStorage.length;k++) ls.push(localStorage.key(k));
    document.title="B:"+JSON.stringify({ log:log, state:out, ls:ls.sort() });
  }
]"""
page2 = (HEAD.replace('%SEED%', 'window.__BK = %s;' % json.dumps(text))
             .replace('%STEPS%', PUT))
page2 = page2.replace('<script>\ntry{', '<script>\nwindow.__BK=null;\ntry{')
r2 = run(page2, '_bk2_' + ST, 'الاستعادة')
print('الاستعادة: %s' % ' · '.join(r2['log']))

# ── ٣ · المقارنة ──
got, want = r2.get('state') or {}, env['state']
miss = sorted(set(want) - set(got))
extra = sorted(set(got) - set(want))


def norm(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


# ما يتغيّر بحقّ الجهاز والوقت لا يُعدّ فقداً — ويُسمّى صراحةً
LOCAL = {"savedAt", "dev", "_ss"}


def strip_new_month(w, g):
    """شهرٌ حاليٌّ فارغ يُنشئه التطبيق عند فتحه ليس فقداً — يُستثنى."""
    g2 = json.loads(json.dumps(g))
    for k in list((g2.get("months") or {}).keys()):
        if k not in (w.get("months") or {}) and not (g2["months"][k].get("items") or []):
            del g2["months"][k]
    return g2


got = strip_new_month(want, got)

# أختامُ الحفظ ليست بيانات: كلُّ حفظٍ يختم ما لا ختمَ له (at) ويعيد ختمَ
# التوزيع (_ds · distAt) والإعدادات (setAt). والاستعادةُ تحفظ مؤجَّلةً ٤٠٠
# ملّي ثانية، فوقوعُ الختم قبل قراءة الحارس أو بعدها رهنُ سرعة الصفحة —
# فسقط على النسخة نفسها مرّةً ومرّ مرّة. يُنزع الختمُ من الطرفين ويبقى ما
# سواه يُقارَن حرفاً بحرف. (بموافقة صاحب المشروع، ١٠ ديسمبر ٢٠٢٦)
STAMPS = {"at", "_ds", "distAt", "setAt"}


def unstamp(x):
    if isinstance(x, dict):
        return {k: unstamp(v) for k, v in x.items() if k not in STAMPS}
    if isinstance(x, list):
        return [unstamp(v) for v in x]
    return x


want, got = unstamp(want), unstamp(got)
miss = sorted(set(want) - set(got))
extra = sorted(set(got) - set(want))
diff = [k for k in want if k in got and k not in LOCAL
        and norm(want[k]) != norm(got[k])]


def paths(a, b, at=""):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a: out.append(at + "/" + k + " : زائد")
            elif k not in b: out.append(at + "/" + k + " : ناقص")
            else: out += paths(a[k], b[k], at + "/" + k)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): out.append(at + " : طول %d ← %d" % (len(a), len(b)))
        else:
            for i2, (x, y) in enumerate(zip(a, b)): out += paths(x, y, at + "[%d]" % i2)
    elif norm(a) != norm(b):
        out.append("%s : %s ← %s" % (at, norm(a)[:60], norm(b)[:60]))
    return out
print()
print('مفاتيح الأصل %d · المستعاد %d' % (len(want), len(got)))
print('ناقص: %s' % (', '.join(miss) if miss else 'لا شيء'))
print('زائد: %s' % (', '.join(extra) if extra else 'لا شيء'))
print('مختلف: %s' % (', '.join(diff) if diff else 'لا شيء'))
for k in diff[:4]:
    print('  %s:\n    أصل=%s\n    عاد=%s' % (k, norm(want[k])[:190], norm(got[k])[:190]))
print('مفاتيح المتصفّح بعد الاستعادة: %s' % ', '.join(r2.get('ls', [])))

for _k in diff[:3]:
    for _ln in paths(want[_k], got[_k], _k)[:10]:
        print("  " + _ln)
# ── ٤ · النسخة القديمة (حالةٌ عارية) لا تبطل ──
legacy = json.dumps(env['state'], ensure_ascii=False)
page3 = (HEAD.replace('%SEED%', 'window.__BK = %s;' % json.dumps(legacy))
             .replace('%STEPS%', PUT))
page3 = page3.replace(SCRIPT_OPEN + 'try{',
                      SCRIPT_OPEN + 'window.__BK=null;' + NL + 'try{')
r3 = run(page3, '_bk3_' + ST, 'القديمة')
g3 = unstamp(strip_new_month(want, r3.get('state') or {}))
d3 = [k for k in want if k in g3 and k not in LOCAL and norm(want[k]) != norm(g3[k])]
m3 = sorted(set(want) - set(g3))
print()
print('النسخة القديمة (بلا مغلَّف): %s' % ' · '.join(r3['log']))
print('  ناقص: %s · مختلف: %s'
      % (', '.join(m3) if m3 else 'لا شيء', ', '.join(d3) if d3 else 'لا شيء'))

ok = not miss and not diff and not m3 and not d3
print()
print('النتيجة: %s' % ('دورةٌ كاملة بلا فقد' if ok else 'فقدٌ في الدورة'))

try:
    os.remove(os.path.join(ROOT, '_bk.html'))
except OSError:
    pass
raise SystemExit(0 if ok else 1)
