# -*- coding: utf-8 -*-
"""Build the A1 portrait poster as an editable PPTX (594 x 841 mm). v2 - cursor flow."""
import os
from pathlib import Path
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

HERE = Path(__file__).resolve().parent
PROJ = Path(os.environ.get("MATH_PROJECT", HERE.parent))
FIG = HERE / "figures"
FIG.mkdir(parents=True, exist_ok=True)
FIG = str(FIG)
OUT = str(HERE / "poster_sparse_pca_xiamen.pptx")


W, H = 594, 841
ML, MR = 22, 22
CW = 172
CX = [22, 211, 400]

NAVY = RGBColor(0x2C, 0x56, 0x68)
NAVY2 = RGBColor(0x3A, 0x6B, 0x7E)
TEAL = RGBColor(0x2A, 0x7F, 0x8F)
AMBER = RGBColor(0xD9, 0x82, 0x2B)
INK = RGBColor(0x14, 0x24, 0x30)
BODY = RGBColor(0x22, 0x30, 0x3A)
GREY = RGBColor(0x5A, 0x6B, 0x7A)
LGREY = RGBColor(0x8A, 0x99, 0xA5)
RULE = RGBColor(0xD8, 0xE1, 0xE7)
PALE = RGBColor(0xF1, 0xF5, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALEBLUE = RGBColor(0x9F, 0xBE, 0xD1)
FONT = "Arial"

prs = Presentation()
prs.slide_width, prs.slide_height = Mm(W), Mm(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])


def rect(x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, adj=None):
    s = slide.shapes.add_shape(shape, Mm(x), Mm(y), Mm(w), Mm(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(0.4)
    s.shadow.inherit = False
    if adj is not None:
        try:
            s.adjustments[0] = adj
        except Exception:
            pass
    return s


def text(x, y, w, h, size=18, color=BODY, bold=False, italic=False, align=PP_ALIGN.LEFT,
         spacing=1.05, wrap=True):
    tb = slide.shapes.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    return tb, tf, p


def run(p, s, size=18, color=BODY, bold=False, italic=False, spc=None):
    r = p.add_run()
    r.text = s
    f = r.font
    f.name = FONT; f.size = Pt(size); f.bold = bold; f.italic = italic
    f.color.rgb = color
    if spc:
        f._rPr.set("spc", spc)
    return r


def para(tf):
    return tf.add_paragraph()


def bullet(p, indent_mm=4.6, color=TEAL):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Mm(indent_mm))))
    pPr.set("indent", str(int(-Mm(indent_mm))))
    el = etree.SubElement(pPr, qn("a:buClr"))
    c = etree.SubElement(el, qn("a:srgbClr")); c.set("val", "%02X%02X%02X" % (color[0], color[1], color[2]))
    f = etree.SubElement(pPr, qn("a:buFont")); f.set("typeface", "Arial")
    ch = etree.SubElement(pPr, qn("a:buChar")); ch.set("char", "\u2022")


# ------------------------------------------------------------------ header
rect(0, 0, W, 146, fill=NAVY)
rect(0, 146, W, 3, fill=AMBER)

_, tf, p = text(ML, 24, 430, 12)
run(p, "MATHEMATICS  &  BIG DATA  \u00b7  COURSE PROJECT  \u00b7  POSTER SESSION", 11.5, PALEBLUE, True, spc="160")

_, tf, p = text(ML, 40, 400, 30, spacing=0.98)
run(p, "Sparse PCA for Interpretable", 40, WHITE, True)
p2 = para(tf); p2.line_spacing = 0.98
run(p2, "Urban Mobility", 40, WHITE, True)

_, tf, p = text(ML, 92, 430, 18)
run(p, "A level axis, three timing modes \u2014 and a demand classifier \u2014 for", 16.5, PALEBLUE)
p2 = para(tf)
run(p2, "Xiamen shared bicycles at the weekday morning peak", 16.5, PALEBLUE)

_, tf, p = text(350, 30, 222, 16, align=PP_ALIGN.RIGHT)
run(p, "Shimo Wang", 17.5, WHITE, True)
run(p, "   \u00b7   ID 1306043", 14.5, PALEBLUE)
_, tf, p = text(350, 45, 222, 14, align=PP_ALIGN.RIGHT)
run(p, "Wenzhou-Kean University", 14, PALEBLUE)
_, tf, p = text(350, 50, 222, 14, align=PP_ALIGN.RIGHT)
run(p, "wangshimo@kean.edu", 14, PALEBLUE)

