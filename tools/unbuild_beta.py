# -*- coding: utf-8 -*-
"""يردّ بناءَ قناة التجربة إلى مصدرٍ يُبنى منه — عكسُ build_dist.py.

استُعمل مرّةً (١٠ ديسمبر ٢٠٢٦): عمل beta+70..75 كُتب في beta/index.html مباشرةً،
والمصدرُ الذي جاء من الويندوز أقدمُ منه. فيُستعاد المصدرُ من البناء نفسِه:
يُنزع الرأس، وتُردّ مفاتيحُ التخزين بلا لاحقة القناة، وتُعاد العلاماتُ
(__SUPA_URL__ ورقمُ النسخة)، وتُعاد علاماتُ DEV حول أدوات التجربة بمطابقة
أوّلِ سطرٍ وآخرِه من مصدرٍ مرجعيّ فيه العلامات.

  python3 tools/unbuild_beta.py BUILT.html REF_SRC.html OUT.html
"""
import io, re, sys

built, ref, out = sys.argv[1:4]
b = io.open(built, encoding='utf-8').read()
R = io.open(ref, encoding='utf-8').read()

i = b.index('<title>')
body = b[i:]
body = body.replace('</head>\n<body>\n', '', 1)
assert body.endswith('\n</body>\n</html>\n')
body = body[:-len('\n</body>\n</html>\n')]
body = body.replace('<title>مصروف</title>\n',
                    '<title>مصروف</title>\n<meta name="viewport" content="width=device-width, initial-scale=1">\n', 1)

CH = '_beta'
keys = [('var LSKEY = "khettati_v3', '";'), ('var DIAGKEY = "kh_diag', '"'),
        ('var DEVKEY = "kh_dev', '";'), ('var AKEY = "kh_auth', '";'),
        ('var CONFKEY = "kh_conf', '";'), ('var GDKEY = "kh_gd', '";'),
        ('var SYNCLOG = "kh_synclog', '";'), ('var IDB_NAME = "masrouf', '"'),
        ('var GD_FILE = "masrouf', '.json";'),
        ('localStorage.getItem("kh_dev', '")'), ('localStorage.setItem("kh_dev', '"'),
        ('localStorage.setItem("kh_probe', '"'), ('localStorage.getItem("kh_probe', '")'),
        ('localStorage.removeItem("kh_probe', '")')]
for a, z in keys:
    n = body.count(a + CH + z)
    assert n >= 1, a
    body = body.replace(a + CH + z, a + z)
body = body.replace('var SNAPKEY = "kh_snap_beta", VERKEY = "kh_ver_beta";',
                    'var SNAPKEY = "kh_snap", VERKEY = "kh_ver";', 1)

body = re.sub(r'var APP_VERSION = "[^"]*";', 'var APP_VERSION = "0.0.0-dev";', body, count=1)
body = re.sub(r'var SUPA_URL = "[^"]*";', 'var SUPA_URL = "__SUPA_URL__";', body, count=1)
body = re.sub(r'var SUPA_KEY = "[^"]*";', 'var SUPA_KEY = "__SUPA_KEY__";', body, count=1)
body = re.sub(r'var GD_ID = "[^"]*";', 'var GD_ID = "__GD_CLIENT_ID__";', body, count=1)

# علاماتُ أدوات التجربة: أوّلُ سطرٍ وآخرُه من كلِّ كتلةٍ في المرجع
def code(l):
    s = l.strip()
    return s and not s.startswith('//') and not s.startswith('/*') and not s.startswith('*')
blocks = re.findall(r'/\* DEV:START \*/\n(.*?)\n/\* DEV:END \*/', R, re.S)
L = body.split('\n')
for blk in blocks:
    nc = re.sub(r'/\*.*?\*/', '', blk, flags=re.S)
    ls = [l for l in nc.split('\n') if code(l)]
    first, tail = ls[0], ls[-3:]
    fi = [k for k, l in enumerate(L) if l == first]
    assert len(fi) == 1, ('first', first, len(fi))
    a = fi[0]
    # آخرُ ثلاثةِ أسطرٍ معاً: سطرٌ وحدَه مثل «+ '</div>';» يتكرّر
    li = [k for k in range(a, len(L)) if L[k] == tail[-1]
          and [l for l in L[a:k + 1] if code(l)][-len(tail):] == tail]
    assert li, ('last', tail)
    z = li[0]
    L.insert(z + 1, '/* DEV:END */')
    L.insert(a, '/* DEV:START */')
body = '\n'.join(L)
o = '"أدوات التجربة",'
if '/* DEV:NAME */' not in body:
    m = re.search(r'\n(\s*)"أدوات التجربة",', body)
    assert m, 'DEV:NAME'
    body = body[:m.start()] + '\n' + m.group(1) + '/* DEV:NAME */ "أدوات التجربة",' + body[m.end():]
io.open(out, 'w', encoding='utf-8').write(body)
print('ok', len(blocks), 'DEV blocks')
