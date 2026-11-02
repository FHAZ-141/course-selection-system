import sys
sys.path.insert(0,'report-tools/lib')
from docxlib import open_doc, iter_body
from report_edit import insert_figure_after, renumber_figures, replace_text

SRC='课程报告/2-设计报告.docx'; PNG='report-tools/figures/png/'
d=open_doc(SRC)

INS=[
 ('2.4 功能模块清单',   3, 'd2-modules.png',      '图0  子系统与功能模块依赖'),
 ('2.5 分层架构',       5, 'd7-pipeline.png',     '图0  HTTP 请求管道与中间件拦截流程'),
 ('2.6 部署结构',       5, 'd1-deploy.png',       '图0  系统部署结构'),
 ('4.2.1 类设计',       4, 'd3-teacher-class.png','图0  教师端类图'),
 ('4.2.3 交互时序说明', 5, 'd4-teacher-seq.png',  '图0  教师端请求时序图'),
 ('5 功能模块设计',     1, 'd5-sitemap.png',      '图0  界面导航与功能模块对应'),
 ('6.3 连接与驱动',     4, 'd6-driver.png',       '图0  双驱动分发与事务抽象'),
 ('9.2 故障预防与补救', 3, 'd8-health.png',       '图0  数据库健康探测与状态迁移'),
]
for head, off, png, cap in INS:
    b=list(iter_body(d))
    i=[k for k,(kk,o) in enumerate(b) if kk=='p' and o.text.strip()==head][0]
    anchor=b[i+off][1]
    assert hasattr(anchor,'_p'), (head, off, anchor)
    insert_figure_after(d, anchor, PNG+png, cap)
    print('插入', png, '于', head, '+', off)

for k,o in iter_body(d):
    if k=='p' and '故以步骤表代替独立时序图' in o.text:
        replace_text(o, '教师端页面均为只读查询，链路比选课短，故以步骤表代替独立时序图：',
                     '教师端页面均为只读查询，链路比选课短；请求步骤见表 22，参与对象间的交互时序见图 12：')
        break

for old,new,rest in renumber_figures(d, style='space'):
    print(f'  图{old} -> 图{new}  {rest}')
d.save('/tmp/2-设计报告.new.docx')
