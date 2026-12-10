# -*- coding: utf-8 -*-
"""حارسُ الحساب: أتعطي الدوالُّ التي تحسب المالَ الرقمَ الصحيح — لا الرقمَ المعقول؟

الحرّاسُ الأخرى تقيس الواجهةَ والسلوك. وهذه المغالطاتُ لا تُرى في واجهة:
رقمٌ معقولٌ مبنيٌّ على مفهومٍ خاطئ. وُجد منها خمسَ عشرةَ في مراجعة ٣٠
أكتوبر ٢٠٢٦ وصُحّحت — وهذا الحارسُ يمنع عودتها.

يُبنى من البناء نفسِه نسخةٌ فيها مقبضٌ داخل الإغلاق (لا تُنشر)، وتُبنى
لكلّ حالةٍ حالتُها في الذاكرة بأرقامٍ معروفة النتيجة، ويُقارن المحسوبُ
بالمنتظَر. والشهورُ نسبيّةٌ إلى الشهر الجاري فلا يشيخ الحارس.
"""
import io
import os
import re
import json
import time
import shutil
import subprocess
import _sar  # رمز الريال داخل المبالغ يُنزع من خرج المتصفّح قبل القراءة

CH = os.environ.get("MASROUF_CHROME", '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'http://127.0.0.1:8825'
SRC = os.environ.get('CT_SRC', 'beta/index.html')

src = io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()
i = src.rfind('})();', 0, src.find('</script>', src.find('id="app-script"')))
assert i > 0, 'لا إغلاقَ في سكربت التطبيق'

TESTS = r'''
(function(){
  var R = [], cur = todayKey();
  function ok(name, got, want){
    var pass = (typeof want === "number") ? Math.abs(got - want) < 0.51 : got === want;
    R.push({ n: name, ok: pass, got: String(got), want: String(want) });
  }
  function reset(){
    state.months = {}; state.goals = []; state.invest = []; state.accts = [];
    state.carryMode = "all"; state.monthStart = 1; state.invCap = null;
    state.income = { salary: 9000, extra: 0 };
    state.cats.forEach(function(c){ c.p = 0; c.hidden = true; c.subs = []; c.t = "var";
      delete c.goal; delete c.end; delete c.full; delete c.every; delete c.pct; delete c.from; delete c.until; });
    state.planFrom = shift(cur, -6);
  }
  function item(mk, ck, a, extra){
    var m = month(mk); var it = { id: "t" + Math.random().toString(36).slice(2, 8), c: ck, a: a, d: mk + "-05" };
    for(var k in (extra || {})) it[k] = extra[k];
    m.items.push(it); return it;
  }
  var C0 = state.cats[0], C1 = state.cats[1], C2 = state.cats[2];

  /* ١ · شهرُ الراتب */
  reset();
  state.monthStart = 10;
  ok("يوم الراتب ١٠: أوّلُ الشهر", mkFirst("2026-03"), "2026-03-10");
  ok("يوم الراتب ١٠: يومُ ١ في نافذته", monthOfDate(mkDay("2026-03", 1)), "2026-03");
  state.monthStart = 27;
  ok("يوم الراتب ٢٧: أوّلُ نوفمبر", mkFirst("2026-11"), "2026-10-27");
  ok("يوم الراتب ٢٧: يومُ ١ في نافذته", monthOfDate(mkDay("2026-11", 1)), "2026-11");
  ok("الشهرُ الجاري يتبع يومَ الراتب", todayKey(), monthOfDate(todayDate()));
  state.monthStart = 1;
  ok("يوم الراتب ١: الشهرُ الجاري شهرُ التقويم", todayKey(), todayDate().slice(0, 7));

  /* ٢ · الترحيلُ لا يبدأ قبل الخطة · وشرحُه هو مشيُه */
  reset();
  C0.hidden = false; C0.p = 700; state.planFrom = shift(cur, -1);
  item(shift(cur, -4), C0.k, 1000); item(shift(cur, -3), C0.k, 1200);
  item(shift(cur, -1), C0.k, 500);
  ok("لا ترحيلَ من شهرٍ قبل الخطة", carryOf(C0, cur), 200);
  var tr = carryTrail(C0, cur);
  ok("شرحُ الرصيد يُختم بالرصيد", tr.length ? tr[tr.length - 1].bal : null, carryOf(C0, cur));

  /* ٣ · الدورةُ تبلغ فاتورتها */
  reset();
  C0.hidden = false; C0.t = "cycle"; C0.full = 1000; C0.every = 12;
  var sum = 0; for(var j = 0; j < 12; j++) sum += linePlan(C0, shift(cur, j), C0.k);
  ok("الدورة: ١٢ شهراً = الفاتورة", sum, 1000);
  ok("الدورة قبل بداية الخطة صفر", linePlan(C0, shift(state.planFrom, -1), C0.k), 0);

  /* ٤ · الفائضُ لا يعدّ الهدفَ مرّتين */
  reset();
  C0.hidden = false; C0.p = 3000; C1.hidden = false; C1.p = 1000;
  state.goals = [{ id: "gT", n: "طوارئ", e: "•", c: "#888", mode: "fixed", target: 50000,
                   mult: 1, saved: 0, m: 0, arch: false }];
  C1.goal = "gT";
  ok("الفائض: هدفٌ يحمله بند", monthSurplus(cur).sur, 9000 - 4000);

  /* ٥ · التراكمُ يعرف العجز */
  reset();
  C0.hidden = false; C0.p = 8500;
  month(shift(cur, 1)).inc = { salary: 7700, extra: 0 };
  var O = outlook(cur, 3);
  ok("التراكم: +٥٠٠ ثمّ −٨٠٠ ثمّ +٥٠٠", O[2].cum, 500);

  /* ٦ · المتوسّطات */
  reset();
  C0.hidden = false; C0.p = 100;
  item(shift(cur, -3), C0.k, 600); item(shift(cur, -2), C1.k, 10); item(shift(cur, -1), C1.k, 10);
  ok("الاقتراح يعدّ أشهرَ الصفر", catAvg(C0.k, 3), 200);
  reset();
  item(shift(cur, -2), C0.k, 3000); item(shift(cur, -1), C0.k, 3000); item(cur, C0.k, 600);
  ok("المتوسّط من أشهرٍ تمّت", avgSpend(), 3000);

  /* ٧ · السحبُ ليس خسارة */
  reset();
  var v = { id: "vT", n: "محفظة", m: 0, hist: {}, mv: [] };
  v.hist[shift(cur, -1)] = 10000; v.hist[cur] = 8000;
  v.mv.push({ t: Date.now(), m: cur, k: "out", a: 2000, n: "" });
  state.invest = [v];
  ok("العائد بعد سحب ٢٠٠٠", monthFactor(v, cur), 1);
  ok("ربحُ الشهر بعد السحب", invGainOf(v, cur), 0);

  /* ٨ · وعاءُ الزكاة يضمّ المحافظ */
  reset();
  state.accts = [{ id: "aT", n: "جاري", bal: 15000, kind: "bank" }];
  state.invest = [{ id: "vZ", n: "صندوق", m: 0, val: 10000, hist: {}, mv: [] }];
  ok("وعاءُ الزكاة: نقدٌ ومحفظة", zakatBase().base, 25000);

  /* ٩ · المتبقي من الأقساط */
  reset();
  C2.hidden = false; C2.t = "inst"; C2.p = 250; C2.end = shift(cur, 5);
  ok("الأقساط قبل الدفع", instRemain(cur), 1500);
  item(cur, C2.k, 250);
  ok("الأقساط بعد دفع قسط الشهر", instRemain(cur), 1250);

  /* ١٠ · الموعدُ بقسط البند */
  reset();
  C1.hidden = false; C1.p = 1000;
  state.goals = [{ id: "gE", n: "هدف", e: "•", c: "#888", mode: "fixed", target: 12000,
                   mult: 1, saved: 0, m: 0, arch: false }];
  C1.goal = "gE";
  /* خطّةُ الشهر الجاري تُعدّ مُدَّخراً لبنده: ١٢٠٠٠ − ١٠٠٠ = ١١٠٠٠ ÷ ١٠٠٠ */
  ok("موعدُ الهدف بقسط بنده", goalEta(state.goals[0]).months, 11);

  /* ١١ · العرض */
  /* صار المبلغُ معزولاً باتّجاهٍ يساريّ ومعه رمزُ الريال: «⁦⃁ −299⁩» — فالعلامةُ
     لصيقةُ الرقم من أوّله داخل العزل، كما كانت بعلامة LRM قبله. */
  ok("السالبُ علامتُه في أوّله", (fmt(-299).charAt(0) === "\u200E" && fmt(-299).charAt(1) === "\u2212")
     || /^\u2066[^\u2069]*\u2212299\u2069$/.test(fmt(-299)), true);
  ok("٣ بنود", arN(3, "بند"), "3 بنود");
  ok("١١ بنداً", arN(11, "بند"), "11 بنداً");
  ok("حسابان", arN(2, "حساب"), "حسابان");
  ok("قناةُ التجربة تعرف نفسها", channel(), /-beta/.test(APP_VERSION) ? "beta" : "");
  return R;
})()
'''

page = src[:i] + 'window.__CT = function(){ return ' + TESTS.strip() + '; };\n' + src[i:]
_tail = page.rfind('</body>')
page = page[:_tail] + page[_tail:].replace('</body>', '<script>setTimeout(function(){var r;try{r=window.__CT();}catch(e){r=[{n:"انهار",ok:false,got:String(e&&e.stack||e),want:""}];}'
                    'var o=document.createElement("pre");o.id="ctout";o.textContent="R:"+JSON.stringify(r)+":R";document.body.appendChild(o);},1500);</script></body>', 1)
io.open(os.path.join(ROOT, os.path.dirname(SRC), '_calc.html'), 'w', encoding='utf-8').write(page)

ud = os.path.abspath('_ct_%d' % int(time.time() * 1000))
r = subprocess.run([CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=20000',
                    '--user-data-dir=' + ud, '--dump-dom',
                    BASE + '/' + os.path.dirname(SRC).replace('\\', '/') + '/_calc.html'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
shutil.rmtree(ud, ignore_errors=True)
try:
    os.remove(os.path.join(ROOT, os.path.dirname(SRC), '_calc.html'))
except OSError:
    pass

# ── القاموس: الكلماتُ التي قرّر صاحبُه تركَها لا تعود إلى ما يقرؤه المستخدم ──
BANNED = ["ظرف", "أظرف", "حساب بند", "حسابات بنودك", "خطتي الشهرية", "سابق +", "سابق −"]
_app = src[src.find('id="app-script"'):]
_terms = []
for _ln in _app.split("\n"):
    _st = _ln.strip()
    if _st.startswith("/*") or _st.startswith("*") or _st.startswith("//"):
        continue
    _code = re.sub(r"/\*.*?\*/", "", _ln)
    for _lit in re.findall(r"'([^'\n]*)'|\"([^\"\n]*)\"", _code):
        _t = _lit[0] or _lit[1]
        for _w in BANNED:
            if _w in _t and "savings" not in _code:
                _terms.append((_w, _t[:60]))
m = re.search(r'<pre id="ctout">R:(.*?):R</pre>', r.stdout, re.S)
if not m:
    print('النتيجة: لا نتيجة — لم يكتمل التحميل')
    raise SystemExit(1)
import html as _h
res = json.loads(_h.unescape(m.group(1)))
res.append({"n": "القاموس: لا «ظرف» ولا «حساب بند» ولا «خطتي الشهرية» في نصوص العرض",
            "ok": not _terms, "got": " · ".join("%s ← %s" % x for x in _terms[:4]) or "لا شيء", "want": "لا شيء"})
bad = [x for x in res if not x['ok']]
for x in res:
    print('  %s %s%s' % ('✔' if x['ok'] else '✗', x['n'],
                         '' if x['ok'] else ' — المحسوب %s والمنتظَر %s' % (x['got'], x['want'])))
print()
print('النتيجة: ' + ('الحسابُ صحيح · %d حالة' % len(res) if not bad else 'سقط %d من %d' % (len(bad), len(res))))
raise SystemExit(1 if bad else 0)
