"""Render PDF pages to PNG so any agent that can look at images can read tables, matrices and charts.

Usage: python3 pdf_pages.py slides.pdf [pages] [outdir]
  pages: "all" (default) or e.g. "3,12,18-24"      outdir: default ./pages
Also prints each page's extracted text length, so pages that are mostly pictures (little text) stand out.
Uses pdftoppm (poppler) if present, otherwise pypdfium2 (pip install pypdfium2).
"""
import os, shutil, subprocess, sys


def parse(spec, n):
    if spec in (None, "", "all"):
        return list(range(1, n + 1))
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += range(int(a), int(b) + 1)
        else:
            out.append(int(part))
    return [p for p in out if 1 <= p <= n]


def main():
    pdf = sys.argv[1]
    spec = sys.argv[2] if len(sys.argv) > 2 else "all"
    outdir = sys.argv[3] if len(sys.argv) > 3 else "pages"
    os.makedirs(outdir, exist_ok=True)
    try:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(pdf)
        n = len(doc)
    except ImportError:
        doc = None
        info = subprocess.check_output(["pdfinfo", pdf]).decode()
        n = int([l for l in info.splitlines() if l.startswith("Pages:")][0].split()[1])
    pages = parse(spec, n)
    for p in pages:
        out = os.path.join(outdir, f"page_{p:03d}.png")
        if shutil.which("pdftoppm"):
            subprocess.check_call(["pdftoppm", "-f", str(p), "-l", str(p), "-r", "80", "-png", "-singlefile", pdf, out[:-4]])
        elif doc is not None:
            doc[p - 1].render(scale=80 / 72).to_pil().save(out)
        else:
            raise SystemExit("Need pdftoppm (poppler-utils) or `pip install pypdfium2`.")
        txt = ""
        if doc is not None:
            txt = doc[p - 1].get_textpage().get_text_range()
        print(f"{out}  text chars: {len(txt.strip()) if doc is not None else '?'}")


if __name__ == "__main__":
    main()
