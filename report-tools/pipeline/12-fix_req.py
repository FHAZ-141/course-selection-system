import sys, re
sys.path.insert(0,'report-tools/lib')
from docxlib import open_doc, iter_body

d=open_doc('/tmp/1-需求报告.new2.docx')
EDITS=[
 ("候补入队与补位的时序见 图11、图12；本节不再重复绘图。",
  "候补入队与补位的时序见 图11、图12；补位环节的判定顺序、跳过与名额留空处理见图15。"),
 ("连接质量徽标属于界面状态提示，不涉及时序，未单独绘图。",
  "连接质量徽标属于界面状态提示而非时序交互，其状态划分与迁移关系见图20。"),
]
hit=0
for kind,obj in iter_body(d):
    if kind!='p': continue
    for old,new in EDITS:
        if obj.text.strip()==old:
            obj.runs[0].text=new
            for r in obj.runs[1:]: r._r.getparent().remove(r._r)
            hit+=1
print('替换',hit,'条')
d.save('/tmp/1-需求报告.new3.docx')
