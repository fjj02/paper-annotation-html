"""从 PDF 裁切图片，并生成可直接粘进批注 HTML 的 <figure> 片段。

用法：
  1) 提取 PDF 内嵌位图（论文插图多为嵌入图片）
     python extract_figures.py in.pdf out_dir --mode embedded

  2) 矢量图 / 多面板图：按页面区域渲染（坐标单位 pt，原点在页面左上角）
     python extract_figures.py in.pdf out_dir --mode region --page 2 --rect "50,80,560,430" --dpi 300

  3) 需要单文件 HTML 时加 --base64，img 的 src 直接内嵌，不再引用外部文件
     python extract_figures.py in.pdf out_dir --mode region --page 2 --rect "50,80,560,430" --base64

输出：图片文件（或仅片段）+ 控制台账单 stdout，最后打印一个完整 <figure> 片段。
"""

import argparse
import base64
import os
import sys

try:
    import pymupdf as fitz
except ImportError:  # 老版本只有 fitz
    import fitz


def rect_from_str(s):
    parts = [float(x) for x in s.replace(" ", "").split(",")]
    if len(parts) != 4:
        raise ValueError("--rect 需为 x0,y0,x1,y1")
    return fitz.Rect(*parts)


def save_image(data, path):
    with open(path, "wb") as f:
        f.write(data)
    return path


def embedded_images(doc, outdir, min_side):
    os.makedirs(outdir, exist_ok=True)
    seen, saved = set(), []
    for pno in range(len(doc)):
        page = doc[pno]
        for img in page.get_images(full=True):
            xref, w, h = img[0], img[2], img[3]
            if xref in seen or min(w, h) < min_side:  # 短边过滤，排除书眉竖条等碎片
                continue
            seen.add(xref)
            try:
                pix = fitz.Pixmap(doc, xref)
                if pix.n - pix.alpha >= 4:  # CMYK -> RGB
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                name = f"p{pno + 1:02d}_x{xref}_{w}x{h}.png"
                path = os.path.join(outdir, name)
                pix.save(path)
                saved.append((pno + 1, path, w, h))
            except Exception as e:  # 少数嵌入图无法解码，跳过并提示
                print(f"[skip] page {pno + 1} xref {xref}: {e}", file=sys.stderr)
    return saved


def render_region(doc, outdir, page_no, rect, dpi):
    os.makedirs(outdir, exist_ok=True)
    page = doc[page_no - 1]
    if rect is None:
        rect = page.rect
    clip = fitz.Rect(rect) & page.rect
    pix = page.get_pixmap(clip=clip, dpi=dpi)
    path = os.path.join(
        outdir, f"p{page_no:02d}_r{int(clip.y0)}-{int(clip.y1)}_{dpi}dpi.png"
    )
    pix.save(path)
    return [(page_no, path, pix.width, pix.height)]


def figure_fragment(path, caption_en, caption_zh, alt, inline_base64):
    src = path
    if inline_base64:
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        src = f"data:image/png;base64,{b64}"
    cap = ""
    if caption_en or caption_zh:
        cap = (
            f'\n    <figcaption><span class="cap-en">{caption_en}</span>'
            f'<span class="cap-zh">{caption_zh}</span></figcaption>'
        )
    return (
        f'<figure class="figure-wide">\n'
        f'    <img src="{src}" alt="{alt or caption_en or "论文插图"}">{cap}\n'
        f"</figure>"
    )


def main():
    ap = argparse.ArgumentParser(description="PDF 图片裁切 + <figure> 片段生成")
    ap.add_argument("pdf")
    ap.add_argument("outdir")
    ap.add_argument("--mode", choices=["embedded", "region"], default="embedded")
    ap.add_argument("--page", type=int, help="region 模式：页码，从 1 开始")
    ap.add_argument("--rect", help="region 模式：x0,y0,x1,y1（pt）")
    ap.add_argument("--dpi", type=int, default=240, help="region 模式渲染分辨率")
    ap.add_argument("--min-side", type=int, default=240, help="embedded 模式最小边像素")
    ap.add_argument("--base64", action="store_true", help="img 内嵌 base64（保持单文件）")
    ap.add_argument("--caption", default="", help="英文图注")
    ap.add_argument("--caption-zh", default="", help="中文图注")
    ap.add_argument("--alt", default="")
    args = ap.parse_args()

    doc = fitz.open(args.pdf)
    if args.mode == "embedded":
        saved = embedded_images(doc, args.outdir, args.min_side)
    else:
        if not args.page:
            ap.error("region 模式需要 --page")
        saved = render_region(
            doc, args.outdir, args.page, rect_from_str(args.rect) if args.rect else None, args.dpi
        )

    if not saved:
        print("未找到可用图片：改用 region 模式按区域渲染，或手工截图。", file=sys.stderr)
        return 1

    print(f"共导出 {len(saved)} 张：")
    for pno, path, w, h in saved:
        print(f"  p{pno}  {w}x{h}  {path}")

    print("\n--- 第一个 <figure> 片段（可直接粘入 HTML）---")
    print(figure_fragment(saved[0][1], args.caption, args.caption_zh, args.alt, args.base64))
    return 0


if __name__ == "__main__":
    sys.exit(main())
