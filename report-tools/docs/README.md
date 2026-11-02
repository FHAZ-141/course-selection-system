# 课程报告图表工程索引（report-tools）

- 更新日期：2026-11-02
- 适用范围：`课程报告/1-需求报告.docx`、`课程报告/2-设计报告.docx`、`课程报告/3-测试报告.docx`
- 覆盖内容：三份报告本轮新增（含 1 张替换）共 20 张图的源文件、导出件、插入位置与画法记录
- 状态：20 张图全部产出（png 20 张、svg 17 张），17 张 Mermaid 图经 `svg_fit_text.py` 处理后 0 处文本溢出，已换入三份 docx

## 一、本次图表迭代的目标

上一版三份报告分别有 18 / 8 / 1 张图，图种集中在用例图、时序图、类图与活动图上。复盘后确认三类缺口：

1. **结构类图缺失**：需求报告没有系统上下文图（谁在用、系统边界在哪、依赖哪些外部设施），设计报告没有部署结构图与模块依赖图，读者要从正文文字里自己拼出架构。
2. **决策类过程只写在表格里**：候补补位（FR-07）、时间冲突判定（FR-05）、数据库连接质量徽标、健康探测与保活，都只有步骤表或一句"不单独绘图"，缺少可一眼看懂的分支结构。
3. **测试证据没有可视化**：测试报告全文只有 1 张用例图，118 项断言、30 轮接口计时、10 抢 3 的并发结果、9 个缺陷的根因分布都没有图。

本轮按"补结构、补决策、补证据"补齐 20 张图，同时把每张图的源文件、渲染尺寸、插入锚点、依据正文写进逐报告记录，保证图能重新生成、位置能复核。

## 二、工具链

| 脚本 | 作用 | 用法 |
|---|---|---|
| `report-tools/lib/mermaid_render.py` | 用无头 Chromium 两遍渲染 `.mmd`：先 `--dump-dom` 取真实 `viewBox`，再按该尺寸 2 倍缩放截图，同时输出 `.svg` 与 `.png` | `python3 report-tools/lib/mermaid_render.py report-tools/figures/src/req/*.mmd --out report-tools/figures/png` |
| `report-tools/lib/svg_fit_text.py` | **消除节点文字出框**：用 Chromium 实测每个节点文本宽度，按溢出比例缩字号后写回 SVG 并重出 PNG。Mermaid 估宽不准，只跑 `mermaid_render.py` 会有溢出的，必须跑这一步 | `PYTHONPATH=/tmp/pydeps python3 report-tools/lib/svg_fit_text.py report-tools/figures/png/*.svg` |
| `report-tools/lib/svg_check.py` | 粗粒度几何校验（按字符宽度估算，非浏览器实测）。**注意：它对 CJK 溢出不敏感** —— 本轮有 37 个节点实际出框时它仍报 `0 with issues`，不能作为唯一依据 | `python3 report-tools/lib/svg_check.py report-tools/figures/png` |
| `report-tools/lib/make_charts.py` | matplotlib 统计图脚本，产出 t6/t7/t8 三张 png（无 svg，非 Mermaid 生成） | `MPLCONFIGDIR=/tmp/mpl PYTHONPATH=/tmp/pydeps python3 report-tools/lib/make_charts.py report-tools/figures/png` |
| `report-tools/lib/report_edit.py` | docx 插图工具：`fig_width()` 按图宽/限高算插入宽度，`insert_figure_after()` 插图片段与图题段，`renumber_figures()` 重排图号，`replace_text()` 改正文引用 | 见第八节 |
| `report-tools/lib/docxlib.py` | docx 读取底层：遍历 body 元素、识别图题（`FIG_CAPTION_RE = ^图\s*(\d+)\s+\S`）、表格定位 | 被上述脚本复用 |
| `report-tools/lib/render_mermaid.py` | 早期单文件渲染脚本（保留作对照），能力已被 `mermaid_render.py` 覆盖 | — |
| `report-tools/bench.js` | 本机接口计时脚本，产出 `data/real_metrics.json`（30 轮） | `node report-tools/bench.js` |
| `report-tools/pipeline/` | 插图 → 改号 → 补大纲级别 → 换图 → 目录页码收敛的执行脚本存档（10~40 插图表、52 收敛、60 换图、tocfix2/tocdelta 为库） | 见 `report-tools/pipeline/README.md`。10~40 **非幂等**（重跑会重复插图）；**60-refresh_figs.py 幂等**，只换图不动结构 |

