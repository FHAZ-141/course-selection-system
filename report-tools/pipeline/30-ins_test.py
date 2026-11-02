import sys
sys.path.insert(0,'report-tools/lib')
from docxlib import open_doc, iter_body
from report_edit import insert_figure_after, renumber_figures, replace_text

SRC='课程报告/3-测试报告.docx'; PNG='report-tools/figures/png/'
d=open_doc(SRC)

def anchor_before(heading_exact, skip_heading=True):
    b=list(iter_body(d))
    i=[k for k,(kk,o) in enumerate(b) if kk=='p' and o.text.strip()==heading_exact][0]
    j=i-1
    while j>0 and b[j][0]!='p':
        j-=1
    return b[j][1]

INS=[
 ('3 目标系统性能需求',      't1-trace.png',       '图0  需求—用例—断言追溯矩阵'),
 ('5.1 测试环境',            't5-layers.png',      '图0  测试分层与 118 项断言构成'),
 ('5.2 单元测试',            't2-env.png',         '图0  测试环境与执行拓扑'),
 ('5.3 集成测试',            't3-decision.png',    '图0  时间冲突三条件判定决策树'),
 ('5.4 系统测试',            't4-concurrency.png', '图0  10 人抢 3 个名额的并发事务时序'),
 ('表 61  并发选课分布（10 人抢容量 3）', 't6-perf.png',  '图0  关键接口响应时间实测（p50/p90/p99）'),
 ('7 其他测试结果',          't7-concurrency.png', '图0  并发选课结果分布对比'),
 ('表 63  未覆盖项与改进建议','t8-defects.png',     '图0  已修复缺陷的根因分布'),
]
for head, png, cap in INS:
    a=anchor_before(head)
    insert_figure_after(d, a, PNG+png, cap)
    print('插入', png, '于', head, '前')

# 正文引用同步
for k,o in list(iter_body(d)):
    if k!='p': continue
    t=o.text
    if '并与 D1 的验收标准逐条对应。' in t:
        replace_text(o,'并与 D1 的验收标准逐条对应。','并与 D1 的验收标准逐条对应；需求、用例与断言之间的对应关系见图 2。')
    elif '加 SELECT ... FOR UPDATE 后恢复为 3 选中。' in t:
        replace_text(o,'加 SELECT ... FOR UPDATE 后恢复为 3 选中。','加 SELECT ... FOR UPDATE 后恢复为 3 选中；三种情形下的结果分布对比见图 8。')
    elif t.strip()=='5 功能测试报告':
        pass

for old,new,rest in renumber_figures(d, style='space'):
    print(f'  图{new}  {rest}')
d.save('/tmp/3-测试报告.new.docx')
