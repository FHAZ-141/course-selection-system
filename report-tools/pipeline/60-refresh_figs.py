"""把 figures/png/ 里重新生成的图，原地替换进三份 docx。

与 10/20/30 号插图脚本不同，本脚本不去动段落结构，只替换图片二进制
并同步 wp:extent / a:ext 的显示尺寸（保持宽度不变，按新宽高比重算高度），
因此天然幂等，可反复执行。

用法：PYTHONPATH=/tmp/pydeps python3 report-tools/pipeline/60-refresh_figs.py
"""
import re
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.shared import Emu
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]      # course-selection-system/
FIGDIR = ROOT / 'report-tools/figures/png'
REPORTS = ROOT / '课程报告'

# 每份报告按正文顺序的图源名（与 report-tools/docs/*.md 的逐图清单一致）
ORDER = {
    '1-需求报告': [
        'r2-context', 'r1-swimlane', 'class-diagram', 'use-case', 'use-case',
        'use-case', 'use-case', 'sequence-select-course', 'sequence-select-course',
        'sequence-select-course', 'sequence-select-course', 'sequence-select-course',
        'sequence-select-course', 'sequence-select-course', 'r3-promote',
        'sequence-select-course', 'sequence-select-course', 'sequence-select-course',
        'sequence-select-course', 'r4-health', 'ui-sitemap',
    ],
    '2-设计报告': [
        'd2-modules', 'architecture-layers', 'd7-pipeline', 'd1-deploy',
        'er-diagram', 'class-diagram', 'activity-promote-waitlist',
        'sequence-select-course', 'sequence-drop-course', 'state-course-selection',
        'd3-teacher-class', 'activity-conflict-check', 'd4-teacher-seq',
        'd5-sitemap', 'd6-driver', 'd8-health',
    ],
    '3-测试报告': [
        'use-case', 't1-trace', 't5-layers', 't2-env', 't3-decision',
        't4-concurrency', 't6-perf', 't7-concurrency', 't8-defects',
    ],
}

NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
}


def blips_in_order(doc):
    """按正文顺序返回 [(blip_element, rId)]。"""
    out = []
    for el in doc.element.body.iter():
        tag = el.tag.split('}')[-1]
        if tag == 'blip':
            rid = el.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
            if rid:
                out.append((el, rid))
    return out


def image_size(path):
    with Image.open(path) as im:
        return im.size


def main():
    rc = 0
    for name, names in ORDER.items():
        path = REPORTS / f'{name}.docx'
        doc = Document(str(path))
        blips = blips_in_order(doc)
        if len(blips) != len(names):
            print(f'FAIL {name}: 文档有 {len(blips)} 张图，映射表有 {len(names)} 项')
            rc = 1
            continue
        swapped = 0
        for (blip, rid), src in zip(blips, names):
            png = FIGDIR / f'{src}.png'
            if not png.exists():
                continue                       # 原图（docs/diagrams 里的），不动
            part = doc.part.related_parts[rid]
            old = part.blob
            new = png.read_bytes()
            if old == new:
                continue
            w, h = image_size(png)
            part._blob = new
            # 同步显示尺寸：宽度不变，高度按新宽高比重算。
            # wp:extent / a:ext 不在 blip 之下，需上溯到 w:drawing 再统一改。
            drawing = blip
            while drawing is not None and not drawing.tag.endswith('}drawing'):
                drawing = drawing.getparent()
            if drawing is None:
                continue
            for ext in drawing.iter():
                if ext.tag.endswith('}ext') and ext.get('cx') and ext.get('cy'):
                    cx = int(ext.get('cx'))
                    if cx == 0:
                        continue
                    ext.set('cy', str(int(round(cx * h / w))))
            swapped += 1
        doc.save(str(path))
        print(f'OK   {name}: 图 {len(blips)} 张，替换 {swapped} 张')
    return rc


if __name__ == '__main__':
    sys.exit(main())
