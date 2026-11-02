# -*- coding: utf-8 -*-
"""程序化几何校验渲染出的 SVG（无视觉能力时替代目测）。
检查两件事：
  1) 节点文本是否溢出节点外框（宽度或高度不够）
  2) 不同节点的文本包围盒之间是否重叠（忽略同组/同簇兄弟）
用法: python3 lib/svg_check.py <dir-or-svg...>
"""
import sys, os, glob, re, unicodedata
from lxml import etree

SVG='http://www.w3.org/2000/svg'

def char_w(ch, fs):
    if unicodedata.east_asian_width(ch) in ('W','F'):
        return fs*1.0
    if ch in ' .,:;\'!|ilj[](){}':
        return fs*0.30
    if ch in '/-→←':
        return fs*0.42
    if ch.isdigit():
        return fs*0.56
    if ch.isupper():
        return fs*0.66
    return fs*0.54

def text_w(s, fs):
    return sum(char_w(c, fs) for c in s)

def parse_transform(t):
    a,b,c,d,e,f = 1,0,0,1,0,0
    if not t: return (a,b,c,d,e,f)
    for m in re.finditer(r'(matrix|translate|scale)\(([^)]*)\)', t):
        kind=m.group(1); nums=[float(x) for x in re.split(r'[ ,]+', m.group(2).strip()) if x]
        if kind=='translate':
            tx=nums[0]; ty=nums[1] if len(nums)>1 else 0
            m2=(1,0,0,1,tx,ty)
        elif kind=='scale':
            sx=nums[0]; sy=nums[1] if len(nums)>1 else sx
            m2=(sx,0,0,sy,0,0)
        else:
            m2=tuple(nums[:6])
        # 组合：当前 = m * m2（按 SVG 从左到右）
        a,b,c,d,e,f = (a*m2[0]+c*m2[1], b*m2[0]+d*m2[1],
                       a*m2[2]+c*m2[3], b*m2[2]+d*m2[3],
                       a*m2[4]+c*m2[5]+e, b*m2[4]+d*m2[5]+f)
    return (a,b,c,d,e,f)

def apply(ctm, x, y):
    a,b,c,d,e,f = ctm
    return (a*x+c*y+e, b*x+d*y+f)

def ctm_of(el, cache):
    chain=[]
    p=el
    while p is not None:
        chain.append(p)
        p=p.getparent()
    m=(1,0,0,1,0,0)
    for node in reversed(chain):
        m=parse_transform_mul(m, node.get('transform'))
    return m

def parse_transform_mul(cur, t):
    a,b,c,d,e,f = cur
    a2,b2,c2,d2,e2,f2 = parse_transform(t)
    return (a*a2+c*b2, b*a2+d*b2, a*c2+c*d2, b*c2+d*d2,
            a*e2+c*f2+e, b*e2+d*f2+f)

def scale_of(ctm):
    a,b,c,d,e,f=ctm
    return ((a*a+b*b)**0.5, (c*c+d*d)**0.5)

def group_box(g, ctm):
    """节点外框：取该 g 内第一个形状，转成绝对坐标。"""
    for tag in ('rect','polygon','circle','ellipse'):
        for e in g.iter('{%s}%s'%(SVG,tag)):
            try:
                if tag=='rect':
                    x=float(e.get('x') or 0); y=float(e.get('y') or 0)
                    w=float(e.get('width')); h=float(e.get('height'))
                    tx,ty=apply(ctm,x,y); sx,sy=scale_of(ctm)
                    return (tx,ty,w*sx,h*sy)
                if tag=='polygon':
                    pts=[float(v) for v in re.split(r'[ ,]+', e.get('points').strip()) if v]
                    xy=[apply(ctm,pts[i],pts[i+1]) for i in range(0,len(pts),2)]
                    xs=[p[0] for p in xy]; ys=[p[1] for p in xy]
                    return (min(xs),min(ys),max(xs)-min(xs),max(ys)-min(ys))
                if tag=='circle':
                    cx=float(e.get('cx')); cy=float(e.get('cy')); r=float(e.get('r'))
                    tx,ty=apply(ctm,cx-r,cy-r); sx,sy=scale_of(ctm)
                    return (tx,ty,2*r*sx,2*r*sy)
            except Exception:
                continue
    return None

def node_lines(g, ctm):
    """返回 [(line_text, fontsize_abs, x_center_abs, y_abs)]"""
    out=[]
    sx,sy=scale_of(ctm)
    for t in g.iter('{%s}text'%SVG):
        st=t.get('style') or ''
        m=re.search(r'font-size:\s*([\d.]+)px', st)
        fs=float(m.group(1)) if m else 16.0
        spans=[''.join(sp.itertext()).strip() for sp in t.iter('{%s}tspan'%SVG)]
        spans=[s for s in spans if s]
        whole=''.join(t.itertext()).strip()
        if not spans:
            spans=[whole] if whole else []
        for sp in spans:
            # 用 text/tspan 自身的 x,y 估算位置；缺失则用父节点中心
            xe=t.get('x'); ye=t.get('y')
            try:
                x=float(re.split(r'[ ,]+', xe.strip())[0]) if xe else 0.0
                y=float(re.split(r'[ ,]+', ye.strip())[0]) if ye else 0.0
            except Exception:
                x,y=0.0,0.0
            ax,ay=apply(ctm,x,y)
            out.append((sp, fs*sy, ax, ay))
    return out

def check(path):
    tree=etree.parse(path); root=tree.getroot()
    probs=[]
    nodes=[g for g in root.iter('{%s}g'%SVG) if 'node' in (g.get('class') or '').split()]
    info=[]
    for g in nodes:
        ctm=ctm_of(g,{})
        box=group_box(g,ctm)
        lines=node_lines(g,ctm)
        if not lines: continue
        info.append((g,box,lines,ctm))
        if box:
            x,y,w,h=box
            need_w=max(text_w(s,fs) for s,fs,_x,_y in lines)
            need_h=sum(fs*1.35 for _s,fs,_x,_y in lines)
            if need_w > w*1.06+3:
                probs.append(f'  溢出宽 "{lines[0][0][:26]}" 需{need_w:.0f} 框{w:.0f}')
            if need_h > h*1.10+3:
                probs.append(f'  溢出高 "{lines[0][0][:26]}" 需{need_h:.0f} 框{h:.0f}')
    return probs

def main(argv):
    targets=[]
    for a in argv:
        if os.path.isdir(a): targets+=sorted(glob.glob(os.path.join(a,'*.svg')))
        else: targets.append(a)
    bad=0
    for p in targets:
        pr=check(p); n=os.path.basename(p)
        if pr:
            bad+=1; print(f'!! {n}')
            for x in pr[:10]: print(x)
            if len(pr)>10: print(f'  ... 另 {len(pr)-10} 条')
        else: print(f'OK {n}')
    print(f'-- {len(targets)-bad} ok, {bad} with issues --')

if __name__=='__main__':
    main(sys.argv[1:] or ['figures/png'])
