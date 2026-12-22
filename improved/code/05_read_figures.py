"""Read the plotted points of Figures 4.1, 4.3, 4.4 and 4.6 from the report's PDF edition. They are vector drawings, so no pixel is measured.
Needs PyMuPDF. Usage: python3 05_read_figures.py <report.pdf> <output csv>
PDF: https://assets.claude.com/096d94c1a91c6480806d8f24b2344c7e2a4bc666.pdf"""
import csv, math, os, sys
try:
    import fitz
except ImportError:
    sys.exit("PyMuPDF is needed: pip install pymupdf")
if len(sys.argv) != 3 or not os.path.exists(sys.argv[1]):
    sys.exit("Usage: python3 05_read_figures.py <report.pdf> <output csv>. Download the report PDF first "
             "(address and sha256 in inputs/SOURCES.tsv, last row); it is not in this repository.")

doc = fitz.open(sys.argv[1])
SERIES = {"Claude.ai": (.85, .47, .34), "API": (.42, .61, .80)}
near = lambda f, c: f is not None and max(abs(a - b) for a, b in zip(f, c)) < .02
mid = lambda r: ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
lin = lambda p0, v0, p1, v1: lambda p: v0 + (p - p0) * (v1 - v0) / (p1 - p0)
rows = []


def dots(page, figure, box, fx, fy, legend):
    """box: drawing area. legend: area of the legend, whose markers are not data."""
    for name, colour in SERIES.items():
        for g in doc[page - 1].get_drawings():
            x, y = mid(g["rect"])
            if near(g.get("fill"), colour) and g["rect"].width < 8 and box[0] < x < box[2] and box[1] < y < box[3] \
                    and not (legend[0] < x < legend[2] and legend[1] < y < legend[3]):
                rows.append((figure, page, name, fx(x), fy(y)))


# axis positions: the grid lines of each panel (PDF points) and the values printed beside them
logy = lin(373.98, math.log(4), 322.33, math.log(10))
dots(39, "4.1 speedup by schooling", (90, 231, 297, 375), lin(94.11, 6, 278.70, 16), lambda y: math.exp(logy(y)), (90, 231, 130, 250))
dots(39, "4.1 success by schooling", (324, 231, 531, 375), lin(327.64, 6, 512.22, 16), lin(368.94, 45, 252.22, 70), (485, 231, 531, 251))
dots(41, "4.3 success by hours alone", (98, 154, 532, 391), lin(108.21, 0, 512.89, 8), lin(377.84, 45, 183.55, 70), (445, 154, 532, 180))
diagonal = next(g["rect"] for g in doc[43].get_drawings() if g["rect"].width > 300 and "[ " in (g.get("dashes") or "") and "3" in g["dashes"])
for g in doc[43].get_drawings():                                          # Figure 4.4: the 45 degree line runs from (0, 0) to (100, 100)
    if near(g.get("fill"), (.275, .51, .706)) and g["rect"].width < 8:
        x, y = mid(g["rect"])
        rows.append(("4.4 effective coverage by task coverage", 44, "Claude.ai", lin(diagonal.x0, 0, diagonal.x1, 100)(x), lin(diagonal.y1, 0, diagonal.y0, 100)(y)))
fx, fy = lin(282.87, 1.0, 404.05, 1.5), lin(348.97, .5, 157.92, 3.0)
for g in doc[49].get_drawings():                                          # Figure 4.6: each curve is 49 straight pieces, linear between them
    name = next((n for n, c in (("Claude.ai", (.85, .47, .34)), ("API", (.29, .56, .89))) if near(g.get("color"), c)), None)
    if name and g["rect"].width > 200:
        pts = [(fx(i[1].x), fy(i[1].y)) for i in g["items"]] + [(fx(g["items"][-1][2].x), fy(g["items"][-1][2].y))]
        what = "4.6 success adjusted" if "4" in g["dashes"] else "4.6 not adjusted"
        for s in (.5, .75, 1.0, 1.25, 1.5, 2.0):
            (x0, y0), (x1, y1) = next((p, q) for p, q in zip(pts, pts[1:]) if p[0] - 1e-3 <= s <= q[0] + 1e-3)
            rows.append((what, 50, name, s, lin(x0, y0, x1, y1)(s)))
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["figure", "page", "platform", "x", "y"])
    w.writerows((a, b, c, f"{x:.4f}", f"{y:.4f}") for a, b, c, x, y in sorted(rows))
