# -*- coding: utf-8 -*-
"""بناء نسخة الإطلاق — بلا بياناتك، وبمستندٍ كامل الرأس

الملفّ الذي تستعمله يحمل حالتك كاملة داخله. رفعه إلى GitHub ينشرها.
فالبناء يستبدل الحالة بأخرى فارغة، ثم يفحص كتلة الحالة وحدها ويتوقّف
إن بقي فيها أثر. والنصوص لا تُمنع: «ملاءة» و«صندوق الطوارئ» أمثلةٌ في
شرح التطبيق، فيُبلَّغ عنها تنبيهاً.

والمصدر جزءٌ يلفّه أرتفاكت كلود برأسه؛ فالنسخة المستقلّة تحتاج رأسها:
اللغة والاتجاه، ولون شريط المتصفّح، والmanifest، وأيقونة أبل.
"""
import io
import json
import re
import sys
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
# جذر المستودع: المجلّد فوق src — يعمل على أيّ جهاز بلا مسارٍ مكتوب
ROOT = os.environ.get('MASROUF_ROOT', os.path.dirname(_HERE))
SRC = os.path.join(_HERE, 'masrouf.html')
# ── القناة ──
# القناة التجريبية تُبنى في مجلَّدٍ ثانٍ على النطاق نفسه. والتخزين في
# المتصفّح يتبع النطاق لا المسار — فلولا لاحقةٌ على كلّ مفتاح لكتبت
# التجريبيةُ فوق بيانات النسخة الحيّة. والعزل يُبنى هنا لا يُترك للحذر.
CHANNEL = os.environ.get('DIST_CHANNEL', '').strip()
_defout = (os.path.join(ROOT, 'index.html') if not CHANNEL
           else os.path.join(ROOT, CHANNEL, 'index.html'))
OUT = os.environ.get('DIST_OUT', _defout)

PAT = re.compile(r'(<script id="app-state" type="application/json">)(.*?)(</script>)', re.S)

src = io.open(SRC, encoding='utf-8').read()
m = PAT.search(src)
assert m, 'app-state غير موجودة'
mine = json.loads(m.group(2))

FORBIDDEN = []
for a in (mine.get('accts') or []):
    for k in ('bank', 'n'):
        if a.get(k):
            FORBIDDEN.append(str(a[k]))
for g in (mine.get('goals') or []):
    if g.get('n'):
        FORBIDDEN.append(str(g['n']))
for v in (mine.get('invest') or []):
    if v.get('n'):
        FORBIDDEN.append(str(v['n']))

CATS = []
for c in (mine.get('cats') or []):
    CATS.append({
        'k': c['k'], 'n': c['n'], 'e': c.get('e', '\u2022'),
        'c': c.get('c', '#8A92A0'), 'p': 0, 't': c.get('t', 'var'), 'subs': []
    })

blank = {
    'v': mine.get('v', 15),
    'income': {'salary': 0, 'extra': 0},
    'months': {},
    'cats': CATS,
    'goals': [],
    'invest': [],
    'accts': [],
    'rules': [],
    'seen': {},
    'onboard': False,
}

blank_json = json.dumps(blank, ensure_ascii=False).replace('<', '\\u003c')
out = src[:m.start(2)] + blank_json + src[m.end(2):]

# ── الفحص على كتلة الحالة ──
back = json.loads(PAT.search(out).group(2))
leaks = []
for key in ('accts', 'goals', 'invest', 'months'):
    if back.get(key):
        leaks.append('%s: %d' % (key, len(back[key])))
if (back.get('income') or {}).get('salary'):
    leaks.append('salary')
blob = json.dumps(back, ensure_ascii=False)
for word in set(FORBIDDEN):
    if len(word) >= 3 and word in blob:
        leaks.append('name: ' + word)

if leaks:
    io.open(os.path.join(_HERE,'_dist_leak.txt'), 'w', encoding='utf-8').write('\n'.join(leaks))
    sys.stderr.write('LEAK\n')
    sys.exit(1)

