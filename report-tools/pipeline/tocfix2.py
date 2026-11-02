import sys, os, re
sys.path.insert(0,os.path.dirname(__file__)); sys.path.insert(0,'report-tools/lib')
from tocdelta import pages_norm, heading_pages
from docxlib import open_doc, iter_body

ENDNUM = re.compile(r'^(.*?)(\t\s*)?(\d+)\s*$', re.S)

def toc_end(ps):
    last=0
    for i,t in enumerate(ps):
        if '.....' in t[:500]: last=i
    return last+1

def split_entry(text):
    m = ENDNUM.match(text)
    head = m.group(1).rstrip()
    page = int(m.group(3))
    return head, page

def set_page(p, newp):
    runs = [r for r in p.runs if r.text]
    last = runs[-1]
    t = last.text
    m = re.search(r'\d+\s*$', t)
    if m and m.start() > 0:
        last.text = t[:m.start()] + str(newp)
        return True
    if m and m.start() == 0:
        # 纯数字 run：看前一个 run 是否以 tab 结尾
        prev = runs[-2] if len(runs) >= 2 else None
        if prev is not None and prev.text.endswith('\t'):
            last.text = str(newp); return True
        # tab 与数字在同一 run
        last.text = '\t' + str(newp); return True
    return False

def fix(src, out, orig_lo, new_pdf, word_pdf, report=False):
    d = open_doc(src)
    rows = [o for k,o in iter_body(d) if k=='p' and '\t' in o.text]
    ent = [split_entry(o.text) for o in rows]
    pw=pages_norm(word_pdf); po=pages_norm(orig_lo); pn=pages_norm(new_pdf)
    hw=heading_pages(pw,[h for h,_ in ent],toc_end(pw))
    ho=heading_pages(po,[h for h,_ in ent],toc_end(po))
    hn=heading_pages(pn,[h for h,_ in ent],toc_end(pn))
    changed=0; detail=[]
    for p,(h,w),a,b,c in zip(rows,ent,hw,ho,hn):
        newp = w + (c-b) if (b and c) else w
        detail.append((h,w,a,b,c,newp))
        if newp != w:
            set_page(p,newp); changed+=1
    d.save(out); print(f'  {os.path.basename(out)} 更新 {changed}/{len(rows)}')
    if report:
        for r in detail:
            if r[1]!=r[5]: print('    ',r)