渲染器的两个关键设定：

- Mermaid 配置固定 `flowchart.useMaxWidth: false`、`htmlLabels: false`、`curve: 'basis'`。关闭 `htmlLabels` 是因为 `foreignObject` 里的 `<br>` 会让导出的 SVG 不是合法 XML，导致后续无法解析 `viewBox`。
- 截图用 `--force-device-scale-factor=2`，所以 png 像素约为 css 像素的 2 倍；插进 Word 时按 14.5cm 宽缩放，正文里看到的字号约 6pt，屏幕放大可读。

## 三、三份报告各新增多少图

| 报告 | 原图数 | 替换 | 新增 | 新图数 | 编号风格 | 详细记录 |
|---|---|---|---|---|---|---|
| 1-需求报告 | 18 | 1（原图1 换为跨职能泳道图，落到新图2） | 3 | 21 | `图1`（无空格） | [图表修改记录-需求报告](图表修改记录-需求报告.md) |
| 2-设计报告 | 8 | 0 | 8 | 16 | `图 1`（有空格） | [图表修改记录-设计报告](图表修改记录-设计报告.md) |
| 3-测试报告 | 1 | 0 | 8 | 9 | `图 1`（有空格） | [图表修改记录-测试报告](图表修改记录-测试报告.md) |
| 合计 | 27 | 1 | 19 | 46 | — | 20 张图由本轮新绘 |

> 第二轮视觉复核（2026-11-02 晚）对 20 张图做了全量复测，修正 5 条排版瑕疵与 1 处业务图缺失（测试图 6 补 `WAITLIST_FULL` 分支），详见 [图表修正记录-第二轮视觉复核](图表修正记录-第二轮视觉复核.md)。

> 口径说明：用户侧汇总的"新增 20 张"= 需求 3 新增 + 1 替换 + 设计 8 新增 + 测试 8 新增。测试报告原有图 1（系统用例图）保留不动，新增 8 张后全文为 9 张，表格按"原 1 → 新 9"写实。

## 四、编号规则

1. 图号按正文**出现顺序**连续编号，不跳号、不复用；图题写在图下方，居中。
2. 需求报告沿用紧凑写法 `图1  标题`（"图"与数字间无空格，数字与标题间两个空格）；设计报告与测试报告沿用 `图 1  标题`（"图"与数字间一个空格，数字与标题间两个空格），与各自文档既有图题、目录条目保持一致。
3. 表号一律不变（需求 28 张、设计 52 张、测试 64 张），插入图片不产生新表，也不改动表序号。
4. 替换类修改只换图片与图题文字，图号让位给新顺序：需求报告原图1（总览时序图）被泳道图替换后成为新图2，因为 2.1 节的上下文图排在它前面。
5. 正文里"见图 X / 见图 X、图 Y"的引用必须与重排后的图号同步；本次涉及的改写点见各报告记录的"插入位置与正文改动"一节。

## 五、目录结构

```
report-tools/
├── bench.js                      # 本机接口计时（30 轮），产出 real_metrics.json
├── data/
│   └── real_metrics.json         # 30 轮 p50/p90/p99 + 数据集规模
├── figures/
│   ├── src/
│   │   ├── req/                  # r1~r4 四个 .mmd
│   │   ├── des/                  # d1~d8 八个 .mmd
│   │   └── test/                 # t1~t5 五个 .mmd
│   └── png/                      # 20 张 png + 17 张同名 svg
├── docs/                         # 本次图表记录（本目录）
└── lib/
    ├── mermaid_render.py         # mmd → svg + png（无头 Chromium 两遍渲染）
    ├── svg_fit_text.py           # 实测文本宽度并缩字号，消除节点出框
    ├── svg_check.py              # 溢出/重叠几何校验（估算口径）
    ├── make_charts.py            # t6/t7/t8 统计图
    ├── report_edit.py            # docx 插图与重排
    ├── docxlib.py                # docx 读取底层
    └── mermaid.min.js            # 渲染用的 Mermaid 运行时（本地，不联网）
```

