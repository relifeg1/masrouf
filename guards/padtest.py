# -*- coding: utf-8 -*-
"""حارسُ الحواف: ألا يلتصق نصٌّ بحافّة بطاقة.

عيبٌ لا تكشفه الاختبارات السلوكيّة ولا الفحصُ الساكن: الشيفرةُ صحيحةٌ
والسلوكُ صحيح، والنصُّ ملتصقٌ بالحافّة فيُقرأ بمشقّة. وقد وقع مرّتين
حين بُنيت كتلةٌ بلا حشوٍ جانبيّ داخل بطاقةٍ بلا حشو.

فيُقاس: كلُّ عقدةِ نصٍّ في كلّ بطاقةٍ في كلّ شاشة، ويُحسب بعدُها عن
حافّتَي بطاقتها. فإن قلّ عن أحدَ عشرَ بكسلاً سُمّي موضعُه وفشل الحارس.

ويُستثنى أمران لا يدلّان على خلل:
  · ما كان في وعاءٍ يُمرَّر أفقياً — فحافّتُه ليست حافّةَ البطاقة
  · ما كان رموزاً تعبيريّةً وحدَها — فنطاقُها يفيض عن مربّعها في القياس
    ولا يفيض في الرؤية

ويُقاس بعرضين: عريضٍ حيث تنقسم البطاقةُ عمودين، وضيّقٍ حيث تعود عموداً.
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
SRC = os.environ.get('PD_SRC', 'beta/index.html')
KEY = 'khettati_v3_beta' if 'beta' in SRC else 'khettati_v3'
PAT = re.compile(r'<script id="app-state" type="application/json">(.*?)</script>', re.S)
MIN = 11

blank = json.loads(PAT.search(
    io.open(os.path.join(ROOT, SRC), encoding='utf-8').read()).group(1))
NOW = int(time.time() * 1000)
CURM = time.strftime('%Y-%m')

st = json.loads(json.dumps(blank))
st.update({'onboard': True, 'savedAt': NOW, 'setAt': NOW, 'planFrom': CURM,
           'income': {'salary': 10000, 'extra': 0}, 'invest': [],
           'goals': [{'id': 'g1', 'n': 'الطوارئ', 'e': '\U0001F6DF', 'c': '#0F7355',
                      'mode': 'fixed', 'target': 60000, 'mult': 1, 'saved': 1500,
                      'm': 800, 'date': '', 'arch': False}]})
for c in st['cats']:
    c['p'] = 0
    c['at'] = NOW
    c['hidden'] = True
    c['subs'] = []
c0, c1 = st['cats'][0], st['cats'][1]
c0.update({'hidden': False, 'n': 'معيشة', 'p': 3000, 't': 'var'})
c1.update({'hidden': False, 'n': 'اشتراكات', 'p': 400, 't': 'fix',
           'subs': [{'id': 's1', 'n': 'أبل', 'p': 40, 't': 'fix'}]})
st['wish'] = [
    {'id': 'w1', 'n': 'سمّاعة', 'e': '\U0001F3A7', 'price': 300, 'imp': 4,
     'kind': 'elec', 'bought': False, 'at': NOW, 'wait': 50,
     'px': [{'v': 340, 'd': CURM + '-01', 's': 'متجر'}]},
    {'id': 'w2', 'n': 'حاسوب', 'e': '\U0001F4BB', 'price': 9000, 'imp': 2,
     'bought': False, 'at': NOW - 80 * 86400000, 'goal': 'g1'},
    {'id': 'w3', 'n': 'رحلة', 'e': '✈️', 'price': 4000, 'imp': 3,
     'bought': False, 'at': NOW - 40 * 86400000},
    {'id': 'w4', 'n': 'كرسي', 'e': '\U0001FA91', 'price': 700, 'imp': 5,
     'bought': True, 'bm': CURM, 'paid': 700,
     'at': NOW - 90 * 86400000, 'bat': NOW - 45 * 86400000},
]
st['months'] = {CURM: {'items': [{'id': 'x1', 'c': c0['k'], 'a': 500, 't': 'صرف',
                                  'd': CURM + '-03'}],
                       'dist': {}, 'distAt': NOW, 'setup': True}}

PAGE = """<!doctype html><meta charset="utf-8"><body><script>
try{ localStorage.setItem(%KEY%, %SEED%); }catch(e){}
var W = %W%;
var once=false, fr=document.createElement("iframe");
fr.style.cssText="width:"+W+"px;height:2200px;border:0"; fr.src="./%SRC%";
document.body.appendChild(fr);
fr.onload=function(){
  if(once) return; once=true;
  var d=fr.contentDocument, L=[], TABS=["dash","plan","wish","env","spend","rep","year"];
  function scan(tab){
    var boxes=d.querySelectorAll("#root .card, #root .qinc, #root .kpi");
    [].slice.call(boxes).forEach(function(c){
      var cb=c.getBoundingClientRect();
      var w=d.createTreeWalker(c, 4, null, false), n;
      while((n=w.nextNode())){
        var t=(n.textContent||"").trim();
        if(!t) continue;
        /* رموزٌ وحدَها: نطاقُها يفيض عن مربّعها في القياس لا في الرؤية */
        if(!/[0-9\\u0600-\\u06FFa-zA-Z]/.test(t)) continue;
        /* ما كان في وعاءٍ يُمرَّر أفقياً فحافّتُه ليست حافّةَ البطاقة */
        var sc=false, e2=n.parentElement;
        while(e2 && e2 !== c){
          var ov=fr.contentWindow.getComputedStyle(e2).overflowX;
          if(ov === "auto" || ov === "scroll"){ sc=true; break; }
          e2=e2.parentElement;
        }
        if(sc) continue;
        var rg=d.createRange(); rg.selectNodeContents(n);
        var b=rg.getBoundingClientRect();
        if(b.width<3 || b.height<3) continue;
        var l=Math.round(b.left-cb.left), r=Math.round(cb.right-b.right);
        if(l<%MIN% || r<%MIN%)
          L.push(tab+" · "+(n.parentElement.className||n.parentElement.tagName)
                 .toString().slice(0,18)+" · يمين="+r+" يسار="+l+" · "+t.slice(0,20));
      }
      /* والأزرارُ والحقول: تُقاس بحوافّها الأربع — فالزرُّ الملتصقُ
         بالحافّة يُرى قبل النصّ. */
      [].slice.call(c.querySelectorAll("button,input,select")).forEach(function(e){
        var cs=fr.contentWindow.getComputedStyle(e);
        /* ثلاثةٌ تُستثنى لأنّها ملتصقةٌ بالقصد لا بالسهو:
           المطلقُ الموضع (زرُّ إغلاقٍ في زاوية)، والمربّعُ الزوايا
           (لوحٌ يملأ البطاقة كأرباع شاشة الخطة)، وما في وعاءٍ يُمرَّر. */
        if(cs.position === "absolute" || cs.position === "fixed") return;
        if(cs.borderTopLeftRadius === "0px") return;
        var p2=e.parentElement, insc=false;
        while(p2 && p2 !== c){
          var o2=fr.contentWindow.getComputedStyle(p2).overflowX;
          if(o2 === "auto" || o2 === "scroll"){ insc=true; break; }
          p2=p2.parentElement;
        }
        if(insc) return;
        var q=e.getBoundingClientRect();
        if(q.width<5 || q.height<5) return;
        var l=Math.round(q.left-cb.left), r=Math.round(cb.right-q.right);
        var t2=Math.round(q.top-cb.top), b2=Math.round(cb.bottom-q.bottom);
        if(l<%MIN% || r<%MIN% || t2<7 || b2<7)
          L.push(tab+" · زرّ "+(e.className||e.tagName).toString().slice(0,16)
                 +" «"+((e.textContent||e.placeholder||"").trim().slice(0,12))
                 +"» · يمين="+r+" يسار="+l+" أعلى="+t2+" أسفل="+b2);
      });
    });
  }
  var i=0;
  (function step(){
    if(i>=TABS.length){ document.title="D:"+JSON.stringify(L); return; }
    var t=TABS[i++], b=d.querySelector('[data-tab="'+t+'"]');
    if(b) b.click();
    setTimeout(function(){
      /* تُفتح أوّلُ أمنيةٍ ليُقاس ما بداخلها */
      if(t==="wish"){ var x=d.querySelector("[data-wsel]"); if(x) x.click(); }
      setTimeout(function(){ try{ scan(t); }catch(e){ L.push("ERR:"+e.message); } step(); }, 700);
    }, 700);
  })();
};
</script></body>"""


def run(width):
    io.open(os.path.join(ROOT, '_pd.html'), 'w', encoding='utf-8').write(
        PAGE.replace('%KEY%', json.dumps(KEY))
            .replace('%SEED%', json.dumps(json.dumps(st, ensure_ascii=False)))
            .replace('%SRC%', SRC).replace('%W%', str(width))
            .replace('%MIN%', str(MIN)))
    r = subprocess.run(
        [CH, '--headless', '--disable-gpu', '--no-sandbox',
         '--virtual-time-budget=70000',
         '--user-data-dir=' + os.path.abspath('_pd_%d' % int(time.time())),
         '--window-size=%d,2200' % (width + 60), '--dump-dom', BASE + '/_pd.html'],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'<title>D:(.*?)</title>', r.stdout, re.S)
    try:
        os.remove(os.path.join(ROOT, '_pd.html'))
    except OSError:
        pass
    if not m:
        raise SystemExit('لا عنوان :: ' + r.stdout[-220:])
    return json.loads(m.group(1))


bad = []
for w in (1180, 420):
    L = run(w)
    print('  عرض %d: %s' % (w, 'لا التصاق' if not L else str(len(L)) + ' موضعاً'))
    for x in L[:12]:
        print('     ' + x)
    bad += L
print()
print('النتيجة: ' + ('سليم' if not bad else 'نصٌّ ملتصقٌ بالحافّة في %d موضعاً' % len(bad)))
raise SystemExit(0 if not bad else 1)
