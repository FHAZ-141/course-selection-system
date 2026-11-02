# -*- coding: utf-8 -*-
"""用 report-tools/data/real_metrics.json 的真实实测值生成数据类图表。"""
import json, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

FP = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
if os.path.exists(FP):
    font_manager.fontManager.addfont(FP)
    plt.rcParams['font.family'] = 'Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus'] = False

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/rtest'
os.makedirs(OUT, exist_ok=True)

d = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'real_metrics.json'), encoding='utf-8'))
eps = d['endpoints']

# ---------- 图 1：各接口实测分位延迟 ----------
order = [
    ('GET /health（健康检查）', 'GET /health'),
    ('GET /login（登录页）', 'GET /login'),
    ('GET /announcements（公告列表）', 'GET /announcements'),
    ('GET /teacher/conflicts（授课冲突）', 'GET /teacher/conflicts'),
    ('GET /（学生首页）', 'GET /'),
    ('GET /courses/:id（课程详情）', 'GET /courses/:id'),
    ('GET /admin/enrollments（选课统计）', 'GET /admin/enrollments'),
    ('GET /enrollments/my（我的选课）', 'GET /enrollments/my'),
    ('GET /teacher/courses（我的课程）', 'GET /teacher/courses'),
    ('GET /teacher（教师首页）', 'GET /teacher'),
    ('GET /courses（课程列表 33 门）', 'GET /courses'),
]
keys = [k for k, _ in order]
labels = [v for _, v in order]
p50 = [eps[k]['p50'] for k in keys]
p90 = [eps[k]['p90'] for k in keys]
p99 = [eps[k]['p99'] for k in keys]

fig, ax = plt.subplots(figsize=(7.4, 4.3), dpi=200)
y = range(len(labels))
ax.barh([i + 0.27 for i in y], p50, height=0.25, color='#4a6fa5', label='p50（中位数）')
ax.barh([i for i in y], p90, height=0.25, color='#8fb0d9', label='p90')
ax.barh([i - 0.27 for i in y], p99, height=0.25, color='#c9d8ec', label='p99')
ax.set_yticks(list(y))
ax.set_yticklabels(labels, fontsize=8)
ax.set_xlabel('响应时间（ms）', fontsize=9)
ax.set_title('各接口实测响应时间分位值（本地 SQLite，30 轮，n=30）', fontsize=10)
ax.grid(axis='x', linestyle=':', alpha=0.5)
ax.legend(fontsize=8, loc='upper center', bbox_to_anchor=(0.5, -0.13), ncol=3, frameon=False)
for i, v in enumerate(p99):
    ax.text(v + 0.08, i - 0.27, f'{v:.2f}', va='center', fontsize=6.5, color='#555')
ax.set_xlim(0, max(p99) * 1.25)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 't6-perf.png'))
plt.close(fig)

# ---------- 图 2：并发选课分布对比 ----------
fig, ax = plt.subplots(figsize=(6.6, 3.6), dpi=200)
groups = ['加行锁前\n（P2 阶段）', '加锁后\n（SQLite）', '加锁后\n（PostgreSQL）']
sel = [6, 3, 3]
wait = [4, 3, 3]
rej = [0, 4, 4]
x = range(len(groups))
w = 0.26
b1 = ax.bar([i - w for i in x], sel, w, color='#4a6fa5', label='选中')
b2 = ax.bar(list(x), wait, w, color='#b5762f', label='候补')
b3 = ax.bar([i + w for i in x], rej, w, color='#5a8a4a', label='拒绝')
ax.axhline(3, color='#b54848', linestyle='--', linewidth=1.2)
ax.text(0.015, 0.94, '课程容量 = 3', color='#b54848', fontsize=8, ha='left',
        transform=ax.transAxes)
ax.set_xticks(list(x))
ax.set_xticklabels(groups, fontsize=9)
ax.set_ylabel('人数', fontsize=9)
ax.set_ylim(0, 7.2)
ax.set_title('10 人抢 3 个名额的结果分布（加锁前后对照）', fontsize=10)
ax.legend(fontsize=8, ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.13), frameon=False)
for bars in (b1, b2, b3):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.1,
                f'{int(b.get_height())}', ha='center', fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 't7-concurrency.png'))
plt.close(fig)

# ---------- 图 3：缺陷类型分布（按表 62 逐条归类） ----------
fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=200)
cats = ['图形渲染', '文档编号\n与数据一致', '数据访问\n与参数绑定', '事务与并发', '界面与会话\n体验', '测试断言\n与实数据']
vals = [3, 2, 1, 1, 1, 1]
colors = ['#8a4a9e', '#b5762f', '#4a6fa5', '#b54848', '#5a8a4a', '#71717a']
bars = ax.bar(cats, vals, color=colors, width=0.55)
ax.set_ylabel('缺陷数（个）', fontsize=9)
ax.set_ylim(0, 4.2)
ax.set_title('BUG-01~BUG-09 按根因分类分布（合计 9 个，全部已修复）', fontsize=9.5)
ax.grid(axis='y', linestyle=':', alpha=0.5)
for b in bars:
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.06,
            f'{int(b.get_height())}', ha='center', fontsize=9)
plt.setp(ax.get_xticklabels(), fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 't8-defects.png'))
plt.close(fig)

print('OK charts ->', OUT)
