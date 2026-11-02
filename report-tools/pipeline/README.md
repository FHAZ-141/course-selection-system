# 报告修改流水线（pipeline）

本目录是从 `/tmp` 回收的**一次性脚本存档**，记录了本轮三份报告从"只读原始 docx"到"插图 + 重排图号 + 修大纲级别 + 重算目录页码"的完整执行顺序。脚本以**相对路径 + `/tmp` 中间目录**运行，不是幂等的：每个脚本都从上一阶段的产物读取，重跑会重复插图。

要重建结果，按下面顺序在仓库根目录 `course-selection-system/` 执行。

## 一、环境前置

```bash
# Python 依赖（含 python-docx / lxml / matplotlib / pypdf）
pip install --target /tmp/pydeps python-docx lxml matplotlib pypdf

# LibreOffice（官方 tarball，解包到 /tmp/loopt）
#   下载 LibreOffice_25.8.7_Linux_x86-64_deb.tar.gz，取 core/writer/en-us/ure 四个 deb
#   dpkg-deb -x <deb> /tmp/loopt
export SOFFICE=/tmp/loopt/opt/libreoffice25.8/program/soffice

# 中文替换字体（本机无宋体/黑体，用 Noto CJK 代偿）
#   /tmp/fchome/.config/fontconfig/fonts.conf 把 SimSun→Noto Serif CJK SC、SimHei→Noto Sans CJK SC

# Mermaid 渲染器（无头 Chromium）
#   report-tools/lib/mermaid.min.js 已随仓库提供；Chromium 走 /usr/bin/chromium
```

## 二、执行顺序

| 步骤 | 脚本 | 输入 | 输出 | 作用 |
|---|---|---|---|---|
| 1 | `10-ins_req.py` | `课程报告/1-需求报告.docx` | `/tmp/1-需求报告.new.docx` | 需求报告插 4 张图（含替换原图1），重排图号 |
| 2 | `11-sync_req.py` | `.new.docx` | `.new2.docx` | 同步正文 14 处"见图 N"引用 |
| 3 | `12-fix_req.py` | `.new2.docx` | `.new3.docx` | 改写 5.9 / 5.14 两句"不再绘图"的声明 |
| 4 | `20-ins_des.py` | `课程报告/2-设计报告.docx` | `/tmp/2-设计报告.new.docx` | 设计报告插 8 张图，重排为图 1~16 |
| 5 | `30-ins_test.py` | `课程报告/3-测试报告.docx` | `/tmp/3-测试报告.new.docx` | 测试报告插 8 张图，重排为图 1~9 |
| 6 | `40-outline.py` | 上两步产物 | `.new2.docx` | 给设计/测试报告补 `w:outlineLvl`（大綱级别） |
| 7 | `52-converge.sh` | `/tmp/iter/*.docx` | 就地保存 | 用 LibreOffice 反复渲染，把静态目录页码收敛到与实际分页一致 |
| 8 | `60-refresh_figs.py` | `课程报告/*.docx` + `figures/png/` | 就地替换 | **幂等**：只把图片二进制换成新图并同步显示高度，不动段落结构。改图后重走流程时用这一步，不要重跑 10~30 |

步骤 1~6 的产物需手工汇总到 `/tmp/iter/`（`52-converge.sh` 从此目录取文件），收敛后再复制回 `课程报告/`。

## 三、两个必须注意的坑

1. **图题正则**：`docxlib.FIG_CAPTION_RE = ^图\s*(\d+)\s+\S` 会把标题首字一起吃进匹配（"系统上下文图" → "统上下文图"）。`report_edit.renumber_figures()` 已改用 `HEAD_NUM_RE = ^图\s*(\d+)\s+`，只吃编号与尾随空格。**任何新写的图题处理都必须用 `HEAD_NUM_RE`。**
2. **改句必须在重排之前**：正文里若写死了新图号（如"…见图 13"），必须在 `renumber_figures()` **之前**改好，否则重排会把刚写的号再改一次。本轮设计报告 4.2.3 与需求报告 5.9 / 5.14 都踩过这个坑。

## 四、目录页码收敛原理

三份报告的目录是**静态文本 + 制表位页码**，没有 TOC 域，Word 里"更新域"无效。本机没有 Word，LibreOffice 的排版与 Word 有 1~7 页差异，直接拿 LO 页码会错。实际采用的迁移法：

1. 用**原版 Word 导出的 PDF**（`git` 历史里的旧 PDF）逐条定位每个目录标题的真实页码 `w`。实测 166/166 条与原目录完全一致，说明原目录本来就准。
2. 用 LO 分别渲染"改前 docx"与"改后 docx"，对同一批标题求页码 `b`、`c`。
3. 按 `newp = w + (c - b)` 迁移，写回目录。
4. 重渲一次，比对 `c` 与 `newp`；不等则再迭代。三份各 3 轮内收敛到 0 处不一致。

`tocdelta.py` 负责 PDF 抽页与标题定位（`pages_norm`、`heading_pages`），`tocfix2.py` 负责拆目录条目并改写页码（`split_entry`、`toc_end`、`set_page`，`set_page` 只替换最后一个 run 的尾部数字，保留制表符）。

## 五、PDF 的控制点

本机只能出 LibreOffice 版 PDF（40 / 50 / 37 页），Word 口径会少 1~7 页。**docx 是权威件**，最终 PDF 应在装有 Word + 宋体 + 黑体的机器上重新导出，并按第四节的方法复核目录页码。详见 `课程报告/README.md` 第六节。

## 六、只换图不重插（60-refresh_figs.py）

改图（重渲、修排版、补分支）之后**不要**重跑 10~30 号脚本 —— 它们会再插一遍图。改用 `60-refresh_figs.py`：

```bash
PYTHONPATH=/tmp/pydeps python3 report-tools/pipeline/60-refresh_figs.py
# OK   1-需求报告: 图 21 张，替换 4 张
# OK   2-设计报告: 图 16 张，替换 8 张
# OK   3-测试报告: 图 9 张，替换 8 张
```

它按 `ORDER` 字典（正文顺序 ↔ 图源名）逐张比对 md5，相同则跳过，因此可反复执行。

**踩坑**：`wp:extent` / `a:ext` 不是 `blip` 的后代节点，需从 `blip` 上溯到 `w:drawing` 再遍历。只改 `blip` 的话图片二进制更新了、显示尺寸还是旧的（首轮出现图 3 高 19.31→24.9cm 越界）。

换图后仍要跑 `52-converge.sh` 复核目录（图高变化可能影响分页；实测本轮 3 份均为 0 处需修正）。