## 六、如何重新渲染 Mermaid 图

一次性重渲 17 张（顺序：需求 → 设计 → 测试）：

```bash
python3 report-tools/lib/mermaid_render.py \
  report-tools/figures/src/req/*.mmd \
  report-tools/figures/src/des/*.mmd \
  report-tools/figures/src/test/*.mmd \
  --out report-tools/figures/png
```

渲染完**必须**再跑一遍 `svg_fit_text.py` —— `mermaid_render.py` 只负责出图，不修正 Mermaid 估宽偏低导致的节点文字出框（实测 17 张里有 9 张、共 37 个节点溢出）：

```bash
PYTHONPATH=/tmp/pydeps python3 report-tools/lib/svg_fit_text.py report-tools/figures/png/*.svg
# 期望：每行 OK <stem>: nodes=N fixed=M worst_over=x png=True

python3 report-tools/lib/svg_check.py report-tools/figures/png
# 期望输出末行：-- 17 ok, 0 with issues --
```

单张重渲只需把通配改成具体文件；渲染器依赖 `/usr/bin/chromium`，无网络也能跑（Mermaid 运行时用本地 `lib/mermaid.min.js`）。

## 七、如何重新生成统计图

t6/t7/t8 由 matplotlib 绘制，不经过 Mermaid：

```bash
MPLCONFIGDIR=/tmp/mpl PYTHONPATH=/tmp/pydeps \
  python3 report-tools/lib/make_charts.py report-tools/figures/png
```

`MPLCONFIGDIR` 指向可写临时目录是为了避开字体缓存目录不可写的问题；`PYTHONPATH=/tmp/pydeps` 提供 matplotlib 3.11.2 与 PIL。数据源固定读 `report-tools/data/real_metrics.json`，改数据重跑即可，不要手改 png。

## 八、插入图片（report_edit.py）

文档侧的统一规范：

- 图宽 14.5cm，高图按 `fig_width()` 限高，单图最高 19.6cm（A4 正文可用高约 24.6cm，留出图题与段距）。
- 图题在图下方、居中、10.5pt 加粗，格式与所在报告的既有图题一致。
- 插图锚点播在"某张表的表格之后"或"某段正文之后"，均由 `insert_figure_after(doc, anchor_p, png, caption)` 以锚点段格式为模板复制段落格式。

```python
import sys; sys.path.insert(0, 'report-tools/lib')
from report_edit import fig_width, insert_figure_after, renumber_figures

w = fig_width('report-tools/figures/png/r1-swimlane.png')   # 14.5（cm）
insert_figure_after(doc, anchor_p, 'report-tools/figures/png/r1-swimlane.png', '图2  选课业务流程（总览泳道图）')
renumber_figures(doc, style='tight')                          # 需求报告 tight；设计/测试用 space
```

## 九、全部图表一览

