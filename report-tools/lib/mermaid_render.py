"""Mermaid → SVG/PNG（Linux 无头 Chromium 版，基于 docs/diagrams/render_mermaid.py 改写）。

与原脚本的差异：
  1. 浏览器固定 /usr/bin/chromium（本机无 Chrome/Edge），并强制 --user-data-dir；
  2. 两遍渲染：先 dump-dom 拿到 viewBox，再按图形真实尺寸截图，避免大图被裁；
  3. htmlLabels 关闭（沿用原脚本经验：开启时 foreignObject 里的 <br> 会让 SVG 非法 XML）。

用法：python mermaid_render.py <mmd...> --out <dir>
"""
import html
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME = os.environ.get("CHROME_PATH")
if not CHROME:
    for cand in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/usr/bin/chromium",
        "/usr/bin/google-chrome",
    ]:
        if Path(cand).exists():
            CHROME = cand
            break
if not CHROME:
    CHROME = "/usr/bin/chromium"
# 仓库自带 mermaid.min.js；换机器/MERMAID_JS 环境变量可覆盖
MERMAID_JS = os.environ.get(
    "MERMAID_JS",
    str(Path(__file__).resolve().parent / "mermaid.min.js"),
)
USERDATA = os.environ.get("CHROME_USER_DATA_DIR", str(Path(tempfile.gettempdir()) / "chr-mmd"))


def strip_comments(text):
    return "\n".join(l for l in text.splitlines() if not l.strip().startswith("%%"))


def run_chrome(args, timeout=180):
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
           "--no-first-run", "--disable-extensions",
           "--hide-scrollbars", "--default-background-color=FFFFFFFF",
           f"--user-data-dir={USERDATA}", *args]
    return subprocess.run(cmd, capture_output=True, timeout=timeout)


HTML_TMPL = ("<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>"
             "<style>body{margin:0;padding:0;background:#fff;}"
             "pre{margin:0;}</style></head><body>"
             "<pre class='mermaid'>__SRC__</pre>"
             "<script src='file://__JS__'></script>"
             "<script>mermaid.initialize({startOnLoad:true,theme:'default',"
             "flowchart:{useMaxWidth:false,htmlLabels:false,curve:'basis'},"
             "class:{useMaxWidth:false},"
             "sequence:{useMaxWidth:false,wrap:false},"
             "state:{useMaxWidth:false},"
             "er:{layoutDirection:'TB',minEntityWidth:120,minEntityHeight:60,"
             "entityPadding:14,useMaxWidth:false}});</script>"
             "</body></html>")


def render(mmd_path, out_dir, scale=2):
    src = strip_comments(Path(mmd_path).read_text(encoding='utf-8')).strip()
    work = Path(tempfile.mkdtemp(prefix='mmd-'))
    hp = work / 'd.html'
    js_uri = Path(MERMAID_JS).resolve().as_uri()
    page = (HTML_TMPL.replace('__SRC__', html.escape(src, quote=False))
            .replace('file://__JS__', js_uri).replace('__JS__', js_uri))
    hp.write_text(page, encoding='utf-8')

    r = run_chrome(['--virtual-time-budget=20000', '--window-size=3200,2600',
                    '--dump-dom', hp.resolve().as_uri()])
    dom = r.stdout.decode('utf-8', 'replace')
    if '<svg' not in dom:
        return None, ('NO_SVG', dom[:400])
    svg = dom[dom.index('<svg'):dom.rindex('</svg>') + 6]

    vb = re.search(r'viewBox="([\d.\-\s,]+)"', svg)
    if not vb:
        return None, ('NO_VIEWBOX', svg[:300])
    vw, vh = [float(x) for x in vb.group(1).replace(',', ' ').split()][2:]

    svg = re.sub(r'\swidth="[^"]*"', '', svg, count=1)
    svg = re.sub(r'\sheight="[^"]*"', '', svg, count=1)
    svg = svg.replace('<svg', f'<svg width="{vw:.0f}" height="{vh:.0f}"', 1)
    if 'xmlns=' not in svg[:400]:
        svg = svg.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    svg = svg.replace('>', f'><rect x="0" y="0" width="{vw:.0f}" height="{vh:.0f}" fill="#fff"/>', 1)

    stem = Path(mmd_path).stem
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sp = (out_dir / f'{stem}.svg').resolve()
    sp.write_text(svg, encoding='utf-8')

    pad = 16
    pp = (out_dir / f'{stem}.png').resolve()
    if pp.exists():
        pp.unlink()
    run_chrome([f'--force-device-scale-factor={scale}',
                f'--window-size={int(vw) + pad},{int(vh) + pad}',
                f'--screenshot={pp.resolve().as_posix()}', sp.resolve().as_uri()])
    if not pp.exists():
        return None, ('NO_PNG', '')
    d = pp.read_bytes()
    return (stem, int(vw), int(vh), int.from_bytes(d[16:20], 'big'),
            int.from_bytes(d[20:24], 'big')), None


def main():
    args = sys.argv[1:]
    out = '/tmp/figs'
    if '--out' in args:
        out = args[args.index('--out') + 1]
        args = [a for a in args if a not in (out, '--out')]
    ok = bad = 0
    for p in args:
        res, err = render(p, out)
        if res:
            print(f'  OK   {res[0]}: svg {res[1]}x{res[2]} → png {res[3]}x{res[4]}')
            ok += 1
        else:
            print(f'  FAIL {Path(p).name}: {err[0]} {err[1][:200]}')
            bad += 1
    print(f'--- {ok} ok, {bad} failed ---')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
