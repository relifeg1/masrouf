# -*- coding: utf-8 -*-
"""شاشةُ الخطة: أتبقى في موضعك بعد كلّ رقمٍ تُدخله؟

يُفتح جهازٌ فيه خطةٌ طويلة، ويُنزَل إلى أسفلها، ثمّ يُكتب رقمٌ في بندٍ
هناك كما يفعل صاحبُه. والسؤال واحد: أين صار التمرير؟

ويُقاس على نسختين معاً — المنشورة اليوم والمبنيّة الآن — فيُرى الفرق
لا يُدَّعى.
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

idx = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
blank = json.loads(PAT.search(idx).group(1))

NOW = int(time.time() * 1000)
st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW,
           'income': {'salary': 14000, 'extra': 0}})
for c in st['cats']:
    c['p'] = 300
    c['at'] = NOW
st['months'] = {'2026-08': {'items': [], 'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body style="margin:0"><script>
try{ localStorage.setItem("khettati_v3", %SEED%); }catch(e){}
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:900px;height:700px;border:0"; fr.src="%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var w=fr.contentWindow, d=fr.contentDocument, i=0, log=[];
  function q(s){ return d.querySelector(s); }
  function yy(){ return Math.round(w.pageYOffset || d.documentElement.scrollTop || 0); }
  /* من يحرّك الشاشة؟ يُسجَّل كلُّ نداءٍ يقدر على ذلك */
  var ev=[];
  try{ var st0=w.scrollTo;
    w.scrollTo=function(){ ev.push("scrollTo("+[].slice.call(arguments).join(",")+") @"+yy());
      return st0.apply(w,arguments); }; }catch(e){}
  try{ var f0=w.HTMLElement.prototype.focus;
    w.HTMLElement.prototype.focus=function(o){
      ev.push("focus("+((o&&o.preventScroll)?"preventScroll":"-")+") "+(this.id||this.tagName)+" @"+yy());
      return f0.apply(this,arguments); }; }catch(e){}
  try{ var si0=w.Element.prototype.scrollIntoView;
    w.Element.prototype.scrollIntoView=function(){ ev.push("scrollIntoView "+(this.id||this.tagName));
      return si0.apply(this,arguments); }; }catch(e){}
  var before = 0;
  var S=[
    function(){ var t=q('[data-tab="plan"]'); log.push("تبويب الخطة:"+!!t); if(t) t.click(); },
    function(){
      var h = Math.max(d.body.scrollHeight, d.documentElement.scrollHeight);
      log.push("طول الصفحة:" + h);
      w.scrollTo(0, Math.max(0, h - 750));
    },
    function(){ before = yy(); log.push("قبل الإدخال:" + before); },
    function(){
      /* حقلٌ في جسم الخطة لا في ترويستها — كما يفعل من يسجّل بنداً */
      var all = [].slice.call(d.querySelectorAll("input"));
      var vis = all.filter(function(e){
        var r = e.getBoundingClientRect();
        return r.width > 20 && e.id !== "wext" && e.id !== "wsal";
      });
      log.push("حقول:" + all.length + " صالح:" + vis.length);
      var el = vis[vis.length - 1];
      if(!el){ log.push("لا حقل"); return; }
      log.push("الحقل:" + (el.id || el.className || el.name) + " @" + Math.round(el.getBoundingClientRect().top));
      el.focus({ preventScroll: true });
      el.value = "450";
      el.dispatchEvent(new w.Event("input", { bubbles: true }));
      ev.push("— بعد input: " + yy());
      el.dispatchEvent(new w.Event("change", { bubbles: true }));
      ev.push("— بعد change: " + yy());
      el.dispatchEvent(new w.FocusEvent("blur", { bubbles: false }));
      ev.push("— بعد blur: " + yy());
    },
    function(){ ev.push("— بعد 1.4ث: " + yy()); },
    function(){ ev.push("— بعد 2.8ث: " + yy()); },
    function(){ ev.push("— بعد 4.2ث: " + yy()); },
    function(){
      var after = yy();
      log.push("قبل=" + before + " بعد=" + after);
      document.title="S:"+JSON.stringify({ log:log, ev:ev.slice(-16) });
    }
  ];
  (function t(){ if(i>=S.length) return;
    try{ S[i++](); }catch(e){ log.push("ERR:"+e.message); }
    setTimeout(t, 1400); })();
};
</script></body>"""


def run(src, prof):
    io.open(os.path.join(ROOT, '_sc.html'), 'w', encoding='utf-8').write(
        PAGE.replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
            .replace('%SRC%', src))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox', '--virtual-time-budget=60000',
         '--user-data-dir=' + os.path.abspath(prof), '--window-size=1000,800',
         '--dump-dom', BASE + '/_sc.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'<title>S:(.*?)</title>', r.stdout, re.S)
    return json.loads(m.group(1)) if m else {'log': ['لا عنوان :: ' + r.stdout[-160:]]}


ST = str(int(time.time()))

# النسخة المنشورة اليوم — للمقارنة
import urllib.request
try:
    old = urllib.request.urlopen(
        'https://relifeg1.github.io/masrouf/index.html').read().decode('utf-8')
    io.open(os.path.join(ROOT, '_old.html'), 'w', encoding='utf-8').write(old)
    a = run('./_old.html', '_sc1_' + ST)
    print('المنشورة اليوم:')
    print('  ' + ' · '.join(a['log']))
except Exception as e:
    print('تعذّر جلب المنشورة: %s' % e)

b = run('./index.html', '_sc2_' + ST)
print('المبنيّة الآن:')
print('  ' + ' · '.join(b['log']))

for f in ('_sc.html', '_old.html'):
    try:
        os.remove(os.path.join(ROOT, f))
    except OSError:
        pass
