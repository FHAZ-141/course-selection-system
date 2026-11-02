#!/bin/bash
set -e
# 在仓库根目录执行；也可在任意位置调用，脚本会自行定位到仓库根
cd "$(dirname "$0")/../.."
for it in 1 2 3; do
  rm -rf /tmp/iter/pdf
  HOME=/tmp/fchome XDG_CONFIG_HOME=/tmp/fchome/.config timeout 400 /tmp/loopt/opt/libreoffice25.8/program/soffice --headless --norestore --convert-to pdf --outdir /tmp/iter/pdf /tmp/iter/*.docx >/dev/null 2>&1
  echo "--- iter $it"
  PYTHONPATH=/tmp/pydeps:report-tools/pipeline:report-tools/lib python3 - <<'PY'
import sys; sys.path.insert(0,'report-tools/pipeline')
from tocfix2 import split_entry, toc_end, set_page
from tocdelta import pages_norm, heading_pages
from docxlib import open_doc, iter_body
tot=0
for name in ['1-需求报告','2-设计报告','3-测试报告']:
    f='/tmp/iter/%s.docx'%name
    d=open_doc(f)
    rows=[o for k,o in iter_body(d) if k=='p' and '\t' in o.text]
    ent=[split_entry(o.text) for o in rows]
    p=pages_norm('/tmp/iter/pdf/%s.pdf'%name); h=heading_pages(p,[x for x,_ in ent],toc_end(p))
    ch=0
    for o,(x,a),b in zip(rows,ent,h):
        if b and b!=a: set_page(o,b); ch+=1
    if ch: d.save(f)
    print(f'  {name}: 页{len(p)} 条{len(ent)} 需修正{ch}')
    tot+=ch
print('   TOTAL_FIX',tot)
PY
done