# ------------------------------------------------------------------ flow line
TOP = 165


def section(x, y, num, title, w=CW):
    rect(x, y, 9.5, 9.5, fill=NAVY, shape=MSO_SHAPE.OVAL)
    _, tf, p = text(x, y + 1.7, 9.5, 6, align=PP_ALIGN.CENTER)
    run(p, num, 10.5, WHITE, True)
    _, tf, p = text(x + 13.5, y - 1.7, w - 13.5, 12)
    run(p, title, 22, NAVY, True, spc="8")
    rect(x, y + 13.2, w, 0.6, fill=RULE)
    return y + 19.5


def body(tf, items, size=17.5, spacing=1.1, gap_after=5):
    first = True
    for kind, s in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = spacing
        p.space_after = Pt(gap_after)
        if kind == "b":
            bullet(p); run(p, s, size, BODY)
        elif kind == "lead":
            run(p, s, size + 1, NAVY, True)
        elif kind == "q":
            run(p, s, size, INK, False)
        else:
            run(p, s, size, BODY)


# ================================================================== COLUMN 1
x = CX[0]
y = section(x, TOP, "1", "Two questions")


def qblock(qy, tag, head, detail=""):
    rect(x, qy, 13, 13, fill=TEAL, shape=MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.18)
    _, tf, p = text(x, qy + 2.7, 13, 8, align=PP_ALIGN.CENTER)
    run(p, tag, 9.5, WHITE, True)
    _, tf, p = text(x + 17, qy - 1.2, CW - 17, 10)
    run(p, head, 16.5, NAVY, True)
    if detail:
        _, tf, p = text(x + 17, qy + 8.6, CW - 17, 24, spacing=1.08)
        run(p, detail, 14, BODY)


qblock(190, "Q1", "Interpretability \u2014 can the profile be read?")
qblock(216, "Q2", "Applicability \u2014 can it predict and dispatch?")

y = section(x, 242, "2", "Data and design")
_, tf, p = text(x, y, CW, 52)
body(tf, [
    ("b", "Xiamen orders + geofences (Zenodo, 2025); five weekdays, 06:00\u201310:00."),
    ("b", "220,675 unlock events \u2192 500 m grid, 450 cells; 287 kept (\u226520 trips/day) \u00d7 4 hourly counts."),
    ("b", "Hour columns z-scored.  n = 287, p = 4 \u2014 interpretation, not compression."),
], size=16.5, spacing=1.06, gap_after=3)

slide.shapes.add_picture(FIG + r"\f_hourly.png", Mm(x), Mm(310), width=Mm(CW))
_, tf, p = text(x, 354, CW, 8)
run(p, "Fig. 1 \u2014 share of morning trips by start hour.", 12, GREY, False, True)

_, tf, p = text(x, 362, CW, 12, spacing=1.04)
body(tf, [
    ("b", "08:00 alone carries 45% of morning trips; 06:00 carries 8%."),
], size=12, spacing=1.04, gap_after=2)

y = section(x, 372, "3", "Sparse PCA")
slide.shapes.add_picture(FIG + r"\f_formula.png", Mm(x), Mm(395), width=Mm(CW))
_, tf, p = text(x, 428, CW, 52)
body(tf, [
    ("b", "\u03b1 = 0 is dense PCA; large \u03b1 leaves one hour per component and the multivariate shape is lost."),
    ("b", "\u03b1 = 0.01 sits at the knee (Fig. 2): 2.25 non-zero loadings per component, and two components still reconstruct 88% of the profile."),
    ("b", "Solver: scikit-learn SparsePCA \u2014 L1 on the loadings, unit-norm components; ten seeds give identical loadings."),
], size=15.5, spacing=1.05, gap_after=2.5)

y = section(x, 486, "4", "How much sparsity?")
slide.shapes.add_picture(FIG + r"\f_alpha.png", Mm(x), Mm(508), width=Mm(CW))
_, tf, p = text(x, 630, CW, 8, spacing=1.02)
run(p, "Fig. 2 \u2014 sparsity against fidelity.", 12, GREY, False, True)

_, tf, p = text(x, 639, CW, 30, spacing=1.04)
body(tf, [
    ("b", "Teal (left axis): mean non-zero loadings per component. Orange (right): R\u00b2 of the two-component reconstruction."),
    ("b", "The knee is at \u03b1 = 0.01; by \u03b1 = 0.05 every component is a single hour \u2014 the multivariate shape is gone."),
], size=12.5, spacing=1.04, gap_after=2)

