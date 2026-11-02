import sys, re, json
sys.path.insert(0,'report-tools/lib')
from pypdf import PdfReader

def pages_norm(pdf):
    r = PdfReader(pdf)
    return [re.sub(r'\s+', '', (p.extract_text() or '')) for p in r.pages]

def heading_pages(pages, heads, start_page=0):
    out=[]; cur=start_page
    for h in heads:
        key=re.sub(r'\s+','',h)
        found=None
        for i in range(cur, len(pages)):
            if key and key in pages[i]:
                found=i; break
        if found is None:
            out.append(None)
        else:
            out.append(found+1); cur=found
    return out
