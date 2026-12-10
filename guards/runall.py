# -*- coding: utf-8 -*-
"""الحرّاسُ كلُّهم، واحداً بعد واحد."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
G = ["_smoke", "padtest", "wishtest", "cohtest", "simtest", "plantest",
     "outlooktest", "seasontest", "ranktest", "aftertest", "smalltest",
     "logtest", "readytest", "upgradetest", "stabtest", "layouttest",
     "navtest", "typetest", "subspendtest", "ledgertest", "channeltest",
     "scrolltest", "bkroundtrip", "statefuzz", "centtest", "rangetest", "migtest", "deptest", "invmodel", "invmove", "invhold", "invzak", "panelform", "invtpl", "invcap", "invnotenv", "invkeep", "catgoal", "envmv", "invreset", "invyear", "envlog", "yfold", "wishbuy", "wishlog", "colstay", "typekeep", "logedit", "logback", "bkbeta", "incwhy", "subacct", "analyse", "calctest"]
env = dict(os.environ, PYTHONIOENCODING="utf-8")
bad = []
shaky = []
for g in G:
    p = os.path.join(HERE, g + ".py")
    if not os.path.exists(p):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), g + ".py")
    if not os.path.exists(p):
        print("  ?  %-14s غائب" % g); continue
    def run_once():
        return subprocess.run([sys.executable, p], cwd=HERE, env=env,
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
    r = run_once()
    ok = r.returncode == 0
    flaky = False
    if not ok:
        # سقوطٌ واحدٌ قد يكون ازدحامَ متصفّحاتٍ لا عطباً. يُعاد مرّةً —
        # ويُعلَّم أنّه أُعيد، فالسويّةُ التي تُخفي تذبذبَها تُعلّم تجاهلَها.
        r2 = run_once()
        if r2.returncode == 0:
            ok = True; flaky = True; r = r2
    tail = [l for l in (r.stdout or "").strip().splitlines() if l.strip()][-1:]
    if not ok: bad.append(g)
    print("  %s %-14s %s%s" % ("✔" if ok else "✗", g,
                               "⟳ " if flaky else "",
                               (tail[0][:94] if tail else "")))
    if flaky: shaky.append(g)
print()
print("النتيجة: " + ("الحرّاسُ خضر" if not bad else "سقط: " + " · ".join(bad)))
if shaky:
    print("تذبذب (مرّ بإعادة): " + " · ".join(shaky))
sys.exit(0 if not bad else 1)