bx, by, bw, bh = x, 670, CW, 48
rect(bx, by, bw, bh, fill=PALE)
rect(bx, by, 2.2, bh, fill=TEAL)
_, tf, p = text(bx + 7, by + 6, bw - 13, bh - 10, spacing=1.05)
run(p, "One axis for size, three for shape.", 15, NAVY, True)
p2 = para(tf); p2.line_spacing = 1.05; bullet(p2)
run(p2, "PC1 loads positively on every hour \u2014 it ranks the level of demand.", 12.5, BODY)
p3 = para(tf); p3.line_spacing = 1.05; bullet(p3)
run(p3, "PC2\u2013PC4 peak on single hours (PC3/PC4 keep a 07:00 dip) \u2014 they describe when the cell peaks.", 12.5, BODY)
p4 = para(tf); p4.line_spacing = 1.05; bullet(p4)
run(p4, "That split is what makes the modes usable.", 12.5, BODY)

# ================================================================== COLUMN 2
x = CX[1]
y = section(x, TOP, "5", "Four nameable modes")
slide.shapes.add_picture(FIG + r"\f_loadings.png", Mm(x), Mm(y + 1), width=Mm(CW))
_, tf, p = text(x, 277, CW, 8, spacing=1.04)
run(p, "Fig. 3 \u2014 dense (left) vs sparse (right) loadings.", 12, GREY, False, True)

_, tf, p = text(x, 286, CW, 30, spacing=1.04)
body(tf, [
    ("b", "Each cell = one loading: red positive, blue negative, white exactly zero."),
    ("b", "Dense: all 16 non-zero \u2014 every component mixes all four hours, so none can be named."),
    ("b", "Sparse: 7 of 16 zero \u2014 PC1 is the level axis; PC2\u2013PC4 peak on 06:00, 09:00, 08:00 (PC3/PC4 keep a 07:00 dip)."),
], size=12.5, spacing=1.04, gap_after=2)

TY = 320
cols = [x, x + 50, x + 115, x + 143]
widths = [50, 65, 28, 29]
for cx_, cw_, h, al in zip(cols, widths, ["Mode", "Loads on", "Cells", "Trips/day"],
                           [PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT]):
    _, tf, p = text(cx_, TY, cw_, 6, align=al)
    run(p, h.upper(), 10, LGREY, True, spc="60")
rect(x, TY + 6, CW, 0.4, fill=RULE)

rows = [("Level \u2014 PC1", "all four hours", "287", "150"),
        ("Early-bird \u2014 PC2", "06:00 only", "144", "104"),
        ("Late-morning \u2014 PC3", "09:00, 07:00 dip", "116", "179"),
        ("Commuter \u2014 PC4", "08:00, 07:00 dip", "27", "271")]
ry = TY + 9
for i, (a, b, c, d) in enumerate(rows):
    if i % 2 == 0:
        rect(x - 1, ry - 1.3, CW + 2, 12.0, fill=RGBColor(0xF7, 0xFA, 0xFB))
    _, tf, p = text(cols[0], ry, widths[0], 8)
    run(p, a, 13.5, NAVY, True)
    _, tf, p = text(cols[1], ry, widths[1], 8)
    run(p, b, 13, BODY)
    _, tf, p = text(cols[2], ry, widths[2], 8, align=PP_ALIGN.RIGHT)
    run(p, c, 13, BODY)
    _, tf, p = text(cols[3], ry, widths[3], 8, align=PP_ALIGN.RIGHT)
    run(p, d, 13.5, NAVY, True)
    ry += 12.0
rect(x, ry - 1.3, CW, 0.4, fill=RULE)
_, tf, p = text(x, ry + 1.5, CW, 8)
run(p, "Cells assigned to the dominant of PC2\u2013PC4; trips/day = mean over cells in that mode.", 11, GREY, False, True)

y = section(x, 392, "6", "Where the modes sit")
slide.shapes.add_picture(FIG + r"\f_map.png", Mm(x), Mm(y + 1), width=Mm(CW))
_, tf, p = text(x, 564, CW, 9)
run(p, "Fig. 4 \u2014 colour = dominant mode (one of PC2\u2013PC4); dot area \u221d mean daily departures.", 12, GREY, False, True)

