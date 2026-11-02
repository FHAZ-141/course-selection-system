"""docx 结构读取与插图工具（三份课程报告通用）。

设计约束：
  · 三份报告的图号/表号是纯文本，没有 SEQ/REF 域，所以图号重排必须在文本层做；
  · 2/3 报告全部段落 style=Normal，标题靠"手打编号 + 黑体加粗"，改样式要保住字号；
  · 插图必须是"图题在下、居中、14.5cm 宽"，与既有 18 张图完全一致。
"""
import copy
import re
from docx import Document
from docx.shared import Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

FIG_CAPTION_RE = re.compile(r'^图\s*(\d+)\s+\S')
TAB_CAPTION_RE = re.compile(r'^表\s*(\d+)\s+\S')
HEAD_RE = re.compile(r'^(\d+(?:\.\d+)*)\s+\S')
EMU_PER_CM = 360000


def open_doc(path):
    return Document(path)


def iter_body(doc):
    """按正文顺序产出 ('p', paragraph) / ('t', table)。"""
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn('w:p'):
            yield 'p', Paragraph(child, doc)
        elif child.tag == qn('w:tbl'):
            yield 't', Table(child, doc)


def dump(doc, path=None):
    """导出正文顺序清单：序号、类型、字号、加粗、是否图题/表题、文本。"""
    lines = []
    idx = 0
    for kind, obj in iter_body(doc):
        if kind == 'p':
            txt = obj.text.strip()
            sizes = {r.font.size.pt for r in obj.runs if r.font.size}
            bold = any(r.bold for r in obj.runs if r.bold)
            tag = ''
            if FIG_CAPTION_RE.match(txt):
                tag = 'FIGCAP'
            elif TAB_CAPTION_RE.match(txt):
                tag = 'TABCAP'
            elif HEAD_RE.match(txt) and len(txt) < 45 and '\t' not in txt:
                tag = 'HEAD'
            n_img = len(obj._p.findall('.//' + qn('a:blip'))) if False else len(
                [1 for _ in obj._p.iter(qn('a:blip'))])
            lines.append(f"{idx}\tP\t{','.join(sorted(f'{s:g}' for s in sizes))}\t"
                         f"{'B' if bold else '-'}\t{tag}\timg={n_img}\t{txt[:120]}")
        else:
            lines.append(f"{idx}\tT\t\t\t\trows={len(obj.rows)}x{len(obj.columns)}\t"
                         f"{obj.rows[0].cells[0].text.strip()[:40] if obj.rows else ''}")
        idx += 1
    out = "\n".join(lines)
    if path:
        open(path, 'w', encoding='utf-8').write(out)
    return out


def fig_captions(doc):
    out = []
    for i, (kind, obj) in enumerate(iter_body(doc)):
        if kind == 'p':
            t = obj.text.strip()
            m = FIG_CAPTION_RE.match(t)
            if m:
                out.append((i, int(m.group(1)), t))
    return out


def find_para(doc, pred):
    for i, (kind, obj) in enumerate(iter_body(doc)):
        if kind == 'p' and pred(obj):
            return i, obj
    return None, None


def clone_para_after(src_p, doc, text=None, keep_image=False):
    """深拷贝一个段落作为模板（继承字体/字号/居中），可选替换文字、去掉图片。"""
    new_el = copy.deepcopy(src_p._p)
    if not keep_image:
        for blip in new_el.findall('.//' + qn('a:blip')):
            parent = blip.getparent()
            grand = parent.getparent()
            grand.remove(parent)
    p = obj_from_el(new_el, doc)
    if text is not None:
        # 清空 runs，只留第一个 run 的属性
        runs = p.runs
        if runs:
            first = runs[0]
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
            first.text = text
        else:
            p.add_run(text)
    return p


def obj_from_el(el, doc):
    from docx.text.paragraph import Paragraph
    return Paragraph(el, doc)


def insert_picture_after(anchor_p, image_path, width_cm=14.5):
    """在 anchor 段落之后插入一张居中图片段落，返回新段落。"""
    new_el = copy.deepcopy(anchor_p._p)
    for blip in new_el.findall('.//' + qn('a:blip')):
        parent = blip.getparent()
        grand = parent.getparent()
        grand.remove(parent)
    for r in new_el.findall(qn('w:r')):
        new_el.remove(r)
    anchor_p._p.addnext(new_el)
    p = obj_from_el(new_el, anchor_p._parent)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    return p


def insert_caption_after(image_p, template_p, text):
    """在图片段落之后插入图题（居中、无图）。"""
    new_el = copy.deepcopy(template_p._p)
    for blip in new_el.findall('.//' + qn('a:blip')):
        parent = blip.getparent()
        grand = parent.getparent()
        grand.remove(parent)
    image_p._p.addnext(new_el)
    p = obj_from_el(new_el, image_p._parent)
    runs = p.runs
    if runs:
        first = runs[0]
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        first.text = text
    else:
        p.add_run(text)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p
