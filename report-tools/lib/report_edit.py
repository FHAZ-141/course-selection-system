# -*- coding: utf-8 -*-
"""三份课程报告的插图 / 重排图号 / 大纲修复 公共操作。"""
import copy, re, os
from docx.shared import Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docxlib import (open_doc, iter_body, fig_captions, obj_from_el,
                     FIG_CAPTION_RE, TAB_CAPTION_RE, HEAD_RE)

MAX_H_CM = 19.6   # 单图最大高度（A4 正文高约 24.6cm，留图题与上下文空间）

HEAD_NUM_RE = re.compile(r'^图\s*(\d+)\s+')   # 图题编号前缀（含尾随空格）


def para_text(p):
    return p.text.strip()


def find_p(doc, startswith=None, exact=None, contains=None, after_index=0):
    """按文本定位段落，返回 (序号, 段落)。"""
    for i, (kind, obj) in enumerate(iter_body(doc)):
        if kind != 'p' or i < after_index:
            continue
        t = obj.text.strip()
        if exact is not None and t == exact:
            return i, obj
        if startswith is not None and t.startswith(startswith):
            return i, obj
        if contains is not None and contains in t:
            return i, obj
    raise KeyError(f'找不到段落: {startswith or exact or contains}')


def table_near(doc, anchor_text, which='after'):
    """取锚点段落之后/之前最近的一张表，返回 Table 对象。"""
    from docx.table import Table
    seen = False
    for kind, obj in iter_body(doc):
        if kind == 'p' and obj.text.strip().startswith(anchor_text):
            seen = True
            continue
        if seen and kind == 't':
            return obj
    raise KeyError(anchor_text)


def clear_images(p):
    """删除段落里所有图片 run，保留段落格式。"""
    for blip in list(p._p.iter(qn('a:blip'))):
        run = blip.getparent().getparent()      # blip -> a:graphic? 逐层上溯到 w:r
        node = blip
        while node is not None and node.tag != qn('w:r'):
            node = node.getparent()
        if node is not None:
            node.getparent().remove(node)


def set_picture(p, image_path, width_cm):
    """把段落清空后放入一张居中图片。"""
    for r in list(p._p.findall(qn('w:r'))):
        p._p.remove(r)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(image_path), width=Cm(width_cm))


def fig_width(image_path, max_w=14.5):
    from PIL import Image
    w, h = Image.open(image_path).size
    return round(min(max_w, MAX_H_CM * w / h), 2)


def insert_figure_after(doc, anchor_p, png, caption):
    """在 anchor 之后插入「图片段 + 图题段」，返回 (图片段, 图题段)。"""
    tmpl = anchor_p._p
    # 图片段：以锚点段落为模板，清空 runs 后放图
    img_el = copy.deepcopy(tmpl)
    for r in list(img_el.findall(qn('w:r'))):
        img_el.remove(r)
    anchor_p._p.addnext(img_el)
    img_p = obj_from_el(img_el, doc)
    img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img_p.add_run().add_picture(png, width=Cm(fig_width(png)))

    # 图题段：以文档内既有图题段为模板，保字号与居中
    cap_tmpl = None
    for kind, obj in iter_body(doc):
        if kind == 'p' and FIG_CAPTION_RE.match(obj.text.strip()):
            cap_tmpl = obj
            break
    cap_el = copy.deepcopy(cap_tmpl._p)
    img_el.addnext(cap_el)
    cap_p = obj_from_el(cap_el, doc)
    runs = cap_p.runs
    if runs:
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        runs[0].text = caption
    else:
        cap_p.add_run(caption)
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return img_p, cap_p


def renumber_figures(doc, style='tight'):
    """按正文顺序把所有图题重排为 图1..图N；style='tight'→'图1  xxx'，'space'→'图 1  xxx'。
    返回 [(旧号, 新号, 图题文本)]。"""
    mapping = []
    n = 0
    for kind, obj in iter_body(doc):
        if kind != 'p':
            continue
        t = obj.text.strip()
        m = HEAD_NUM_RE.match(t)          # ^图\s*(\d+)\s+  —— 只吃编号，不吃标题首字
        if not m:
            continue
        n += 1
        old = int(m.group(1))
        rest = t[m.end():].strip()
        new_text = (f'图{n}  {rest}' if style == 'tight' else f'图 {n}  {rest}')
        runs = obj.runs
        if runs:
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
            runs[0].text = new_text
        else:
            obj.add_run(new_text)
        mapping.append((old, n, rest))
    return mapping


def replace_text(p, old, new):
    """在段落内做文本替换（跨 run 时退化为整体重写，保留首个 run 格式）。"""
    if old not in p.text:
        return False
    runs = p.runs
    if len(runs) == 1:
        runs[0].text = runs[0].text.replace(old, new)
        return True
    full = p.text.replace(old, new)
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    runs[0].text = full
    return True


def set_outline_level(p, level):
    """给段落补 outlineLvl（0 起），不改变字体。用于让 2/3 报告进入大纲视图。"""
    pPr = p._p.get_or_add_pPr()
    for old in pPr.findall(qn('w:outlineLvl')):
        pPr.remove(old)
    el = OxmlElement('w:outlineLvl')
    el.set(qn('w:val'), str(level))
    pPr.append(el)


def apply_heading_styles(doc, level_rules):
    """level_rules: [(判定函数, level)]；命中则设 outlineLvl，并可同步 style 名。"""
    n = 0
    for kind, obj in iter_body(doc):
        if kind != 'p':
            continue
        t = obj.text.strip()
        for fn, lvl in level_rules:
            if fn(t):
                set_outline_level(obj, lvl)
                n += 1
                break
    return n


def add_lead_before_caption(doc, cap_prefix, lead_text):
    """在某个图题对应的图片段之前插入一句引导语（复用最近的正文段格式）。"""
    b = list(iter_body(doc))
    tgt = None
    for i, (k, o) in enumerate(b):
        if k == 'p' and o.text.strip().startswith(cap_prefix):
            tgt = i
            break
    if tgt is None:
        raise KeyError(cap_prefix)
    j = tgt - 1
    while j > 0 and b[j][0] != 'p':
        j -= 1
    img_p = b[j][1]
    # 模板：图片段之前最近一段有文字的正文
    t = j - 1
    while t > 0 and (b[t][0] != 'p' or not b[t][1].text.strip()):
        t -= 1
    tmpl = b[t][1]._p
    el = copy.deepcopy(tmpl)
    img_p._p.addprevious(el)
    p = obj_from_el(el, doc)
    runs = p.runs
    if runs:
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        runs[0].text = lead_text
    else:
        p.add_run(lead_text)
    return p
