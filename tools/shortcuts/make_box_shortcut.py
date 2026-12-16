# -*- coding: utf-8 -*-
"""يبني «مصروف-صندوق» بطابورٍ لما ينقطع النت (غير موقّع).
python3 make_box_shortcut.py out.shortcut [URL]
بعدها: shortcuts sign -m anyone -i out.shortcut -o signed.shortcut
التدفّق:
  0 Text ← Shortcut Input · 1 Match Text (حرفٌ غير فراغ؛ نصٌّ فاضٍ ما يُسجَّل)
  2 If Matches has any value → 3 Format Date (Current Date, ISO 8601 بوقت)
  3 Append to Text File «masrouf-queue.txt» في مجلّد Shortcuts:  ␞<الوقت>\\n<الرسالة>
  4 End If
  5 Get File «masrouf-queue.txt» (بلا خطأ لو ما وُجد)
  6 If File has any value → 7 Text ← File
  8 Get Contents of URL (POST JSON t=النصّ) ← سؤال الاستيراد: رابط الصندوق
     بلا نت: يتوقّف الاختصار هنا ويبقى الطابور كما هو للمرّة الجاية
  9 If Contents contains "ok":true → 10 Delete File (بلا تأكيد) · 11 End If
  12 End If
"""
import plistlib, sys, uuid
U = lambda: str(uuid.uuid4()).upper()
FILE = "masrouf-queue.txt"
SEP = "␞"

def out(uid, name): return {"Type": "ActionOutput", "OutputUUID": uid, "OutputName": name}
def tok(s, atts):
    return {"Value": {"string": s, "attachmentsByRange": atts}, "WFSerializationType": "WFTextTokenString"}
def one(att): return tok("￼", {"{0, 1}": att})
def var(att): return {"Type": "Variable", "Variable": {"Value": att, "WFSerializationType": "WFTextTokenAttachment"}}
def att(a): return {"Value": a, "WFSerializationType": "WFTextTokenAttachment"}
def act(i, **p): return {"WFWorkflowActionIdentifier": "is.workflow.actions." + i, "WFWorkflowActionParameters": p}

uT, uM, uD, uF, uQ, uR, uA = U(), U(), U(), U(), U(), U(), U()
g1, g2, g3 = U(), U(), U()
url = sys.argv[2] if len(sys.argv) > 2 else ""
A = [
  act("gettext", UUID=uT, WFTextActionText=one({"Type": "ExtensionInput"})),
  act("text.match", UUID=uM, WFMatchTextPattern=r"\S", text=one(out(uT, "Text"))),
  act("conditional", GroupingIdentifier=g1, WFControlFlowMode=0, WFCondition=100, WFInput=var(out(uM, "Matches"))),
  act("format.date", UUID=uD, WFDateFormatStyle="ISO 8601", WFISO8601IncludeTime=True,
      WFDate=one({"Type": "CurrentDate"})),
  act("file.append", WFFilePath=FILE, WFAppendOnNewLine=True,
      WFInput=tok(SEP + "￼\n￼", {"{1, 1}": out(uD, "Formatted Date"), "{3, 1}": out(uT, "Text")})),
  act("conditional", GroupingIdentifier=g1, WFControlFlowMode=2),
  act("documentpicker.open", UUID=uF, WFGetFilePath=FILE, WFShowFilePicker=False, WFFileErrorIfNotFound=False),
  act("conditional", GroupingIdentifier=g2, WFControlFlowMode=0, WFCondition=100, WFInput=var(out(uF, "File"))),
  act("gettext", UUID=uQ, WFTextActionText=one(out(uF, "File"))),
  act("downloadurl", UUID=uR, WFURL=url, WFHTTPMethod="POST", WFHTTPBodyType="JSON", ShowHeaders=False,
      WFJSONValues={"Value": {"WFDictionaryFieldValueItems": [
          {"WFItemType": 0, "WFKey": tok("t", {}), "WFValue": one(out(uQ, "Text"))}]},
          "WFSerializationType": "WFDictionaryFieldValue"}),
  act("gettext", UUID=uA, WFTextActionText=one(out(uR, "Contents of URL"))),
  act("conditional", GroupingIdentifier=g3, WFControlFlowMode=0, WFCondition=99,
      WFConditionalActionString='"ok":true', WFInput=var(out(uA, "Text"))),
  act("file.delete", WFInput=att(out(uF, "File")), WFDeleteFileConfirmDeletion=False),
  act("conditional", GroupingIdentifier=g3, WFControlFlowMode=2),
  act("conditional", GroupingIdentifier=g2, WFControlFlowMode=2),
]
wf = {
  "WFWorkflowActions": A,
  "WFWorkflowClientVersion": "2302.0.4",
  "WFWorkflowHasShortcutInputVariables": True,
  "WFWorkflowIcon": {"WFWorkflowIconGlyphNumber": 59511, "WFWorkflowIconStartColor": 463140863},
  "WFWorkflowImportQuestions": [] if url else [{"ActionIndex": 9, "Category": "Parameter", "DefaultValue": "",
      "ParameterKey": "WFURL", "Text": "الصق رابط صندوق مصروف كاملاً (ينتهي بـ ?k= والمفتاح)"}],
  "WFWorkflowInputContentItemClasses": ["WFStringContentItem"],
  "WFWorkflowMinimumClientVersion": 900, "WFWorkflowMinimumClientVersionString": "900",
  "WFWorkflowTypes": [],
}
plistlib.dump(wf, open(sys.argv[1], "wb"), fmt=plistlib.FMT_BINARY)
print("wrote", sys.argv[1], len(A), "actions")