prose = sorted([w for w in set(FORBIDDEN) if len(w) >= 3 and w in out])

# ── لفّ المستند ──
HEAD = (
    '<!doctype html>\n'
    '<html lang="ar" dir="rtl">\n'
    '<head>\n'
    '<meta charset="utf-8">\n'
    # ما يُسمح بتحميله والاتّصال به. الطلبات إلى غير هذه المصادر تُمنع
    # في المتصفّح نفسه — فلا مخرج لبيانات ولو أفلتت شيفرة.
    '<meta http-equiv="Content-Security-Policy" content="'
    "default-src 'self'; "
    # accounts.google.com: مكتبة جوجل للتجديد الصامت — وهو النطاق الذي
    # يذهب إليه المستخدم للإذن أصلاً، فلا يُوسَّع السطح إلى غريب.
    "script-src 'self' 'unsafe-inline' https://accounts.google.com; "
    "frame-src https://accounts.google.com; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src https://fonts.gstatic.com data:; "
    "img-src 'self' data: blob:; "
    "connect-src 'self' https://www.googleapis.com https://accounts.google.com "
    "https://*.supabase.co https://*.muzanlab.com "
    # صندوقُ رسائل البنك: خادمُ صاحبه، أو بديلُه على Apps Script
    "https://script.google.com https://script.googleusercontent.com; "
    "form-action 'none'; "
    "base-uri 'self'; "
    "object-src 'none'"
    '">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="theme-color" content="#4C3AE3" media="(prefers-color-scheme: light)">\n'
    '<meta name="theme-color" content="#0D0F14" media="(prefers-color-scheme: dark)">\n'
    '<meta name="description" content="\u0645\u064a\u0632\u0627\u0646\u064a\u0629 '
    '\u0634\u0647\u0631\u064a\u0629 \u0628\u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u00b7 '
    '\u0628\u064a\u0627\u0646\u0627\u062a\u0643 \u0641\u064a \u062c\u0647\u0627\u0632\u0643">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n'
    '<link rel="icon" href="icon-192.png" sizes="192x192">\n'
    '<link rel="apple-touch-icon" href="icon-192.png">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
    '<meta name="apple-mobile-web-app-title" content="\u0645\u0635\u0631\u0648\u0641">\n'
)
TAIL = '\n</body>\n</html>\n'

# ── رقم النسخة: في التطبيق وفي عامل الخدمة معاً ──
# لو اختلفا لظنّ المستخدم أنه حدّث وهو على القديم. فيُشتقّ من محتوى
# الملفّ نفسه، ويُحقن في الاثنين من مصدرٍ واحد.
# ورقمٌ متسلسل لا تاريخ: التاريخ لا يميّز تحديثين في يومٍ واحد، ولا
# يقول لصاحبه «كم تحديثاً فاتني». والعدّاد هو عدد الالتزامات + واحد —
# أي الالتزام الذي سيحمل هذا البناء. فيُردّ الرقم إلى التزامٍ بعينه.
# رقم الإصدار من الوسم لا من عدّاد: «1.4» يقول لصاحبه أيّ إصدارٍ هو
# ويقابل ما في صفحة الإصدارات. وما بعد الوسم يُلحق بعلامة + كي يعرف
# أنه على نسخةٍ أحدث من آخر إصدارٍ معلن.
import subprocess, hashlib
# جذرُ المستودع لا مجلَّدُ القناة: الأخير قد لا يكون أُنشئ بعد،
# فيرجع git بلا شيء ويصير الإصدار صفراً.
_R = ROOT


def _git(*a):
    return subprocess.run(['git', '-C', _R] + list(a),
                          capture_output=True, text=True).stdout.strip()