bx, by, bw, bh = x, 576, CW, 68
rect(bx, by, bw, bh, fill=PALE)
rect(bx, by, 2.2, bh, fill=AMBER)
_, tf, p = text(bx + 7, by + 6, bw - 13, bh - 10, spacing=1.05)
run(p, "Smooth in score, mixed in label.", 15, NAVY, True)
p2 = para(tf); p2.line_spacing = 1.05; bullet(p2)
run(p2, "Moran\u2019s I on the mode scores: 0.17\u20130.35 (p < 0.001) \u2014 timing varies smoothly in space.", 12.5, BODY)
p3 = para(tf); p3.line_spacing = 1.05; bullet(p3)
run(p3, "Only 44% of adjacent cells share a mode label (42% expected, p = 0.15) \u2014 the modes are interleaved, not zoned.", 12.5, BODY)
p4 = para(tf); p4.line_spacing = 1.05; bullet(p4)
run(p4, "A district-level plan averages over cells that peak at different hours; a cell-level plan does not.", 12.5, INK, True)

_, tf, p = text(x, 652, 58, 8)
run(p, "WHAT EACH MODE IMPLIES", 9.5, LGREY, True, spc="60")
_, tf, p = text(x, 662, CW, 50, spacing=1.08)
body(tf, [
    ("b", "Early-bird (144 cells) \u2014 stage bikes before 06:00."),
    ("b", "Late-morning (116) \u2014 hold the fleet until 09:00 instead of 07:00."),
    ("b", "Commuter (27) \u2014 concentrate everything on the 08:00 spike."),
], size=12.5, spacing=1.08, gap_after=2)

# ================================================================== COLUMN 3
x = CX[2]
y = section(x, TOP, "7", "Does sparsity cost accuracy?")
_, tf, p = text(x, y, CW, 20, spacing=1.03)
run(p, "Target: top 30% of morning demand (\u2265 172 departures/day) \u2014 86 of 287 cells. Six learners \u00d7 three representations, same 5-fold split, fixed defaults.", 13.5, BODY)
slide.shapes.add_picture(FIG + r"\f_ml2.png", Mm(x), Mm(205), width=Mm(CW))
_, tf, p = text(x, 300, CW, 14, spacing=1.03)
run(p, "Fig. 5 \u2014 every learner on every representation. Cell = mean F1 over 5 folds; fold SD runs 0.013\u20130.059, so gaps below ~0.03 are not distinguishable.", 12, GREY, False, True)

_, tf, p = text(x, 314, CW, 56)
body(tf, [
    ("b", "Sparse and dense land within 0.024 of each other for every learner \u2014 on accuracy the two are interchangeable."),
    ("b", "The ceiling is the raw profile (linear SVM 0.976): the label is nearly linearly separable on volume, so sparsity buys legibility, not accuracy."),
    ("b", "Random forest sits mid-table (0.952 \u00b1 0.03) yet still spends 76% of its splits on the level axis."),
], size=14.5, spacing=1.04, gap_after=3)

y = section(x, 380, "8", "From score to route")
_, tf, p = text(x, y, CW, 26, spacing=1.04)
run(p, "The ranking uses only the four hourly counts already collected: take the top cells of each mode before its peak \u2014 a dispatch list, not a forecast.", 13.5, BODY)
slide.shapes.add_picture(FIG + r"\f_dispatch.png", Mm(x), Mm(421), width=Mm(CW))
_, tf, p = text(x, 537, CW, 10, spacing=1.03)
run(p, "Fig. 6 \u2014 predicted probability that a cell is in the top 30% of morning demand.", 12, GREY, False, True)

_, tf, p = text(x, 547, CW, 24, spacing=1.04)
body(tf, [
    ("b", "Colour = predicted probability; dot size = mean daily departures. The 118.10\u2013118.15 corridor (dashed box) holds the strongest cells."),
    ("b", "Probabilities are in-sample \u2014 read them as a ranking aid for dispatch, not a forecast."),
], size=12, spacing=1.04, gap_after=2)

y = section(x, 578, "9", "Conclusion and limitations")
_, tf, p = text(x, y, CW, 40, spacing=1.06)
run(p, "Six learners on the raw, dense and sparse representations, one 5-fold split: sparse never trails dense by more than 0.024 F1, and the raw profile is the ceiling (0.976) \u2014 sparsity buys legibility, not accuracy. The classifier on the sparse basis catches 81 of 86 high-demand cells (97.2%), and all eight errors sit within 26 departures of the 172 cut.", 14.5, INK)

