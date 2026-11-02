"""按浏览器真实文本宽度修正 Mermaid SVG 的节点文字溢出。

Mermaid 估宽用的字体与最终渲染字体不一致（CJK 尤其明显），
导致 flowchart / classDiagram 的节点框比文字窄。本脚本用 Chromium
真实测量每个节点文本的包围盒，对溢出的文本按需缩小 font-size，
再把修正后的 SVG 写回文件并重出 PNG。

用法：python svg_fit_text.py <svg...> [--scale 2]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

CHROME = "/usr/bin/chromium"
USERDATA = "/tmp/chr-fit"

JS = r"""
function fit(){
  const report=[];
  document.querySelectorAll('g.node').forEach(n=>{
    const shapes=[...n.querySelectorAll('rect,polygon,circle,ellipse')].filter(s=>{
      const b=s.getBoundingClientRect(); return b.width>2 && b.height>2;});
    if(!shapes.length) return;
    let L=1e9,R=-1e9;
    shapes.forEach(s=>{const b=s.getBoundingClientRect(); L=Math.min(L,b.left); R=Math.max(R,b.right);});
    const W=R-L;
    // 收集每个 text 元素及其实际宽度
    const items=[];
    n.querySelectorAll('text').forEach(t=>{
      if(!t.textContent.trim()) return;
      const b=t.getBoundingClientRect();
      items.push({el:t, w:b.width, l:b.left-L, r:R-b.right});
    });
    if(!items.length) return;
    // 取未溢出行的最小左内距作为理想内距（默认 7.5）
    const pads=items.filter(i=>i.l>1 && i.r>1).map(i=>Math.min(i.l,i.r));
    const pad=pads.length? Math.min(...pads) : 7.5;
    const avail=W-2*pad;
    let changed=0;
    const worst=Math.max(...items.map(i=>Math.max(i.w-avail,0)));
    if(worst>0.4){
      items.forEach(i=>{
        if(i.w<=avail+0.4) return;
        const cur=parseFloat(getComputedStyle(i.el).fontSize)||16;
        const f=Math.max(0.62, avail/i.w);
        const nu=(cur*f).toFixed(2);
        i.el.style.fontSize=nu+'px';
        i.el.querySelectorAll('tspan').forEach(t=>{ t.style.fontSize=nu+'px'; });
        changed++;
      });
    }
    report.push({w:+W.toFixed(1), worst:+worst.toFixed(1), changed});
  });
  const svgEl=document.querySelector('svg');
  const pre=document.createElement('pre');
  pre.id='OUT';
  pre.textContent=JSON.stringify({report, svg: svgEl.outerHTML});
  document.body.appendChild(pre);
}
fit();
"""


def run(page_html_path, args):
    return subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
         "--no-first-run", "--disable-extensions", "--hide-scrollbars",
         f"--user-data-dir={USERDATA}", *args, f"file://{page_html_path}"],
        capture_output=True, timeout=180)


def load(svg_path):
    svg = Path(svg_path).read_text(encoding="utf-8")
    page = ("<!doctype html><meta charset='utf-8'>"
            "<style>body{margin:0}svg{display:block}</style>" + svg +
            "<script>" + JS + "</script>")
    tmp = Path("/tmp/_fit.html")
    tmp.write_text(page, encoding="utf-8")
    r = run(tmp, ["--virtual-time-budget=8000", "--dump-dom"])
    dom = r.stdout.decode("utf-8", "replace")
    m = re.search(r'<pre id="OUT">(.*?)</pre>', dom, re.S)
    if not m:
        return None, None
    raw = (m.group(1).replace("&quot;", '"').replace("&amp;", "&")
           .replace("&lt;", "<").replace("&gt;", ">"))
    data = json.loads(raw)
    return data["svg"], data["report"]


def to_png(svg_text, out_png, scale=2):
    vb = re.search(r'viewBox="([\d.\-\s,]+)"', svg_text)
    vw, vh = [float(x) for x in vb.group(1).replace(",", " ").split()][2:]
    w, h = int(round(vw)) + 32, int(round(vh)) + 32
    page = ("<!doctype html><meta charset='utf-8'>"
            "<style>body{margin:0;padding:16px;background:#fff}"
            f"svg{{display:block;width:{vw:.0f}px;height:{vh:.0f}px}}</style>" + svg_text)
    tmp = Path("/tmp/_fitpng.html")
    tmp.write_text(page, encoding="utf-8")
    r = run(tmp, [f"--window-size={w},{h}",
                  f"--force-device-scale-factor={scale}",
                  "--virtual-time-budget=6000",
                  f"--screenshot={out_png}"])
    return r.returncode == 0 and Path(out_png).exists()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    scale = 2
    if "--scale" in sys.argv:
        scale = int(sys.argv[sys.argv.index("--scale") + 1])
    for p in args:
        p = Path(p)
        new_svg, report = load(p)
        if new_svg is None:
            print(f"FAIL {p.name}: no output")
            continue
        p.write_text(new_svg, encoding="utf-8")
        png = p.with_suffix(".png")
        ok = to_png(new_svg, png, scale)
        tot = sum(r["changed"] for r in report)
        worst = max([r["worst"] for r in report] or [0])
        print(f"OK   {p.stem}: nodes={len(report)} fixed={tot} worst_over={worst:.1f} png={ok}")


if __name__ == "__main__":
    main()
