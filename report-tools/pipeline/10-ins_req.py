import sys, re
sys.path.insert(0,'report-tools/lib')
from docxlib import open_doc, iter_body
from report_edit import (find_p, insert_figure_after, renumber_figures,
                         replace_text, set_picture, fig_width)

SRC='课程报告/1-需求报告.docx'
PNG='report-tools/figures/png/'
d=open_doc(SRC)
b=list(iter_body(d))
P=lambda i: b[i][1]

img1, cap1 = P(121), P(122)
blank_21, blank_59, blank_514 = P(118), P(239), P(273)

# 1) 替换图1 为泳道图
set_picture(img1, PNG+'r1-swimlane.png', fig_width(PNG+'r1-swimlane.png'))
replace_text(cap1, '选课业务流程（总览时序图）', '选课业务流程（总览泳道图）')

# 2) 2.1 末尾插入系统上下文图
insert_figure_after(d, blank_21, PNG+'r2-context.png', '图0  系统上下文图')
# 3) 5.9 插入补位决策流程
insert_figure_after(d, blank_59, PNG+'r3-promote.png', '图0  候补补位决策流程')
# 4) 5.14 插入连接质量状态机
insert_figure_after(d, blank_514, PNG+'r4-health.png', '图0  连接质量状态机')

mp = renumber_figures(d, style='tight')
print('重排映射：')
for old,new,rest in mp:
    print(f'  图{old} -> 图{new}  {rest}')
print('共', len(mp), '张图')
d.save('/tmp/1-需求报告.new.docx')