| 编号 | 图表 | 源文件 | 导出图片 | 状态 |
|---|---|---|---|---|
| 图1 | 系统上下文图（C4 Context） | `figures/src/req/r2-context.mmd` | `figures/png/r2-context.png` / `.svg` | ✅ 已产出 |
| 图2 | 选课业务流程（总览泳道图） | `figures/src/req/r1-swimlane.mmd` | `figures/png/r1-swimlane.png` / `.svg` | ✅ 已产出 |
| 图15 | 候补补位决策流程 | `figures/src/req/r3-promote.mmd` | `figures/png/r3-promote.png` / `.svg` | ✅ 已产出 |
| 图20 | 连接质量状态机 | `figures/src/req/r4-health.mmd` | `figures/png/r4-health.png` / `.svg` | ✅ 已产出 |
| 图 1 | 子系统与功能模块依赖 | `figures/src/des/d2-modules.mmd` | `figures/png/d2-modules.png` / `.svg` | ✅ 已产出 |
| 图 3 | HTTP 请求管道与中间件拦截流程 | `figures/src/des/d7-pipeline.mmd` | `figures/png/d7-pipeline.png` / `.svg` | ✅ 已产出 |
| 图 4 | 系统部署结构 | `figures/src/des/d1-deploy.mmd` | `figures/png/d1-deploy.png` / `.svg` | ✅ 已产出 |
| 图 11 | 教师端类图 | `figures/src/des/d3-teacher-class.mmd` | `figures/png/d3-teacher-class.png` / `.svg` | ✅ 已产出 |
| 图 13 | 教师端请求时序图 | `figures/src/des/d4-teacher-seq.mmd` | `figures/png/d4-teacher-seq.png` / `.svg` | ✅ 已产出 |
| 图 14 | 界面导航与功能模块对应 | `figures/src/des/d5-sitemap.mmd` | `figures/png/d5-sitemap.png` / `.svg` | ✅ 已产出 |
| 图 15 | 双驱动分发与事务抽象 | `figures/src/des/d6-driver.mmd` | `figures/png/d6-driver.png` / `.svg` | ✅ 已产出 |
| 图 16 | 数据库健康探测与状态迁移 | `figures/src/des/d8-health.mmd` | `figures/png/d8-health.png` / `.svg` | ✅ 已产出 |
| 图 2 | 需求—用例—断言追溯矩阵 | `figures/src/test/t1-trace.mmd` | `figures/png/t1-trace.png` / `.svg` | ✅ 已产出 |
| 图 3 | 测试分层与 118 项断言构成 | `figures/src/test/t5-layers.mmd` | `figures/png/t5-layers.png` / `.svg` | ✅ 已产出 |
| 图 4 | 测试环境与执行拓扑 | `figures/src/test/t2-env.mmd` | `figures/png/t2-env.png` / `.svg` | ✅ 已产出 |
| 图 5 | 时间冲突三条件判定决策树 | `figures/src/test/t3-decision.mmd` | `figures/png/t3-decision.png` / `.svg` | ✅ 已产出 |
| 图 6 | 10 人抢 3 个名额的并发事务时序 | `figures/src/test/t4-concurrency.mmd` | `figures/png/t4-concurrency.png` / `.svg` | ✅ 已产出 |
| 图 7 | 关键接口响应时间实测（p50/p90/p99） | `lib/make_charts.py`（t6） | `figures/png/t6-perf.png`（无 svg） | ✅ 已产出 |
| 图 8 | 并发选课结果分布对比 | `lib/make_charts.py`（t7） | `figures/png/t7-concurrency.png`（无 svg） | ✅ 已产出 |
| 图 9 | 已修复缺陷的根因分布 | `lib/make_charts.py`（t8） | `figures/png/t8-defects.png`（无 svg） | ✅ 已产出 |

> 编号列按所在报告的最终图号取值（图 1/图 15/图 20 属需求报告，图 1～图 16 属设计报告，图 2～图 9 属测试报告，编号风格随各自报告）；源文件列保留 `r1~r4` / `d1~d8` / `t1~t8` 便于与脚本对应，注意 `d1-deploy` 是设计报告的图 4、`d7-pipeline` 是图 3，文件名序号与图号不同源。

## 十、尺寸口径

png 尺寸以 PIL 实测为准（`python3 -c "from PIL import Image;print(Image.open('路径').size)"`），与早期口头记录有 0~32px 的出入，原因是两遍渲染时 `viewBox` 取整与设备缩放叠加。表格中记录的尺寸均为本次实测值；插入 Word 的宽度由 `fig_width()` 按实测宽高比换算，不受像素差异影响。