try:
    # لكلِّ قناةٍ خطُّ وسومها: الحيّةُ تتجاهل ما ينتهي بـ-beta،
    # والقنواتُ الأخرى لا تقرأ إلّا وسمَها. ولولا الثانية لالتقطت
    # القناةُ وسمَ الحيّة متى كان أقربَ، فقرأت رقمَ الحيّة نفسَه —
    # فلا يعرف المجرِّبُ أهو على الأصل أم قبله.
    _args = ['describe', '--tags', '--abbrev=0']
    _args.append('--match=*-beta' if CHANNEL else '--exclude=*-beta')
    _tag = _git(*_args).lstrip('v')
    _ahead = _git('rev-list', '--count', 'v' + _tag + '..HEAD') if _tag else ''
    if not _tag:
        BUILD = '0'
    elif _ahead and _ahead != '0':
        BUILD = _tag + '+' + str(int(_ahead) + 1)
    else:
        BUILD = _tag
except Exception:
    BUILD = '0'
# رقمٌ صريح يغلب الوسم: وسومُ كلّ جهازٍ قد تختلف (مثال: 0.2-beta+76)
if os.environ.get('DIST_BUILD'):
    BUILD = os.environ['DIST_BUILD'].strip()
# البصمة تبقى للتشخيص لا للعرض
DIGEST = hashlib.sha1(out.encode('utf-8')).hexdigest()[:6]
# مفاتيح Supabase: ملفٌّ خارج المستودع. غيابها لا يمنع البناء —
# تُبنى نسخةٌ بلا حساب، تعمل على الجهاز وحده.
SUPA = {}
_cfgp = os.environ.get('MASROUF_CONFIG') or os.path.join(
    os.path.expanduser('~'), '.masrouf', 'supabase.json')
if os.path.exists(_cfgp):
    SUPA = json.loads(io.open(_cfgp, encoding='utf-8').read())
out = out.replace('"__SUPA_URL__"', json.dumps(SUPA.get('url', '')), 1)
out = out.replace('"__SUPA_KEY__"', json.dumps(SUPA.get('anon_key', '')), 1)
out = out.replace('"__GD_CLIENT_ID__"', json.dumps(SUPA.get('google_client_id', '')), 1)

out = out.replace('var APP_VERSION = "0.0.0-dev";',
                  'var APP_VERSION = "' + BUILD
                  + (('-' + CHANNEL) if (CHANNEL and ('-' + CHANNEL) not in BUILD)
                     else '')
                  + '";', 1)

if not CHANNEL:
    # أدواتُ التجربة تُقصّ من الحيّة قصّاً لا تُخفى بشرط: ما لا يُشحن
    # لا يُقرأ ولا يُنفَّذ ولا يُوزَن. ومن قرأ المنشور لم يعرف ما يُجرَّب.
    _n_dev = len(re.findall(r'/\* DEV:START \*/', out))
    out = re.sub(r'/\* DEV:START \*/.*?/\* DEV:END \*/', '', out, flags=re.S)
    out = out.replace('/* DEV:INLINE */ devBarHTML() + ', '')
    out = out.replace('/* DEV:NAME */ "أدوات التجربة",', '')
    if 'DEV:' in out or 'devHTML' in out or 'devBarHTML' in out or 'devSeed' in out:
        raise SystemExit('بقيت آثارُ أدوات التجربة في بناء الحيّة')
    DEV_CUT = _n_dev
else:
    DEV_CUT = 0

