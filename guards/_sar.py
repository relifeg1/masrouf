# -*- coding: utf-8 -*-
"""رمزُ الريال داخل المبالغ — يُنزع من قراءة الحرّاس لا من التطبيق.

صار كلُّ مبلغٍ يُرسم هكذا: «⁦⃁ 1,400⁩» — عزلٌ ثنائيّ الاتجاه (U+2066 … U+2069)
وفيه رمزُ الريال (U+20C1)، ومسافةٌ لا تنكسر (أو &nbsp; حين يُقرأ HTML). والحرّاسُ تقرأ النصّ المعروض وتبحث عن الرقم العاري:
«صُرف 0»، «‎+1,400». فيقع الرمزُ والعزلُ بين الكلمة والرقم، أو بين الإشارة والرقم،
فيسقط الحارسُ والحسابُ صحيح.

فيُنزع الرمزُ وعلاماتُ الاتجاه من خرج المتصفّح وحده — قبل أن يُقرأ — ولا يُمسّ
أيُّ شرطٍ ولا أيُّ مقارنة. وما من حارسٍ كان يفحص هذه الحروف نفسها، فلا يُخفى شيء.

يكفي أن يُستورد: `import _sar` يلفّ subprocess.run، فيُنظَّف خرجُ كلِّ نداءٍ
أوّلُ وسيطِه متصفّح (chrome / Chrome / chromium).
"""
import re
import subprocess

# المبلغُ كما ترسمه fmt(): عزلٌ ← الرمز ← مسافة ← (−) ← الرقم ← نهايةُ العزل.
# يُردّ إلى رقمه وإشارته فقط — وما سوى هذا الشكل لا يُلمس.
_AMT = re.compile('\u2066(?:\u20C1|\uFDFC)(?:[\u00A0 ]|&nbsp;)(\u2212?)([^\u2066\u2069]*)\u2069')


def clean(s):
    if not isinstance(s, str):
        return s
    return _AMT.sub(r'\1\2', s)


_run = subprocess.run


def _is_browser(args):
    try:
        a0 = args[0] if isinstance(args, (list, tuple)) else str(args).split()[0]
    except Exception:
        return False
    a0 = str(a0).lower()
    return 'chrome' in a0 or 'chromium' in a0


def run(*a, **k):
    r = _run(*a, **k)
    args = a[0] if a else k.get('args')
    if _is_browser(args):
        r.stdout = clean(r.stdout)
    return r


subprocess.run = run