_, tf, p = text(x, 636, 100, 7)
run(p, "BENEFITS", 9.5, LGREY, True, spc="90")
_, tf, p = text(x, 645, CW, 26)
body(tf, [
    ("b", "No new data \u2014 the inputs are the four hourly counts already logged."),
    ("b", "Readable \u2014 every sparse axis is an hour; 76% of the forest\u2019s splits land on the level axis."),
    ("b", "Actionable \u2014 ranks the top cells of each mode before its peak (Fig. 6)."),
], size=12, spacing=1.02, gap_after=2)

_, tf, p = text(x, 671, 100, 7)
run(p, "LIMITATIONS", 9.5, LGREY, True, spc="90")
_, tf, p = text(x, 680, CW, 30)
body(tf, [
    ("b", "The label is built from the same four hours as the features: this tests whether the representation carries information, not forecast skill on a new day."),
    ("b", "Features are fitted once, before cross-validation (mild optimism), and every learner keeps fixed defaults; nested CV with tuning is the fix."),
    ("b", "Five weekdays, one city, one season; no weather, events or dock capacity. Sparse PCA is non-convex, though ten seeds agree here."),
], size=12, spacing=1.0, gap_after=2)

bx, by, bw, bh = x, 716, CW, 24
rect(bx, by, bw, bh, fill=NAVY)
_, tf, p = text(bx + 8, by, bw - 15, bh, spacing=1.05)
tf.vertical_anchor = MSO_ANCHOR.MIDDLE
run(p, "Rebalancing is a cell-level, time-specific decision \u2014 not a district average.", 12.5, WHITE)

# ================================================================== footer
FY = 746
rect(0, FY, W, H - FY, fill=NAVY)

_, tf, p = text(ML, FY + 8, 300, 8)
run(p, "REFERENCES", 10.5, PALEBLUE, True, spc="160")

refs = [
    "[1]  Zou, H., Hastie, T. & Tibshirani, R. (2006). Sparse principal component analysis. J. Comput. Graph. Statist. 15(2), 265\u2013286.",
    "[2]  Erichson, N. B., Zheng, P., Manohar, K., Brunton, S. L., Kutz, J. N. & Aravkin, A. Y. (2020). Sparse PCA via variable projection. SIAM J. Appl. Math. 80(2), 977\u20131002.",
    "[3]  Cai, J., Wen, Q., Chen, T., Xie, L., Yu, J. & Liu, Y. (2026). Comprehensive spatiotemporal dataset of shared bicycle operations in Xiamen China. Sci. Data 13, 217.",
    "[4]  Lei, X. & Yang, J. (2025). Dispatching strategy of shared bicycles for morning peak tidal travel based on spatial distribution. Sustain. Futures.",
    "[5]  Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. Biometrika 37(1\u20132), 17\u201323.",
]
_, tf, p = text(ML, FY + 22, 358, 66, spacing=1.05)
for i, s in enumerate(refs):
    pp = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    pp.line_spacing = 1.05
    pp.space_after = Pt(11)
    run(pp, s, 11.5, RGBColor(0xC3, 0xD3, 0xDE))

chip_x, chip_y, chip_w, chip_h = 400, FY + 15, 172, 27
rect(chip_x, chip_y, chip_w, chip_h, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.10)
_, tf, p = text(chip_x + 8, chip_y + 4.5, chip_w - 13, 7)
run(p, "CODE, FIGURES, POSTER", 9, GREY, True, spc="40")
_, tf, p = text(chip_x + 8, chip_y + 13.5, chip_w - 13, 10, spacing=0.95)
run(p, "github.com/MozziBrit/", 12, NAVY, True)
p2 = para(tf); p2.line_spacing = 0.95
run(p2, "Math3700_Project", 12, NAVY, True)

_, tf, p = text(400, FY + 47, 172, 24, spacing=1.15)
run(p, "Data: doi.org/10.5281/zenodo.17415891", 9, RGBColor(0xC3, 0xD3, 0xDE))
p2 = para(tf)
run(p2, "Python 3.13 \u00b7 scikit-learn 1.7 \u00b7 NumPy 2.3", 9, RGBColor(0x8F, 0xAA, 0xBC))

prs.save(OUT)
print("saved", OUT)



