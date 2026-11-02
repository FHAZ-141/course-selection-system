import re, sys
sys.path.insert(0,'report-tools/lib')
from docxlib import open_doc, iter_body
from report_edit import set_outline_level
NUM = re.compile(r'^(\d+(?:\.\d+)*)\s+\S')

def apply(path, out):
    d = open_doc(path); n={0:0,1:0,2:0}
    for k,o in iter_body(d):
        if k!='p': continue
        t=o.text.strip()
        if '\t' in o.text or t.startswith('图 ') or t.startswith('表 '): continue
        m=NUM.match(t)
        if not m: continue
        sz=[r.font.size.pt for r in o.runs if r.font.size]
        bd=any(r.font.bold for r in o.runs)
        if not sz or max(sz) < 12.4 or not bd: continue
        lv = min(m.group(1).count('.'), 2)
        set_outline_level(o, lv); n[lv]+=1
    d.save(out); print(out, n)
apply('/tmp/2-设计报告.new.docx','/tmp/2-设计报告.new2.docx')
apply('/tmp/3-测试报告.new.docx','/tmp/3-测试报告.new2.docx')
