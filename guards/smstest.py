# -*- coding: utf-8 -*-
"""حارس رسائل البنوك: كلّ عيّنةٍ في sms_samples.txt تُقرأ بمحلّل المصدر
ويُقارن ما خرج بما يُنتظر. لا متصفّح: يقصّ كتلة SMS من src/masrouf.html
ويشغّلها بـ node.

  python3 guards/smstest.py              يفحص العيّنات
  python3 guards/smstest.py --show F     يعرض قراءة كلّ رسالةٍ في F (ملفّ مُصدَّر)
"""
import io, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('MASROUF_ROOT', os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'src', 'masrouf.html')

def blocks(path):
    out, raw, exp = [], [], None
    def flush():
        if raw:
            out.append(('\n'.join(raw).strip(), exp))
    for ln in io.open(path, encoding='utf-8').read().split('\n'):
        if ln.strip() == '---':
            flush(); raw, exp = [], None
        elif ln.startswith('>>>'):
            exp = json.loads(ln[3:].strip())
        elif ln.startswith('#'):
            continue
        else:
            raw.append(ln)
    flush()
    return [b for b in out if b[0]]

def parse_all(texts):
    src = io.open(SRC, encoding='utf-8').read()
    a = src.index('var SMS = (function(){')
    b = src.index('})();', a) + 5
    js = (src[a:b] + '\nvar T = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));'
          '\nprocess.stdout.write(JSON.stringify(T.map(function(t){ return SMS.parse(t); })));')
    d = tempfile.mkdtemp()
    jp, tp = os.path.join(d, 'p.js'), os.path.join(d, 't.json')
    io.open(jp, 'w', encoding='utf-8').write(js)
    io.open(tp, 'w', encoding='utf-8').write(json.dumps(texts, ensure_ascii=False))
    r = subprocess.run(['node', jp, tp], capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        raise SystemExit(r.stderr)
    return json.loads(r.stdout)

def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--show':
        B = blocks(sys.argv[2])
        for (t, _), r in zip(B, parse_all([t for t, _ in B])):
            print('---\n' + t + '\n=> ' + json.dumps(r, ensure_ascii=False))
        return
    B = blocks(os.path.join(HERE, 'sms_samples.txt'))
    R = parse_all([t for t, _ in B])
    bad = 0
    for (t, exp), r in zip(B, R):
        if exp is None:
            continue
        got = dict(r)
        if got.get('date'):
            got['day'] = got['date'][:10]
        miss = ['%s: انتظرتُ %r ووجدت %r' % (k, v, got.get(k))
                for k, v in exp.items() if got.get(k) != v]
        if miss:
            bad += 1
            print('✗ ' + t.split('\n')[0])
            for m in miss:
                print('    ' + m)
    print('%d عيّنة · %s' % (len(B), 'كلّها سليمة' if not bad else '%d فشلت' % bad))
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