if CHANNEL:
    # كلُّ موضعِ تخزينٍ يُلحق به اسمُ القناة. والقائمة صريحةٌ لا نمطيّة:
    # مفتاحٌ يُنسى هنا يعني بياناتٍ تُخلط هناك.
    _sfx = '_' + CHANNEL
    _keys = [
        ('var LSKEY = "khettati_v3";',
         'var LSKEY = "khettati_v3%s";' % _sfx),
        ('var DIAGKEY = "kh_diag"', 'var DIAGKEY = "kh_diag%s"' % _sfx),
        ('var DEVKEY = "kh_dev";', 'var DEVKEY = "kh_dev%s";' % _sfx),
        ('var AKEY = "kh_auth";', 'var AKEY = "kh_auth%s";' % _sfx),
        ('var CONFKEY = "kh_conf";', 'var CONFKEY = "kh_conf%s";' % _sfx),
        ('var SNAPKEY = "kh_snap", VERKEY = "kh_ver";',
         'var SNAPKEY = "kh_snap%s", VERKEY = "kh_ver%s";' % (_sfx, _sfx)),
        ('var GDKEY = "kh_gd";', 'var GDKEY = "kh_gd%s";' % _sfx),
        ('var SYNCLOG = "kh_synclog";', 'var SYNCLOG = "kh_synclog%s";' % _sfx),
        ('var IDB_NAME = "masrouf"', 'var IDB_NAME = "masrouf%s"' % _sfx),
        ('var GD_FILE = "masrouf.json";',
         'var GD_FILE = "masrouf%s.json";' % _sfx),
        ('localStorage.getItem("kh_dev")', 'localStorage.getItem("kh_dev%s")' % _sfx),
        ('localStorage.setItem("kh_dev"', 'localStorage.setItem("kh_dev%s"' % _sfx),
        ('localStorage.setItem("kh_probe"', 'localStorage.setItem("kh_probe%s"' % _sfx),
        ('localStorage.getItem("kh_probe")', 'localStorage.getItem("kh_probe%s")' % _sfx),
        ('localStorage.removeItem("kh_probe")',
         'localStorage.removeItem("kh_probe%s")' % _sfx),
    ]
    _miss = []
    for a, b in _keys:
        if a not in out:
            _miss.append(a)
        out = out.replace(a, b)
    if _miss:
        raise SystemExit('مفاتيح لم تُوجد — العزل ناقص:\n  ' + '\n  '.join(_miss))
swp = os.path.join(os.path.dirname(OUT) or '.', 'sw.js')
if CHANNEL and not os.path.isfile(swp):
    # القناة تأخذ نسخةً من ملفّات الجذر: عاملُ خدمةٍ ومanifest وأيقونات
    import shutil
    _root = ROOT
    _dir = os.path.dirname(OUT)
    if not os.path.isdir(_dir):
        os.makedirs(_dir)
    for _f in ('sw.js', 'manifest.webmanifest',
               'icon-192.png', 'icon-512.png', 'icon-maskable.png'):
        _src = os.path.join(_root, _f)
        if os.path.isfile(_src):
            shutil.copyfile(_src, os.path.join(_dir, _f))
    # اسمٌ وهويّةٌ آخران: تثبيتان بالهويّة نفسها يحلّ أحدهما محلّ الآخر
    _mf = os.path.join(_dir, 'manifest.webmanifest')
    if os.path.isfile(_mf):
        _j = json.loads(io.open(_mf, encoding='utf-8').read())
        _j['name'] = _j.get('name', 'مصروف') + ' — ' + CHANNEL
        _j['short_name'] = (_j.get('short_name', 'مصروف') + ' ' + CHANNEL)[:12]
        _j['id'] = './' + CHANNEL + '/'
        io.open(_mf, 'w', encoding='utf-8').write(
            json.dumps(_j, ensure_ascii=False, indent=2))
if os.path.isfile(swp):
    sw = io.open(swp, encoding='utf-8').read()
    # مخزنٌ باسمٍ آخر: قناتان تتشاركان النطاق ولا تتشاركان الملفّات
    sw = re.sub(r"var VERSION = 'masrouf-[^']*';",
                "var VERSION = 'masrouf" + (('-' + CHANNEL) if CHANNEL else '')
                + "-" + BUILD + "';", sw, count=1)
    io.open(swp, 'w', encoding='utf-8').write(sw)

body = out.replace('<meta name="viewport" content="width=device-width, initial-scale=1">\n', '', 1)
# اسم النسخة المستقلّة
body = body.replace('<title>مصروف</title>',
                    '<title>مصروف</title>', 1)
