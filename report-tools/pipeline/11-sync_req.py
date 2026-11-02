import sys, re
sys.path.insert(0,'report-tools/lib')
from docxlib import open_doc, iter_body
from report_edit import replace_text

d=open_doc('/tmp/1-需求报告.new.docx')

# 旧号 -> 新号（新图插在 1、15、20 位置）
MAP={1:2,2:3,3:4,4:5,5:6,6:7,7:8,8:9,9:10,10:11,11:12,12:13,13:14,14:16,15:17,16:18,17:19,18:21}

def sync(t):
    # 先按"图N"带空格/不带空格统一处理，从大到小替换
    out=t
    for old in sorted(MAP, reverse=True):
        new=MAP[old]
        out=re.sub(r'图\s*%d(?=\D|$)'%old, '图%d'%new, out)
    return out

n=0
for kind,obj in iter_body(d):
    if kind!='p': continue
    t=obj.text
    if '图' not in t: continue
    if re.match(r'^图\s*\d+\s+\S', t.strip()):   # 图题本身已重排，跳过
        continue
    if not re.search(r'图\s*\d', t): continue
    nt=sync(t)
    if nt!=t:
        obj.runs[0].text=nt
        for r in obj.runs[1:]: r._r.getparent().remove(r._r)
        n+=1
        print('改:', t.strip()[:90], ' ->  ', nt.strip()[:90])
print('共改', n, '处')
d.save('/tmp/1-需求报告.new2.docx')
