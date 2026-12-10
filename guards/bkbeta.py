# -*- coding: utf-8 -*-
"""دورةُ النسخ الاحتياطيّ في **قناة التجربة**.

كان `bkroundtrip` يقرأ `index.html` بالاسم الصريح ويكتب في مفتاح
الحيّة، فكان يختبر الحيّةَ وحدَها مهما وُجّه — وبقيت دورةُ النسخ في
التجربة بلا حارسٍ وفيها خمسةَ عشرَ تغييراً.

فصار يتبع قناتَه مصدراً ومفتاحَ تخزين، وهذا يُشغّله على التجربة.
"""
import os
import subprocess
import _sar  # رمز الريال داخل المبالغ يُنزع من خرج المتصفّح قبل القراءة
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, 'bkroundtrip.py')
if not os.path.exists(p):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bkroundtrip.py')
env = dict(os.environ, PYTHONIOENCODING='utf-8',
           BK_SRC=os.environ.get('BB_SRC', 'beta/index.html'))
r = subprocess.run([sys.executable, p], cwd=HERE, env=env,
                   capture_output=True, text=True,
                   encoding='utf-8', errors='replace')
print((r.stdout or '').rstrip())
sys.exit(r.returncode)