i_style = body.index('<style id="app-style">')
out = HEAD + body[:i_style] + '</head>\n<body>\n' + body[i_style:] + TAIL

d = os.path.dirname(OUT)
if d and not os.path.isdir(d):
    os.makedirs(d)
# قناةُ التجربة لا تُفهرَس. وrobots.txt توصيةٌ تُطاع أو تُهمَل،
# وهذه في الصفحة نفسها فأقوى منها.
if CHANNEL:
    _meta = '<meta charset="utf-8">'
    assert out.count(_meta) >= 1, 'لم يُوجد وسم الترميز'
    out = out.replace(
        _meta,
        _meta + chr(10) + '<meta name="robots" content="noindex, nofollow">', 1)

# ── التعليقاتُ لا تُنزَّل للمستخدم ──
# ١٢٩ ك.ب من الشروح كانت تُحمَّل مع كلّ فتح. تُقصّ هنا — بعد قصّ أدوات
# التجربة لأنّ علاماتِها تعليقات — والقصُّ سطريٌّ محافظ: ما بدأ سطرُه
# بـ«/*» حتى «*/»، وما بدأ بـ«//». ولا يُمسّ تعليقٌ في وسط سطرٍ فيه شيفرة،
# ولا في نصٍّ (والمصدرُ بلا قوالب «`» في شيفرته). والحرّاسُ تشهد بعدها.
def _strip_comments(t):
    res, blk = [], False
    for l in t.split('\n'):
        st = l.strip()
        if blk:
            if '*/' in st:
                blk = False
                rest = st[st.index('*/') + 2:].strip()
                if rest:
                    res.append(rest)
            continue
        if st.startswith('/*'):
            if '*/' in st:
                rest = st[st.index('*/') + 2:].strip()
                if rest:
                    res.append(l[:len(l) - len(l.lstrip())] + rest)
                continue
            blk = True
            continue
        if st.startswith('//'):
            continue
        res.append(l)
    return '\n'.join(res)
_before = len(out.encode('utf-8'))
out = _strip_comments(out)
print('التعليقات: %d ← %d بايت' % (_before, len(out.encode('utf-8'))))
io.open(OUT, 'w', encoding='utf-8').write(out)

lines = [
    'المصدر  %d بايت · حالته %d' % (len(src), len(m.group(2))),
    'الناتج  %d بايت · حالته %d' % (len(out), len(blank_json)),
    'الحالة نظيفة: صفر حساب · صفر هدف · صفر محفظة · صفر شهر · راتب صفر',
    'بنود افتراضية باقية: %d' % len(CATS),
    'مستند كامل: doctype · html[lang=ar dir=rtl] · head · body',
    'سياسة أمان المحتوى: محقونة · connect-src محصورة في جوجل وSupabase',
    'النسخة: #' + BUILD + '  (بصمة ' + DIGEST + ') — في التطبيق وعامل الخدمة معاً',
    ('القناة: ' + CHANNEL + ' — تخزينٌ معزول بلاحقة _' + CHANNEL
     if CHANNEL else 'القناة: الحيّة · قُصّت %d كتلةً من أدوات التجربة' % DEV_CUT),
    ('درايف: مهيّأ' if SUPA.get('google_client_id') else 'درايف: غير مهيّأ'),
    ('الحساب: مهيّأ · ' + SUPA.get('url', '')) if SUPA.get('anon_key')
    else 'الحساب: غير مهيّأ — لا مزامنة بالدخول في هذه النسخة'
         ' (ضع url وanon_key في budget/supabase.json)',
]
lines.append('تنبيه — أسماء في نصوص التطبيق (أمثلة لا بيانات): ' + ' · '.join(prose)
             if prose else 'لا تطابق في النصوص.')
lines.append('كُتب في: ' + OUT)
io.open(os.path.join(_HERE,'_dist.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
print('dist ok')
