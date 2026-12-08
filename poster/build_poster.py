# -*- coding: utf-8 -*-
"""Build the A1 portrait poster as an editable PPTX (594 x 841 mm). v2 - cursor flow."""
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

BASE = r"C:\Users\86189\Documents\deepseek-harness\default-workspace\poster_build"
FIG = BASE + r"\figs"
OUT = BASE + r"\poster_sparse_pca_xiamen.pptx"

W, H = 594, 841
ML, MR = 22, 22
CW = 172
CX = [22, 211, 400]

NAVY = RGBColor(0x0E, 0x22, 0x33)
NAVY2 = RGBColor(0x16, 0x35, 0x4A)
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
rect(0, 0, W, 101, fill=NAVY)
rect(0, 101, W, 3, fill=AMBER)

_, tf, p = text(ML, 15, 430, 12)
run(p, "MATHEMATICS  &  BIG DATA  \u00b7  COURSE PROJECT  \u00b7  POSTER SESSION", 11.5, PALEBLUE, True, spc="160")

_, tf, p = text(ML, 27, 400, 30, spacing=0.98)
run(p, "Sparse PCA for Interpretable", 40, WHITE, True)
p2 = para(tf); p2.line_spacing = 0.98
run(p2, "Urban Mobility", 40, WHITE, True)

_, tf, p = text(ML, 76, 430, 18)
run(p, "Four temporal modes \u2014 and a demand classifier \u2014 for Xiamen shared", 16.5, PALEBLUE)
p2 = para(tf)
run(p2, "bicycles at the weekday morning peak", 16.5, PALEBLUE)

_, tf, p = text(350, 22, 222, 16, align=PP_ALIGN.RIGHT)
run(p, "Shimo Wang", 17.5, WHITE, True)
run(p, "   \u00b7   ID 1306043", 14.5, PALEBLUE)
_, tf, p = text(350, 37, 222, 14, align=PP_ALIGN.RIGHT)
run(p, "Wenzhou-Kean University", 14, PALEBLUE)
_, tf, p = text(350, 50, 222, 14, align=PP_ALIGN.RIGHT)
run(p, "wangshimo@kean.edu", 14, PALEBLUE)

# ------------------------------------------------------------------ pipeline
PY, PH = 117, 31
steps = [("220,675\nunlock events", NAVY2), ("287 \u00d7 4\nhour-grid matrix", NAVY2),
         ("sparse PCA\n\u03b1 = 0.01", TEAL), ("4 modes\n+ level axis", TEAL),
         ("6 learners\n5-fold CV", NAVY), ("dispatch\npriority map", AMBER)]
gap = 3.0
sw = (W - ML - MR - gap * (len(steps) - 1)) / len(steps)
for i, (label, col) in enumerate(steps):
    shp = rect(ML + i * (sw + gap), PY, sw, PH, fill=col, shape=MSO_SHAPE.CHEVRON, adj=0.26)
    tf = shp.text_frame
    tf.word_wrap = False
    tf.margin_left = Mm(7); tf.margin_right = Mm(2)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; p.line_spacing = 0.95
    run(p, label, 12, WHITE, True, spc="20")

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
y = section(x, TOP, "1", "Two questions, two tests")


def qblock(qy, tag, head, detail):
    rect(x, qy, 13, 13, fill=TEAL, shape=MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.18)
    _, tf, p = text(x, qy + 2.7, 13, 8, align=PP_ALIGN.CENTER)
    run(p, tag, 9.5, WHITE, True)
    _, tf, p = text(x + 17, qy - 1.2, CW - 17, 10)
    run(p, head, 16.5, NAVY, True)
    _, tf, p = text(x + 17, qy + 8.6, CW - 17, 24, spacing=1.08)
    run(p, detail, 14, BODY)


qblock(187, "Q1", "Interpretation \u2014 can the profile be read?",
       "Dense PCA: 16 of 16 loadings non-zero, no component can be named. Sparse PCA: 7 of 16 are exactly zero, so each component points at one hour.")
qblock(226, "Q2", "Use \u2014 does it survive into decisions?",
       "The two decisions an operator actually makes: flag high-demand cells (\u00a77) and rank where to dispatch (\u00a78).")

_, tf, p = text(x, 258, CW, 20, spacing=1.05)
run(p, "Same 287 cells, same 5-fold split, same label \u2014 only the representation changes.", 12.5, GREY, False, True)

y = section(x, 276, "2", "Data and design")
_, tf, p = text(x, y, CW, 52)
body(tf, [
    ("b", "Xiamen orders + geofences (Zenodo, 2025); five weekdays, 06:00\u201310:00."),
    ("b", "220,675 unlock events on a 500 m grid \u2192 287 cells \u00d7 4 hourly counts (<20 trips dropped)."),
    ("b", "Hour columns z-scored.  n = 287, p = 4 \u2014 interpretation, not compression."),
], size=16.5, spacing=1.06, gap_after=3)

slide.shapes.add_picture(FIG + r"\f_hourly.png", Mm(x), Mm(344), width=Mm(CW))
_, tf, p = text(x, 380, CW, 8)
run(p, "Fig. 1 \u2014 share of morning trips by start hour", 12, GREY, False, True)

y = section(x, 394, "3", "Sparse PCA")
slide.shapes.add_picture(FIG + r"\f_formula.png", Mm(x), Mm(417), width=Mm(CW))
_, tf, p = text(x, 446, CW, 50)
body(tf, [
    ("b", "\u03b1 = 0 is dense PCA; large \u03b1 leaves one hour per component and the multivariate shape is lost."),
    ("b", "\u03b1 = 0.01 sits at the knee (Fig. 2): 2.25 non-zero loadings per component, 88% of the 2-D profile retained."),
    ("b", "Baseline: dense PCA, same matrix, same four components. Solver: scikit-learn SparsePCA; ten seeds give identical loadings."),
], size=15.5, spacing=1.05, gap_after=2.5)

y = section(x, 508, "4", "How much sparsity?")
slide.shapes.add_picture(FIG + r"\f_alpha.png", Mm(x), Mm(530), width=Mm(CW))
_, tf, p = text(x, 620, CW, 14, spacing=1.02)
run(p, "Fig. 2 \u2014 sparsity against fidelity: beyond \u03b1 \u2248 0.02 each component collapses onto a single hour.", 12, GREY, False, True)

bx, by, bw, bh = x, 640, CW, 56
rect(bx, by, bw, bh, fill=PALE)
rect(bx, by, 2.2, bh, fill=TEAL)
_, tf, p = text(bx + 7, by + 7, bw - 13, bh - 12, spacing=1.1)
tf.vertical_anchor = MSO_ANCHOR.MIDDLE
run(p, "One axis for size, three for shape.", 15, NAVY, True)
p2 = para(tf); p2.line_spacing = 1.1
run(p2, "PC1 loads positively on every hour, so it ranks the level of demand. PC2\u2013PC4 are contrasts between hours, so they describe when the cell peaks. That split is what makes the modes usable.", 13, BODY)

# ================================================================== COLUMN 2
x = CX[1]
y = section(x, TOP, "5", "Four nameable modes")
slide.shapes.add_picture(FIG + r"\f_loadings.png", Mm(x), Mm(y + 1), width=Mm(CW))
_, tf, p = text(x, 277, CW, 20, spacing=1.04)
run(p, "Fig. 3 \u2014 the same four components, dense (left) and sparse (right). Seven of sixteen loadings are exactly zero and every remaining component points at one hour.", 12, GREY, False, True)

TY = 300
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

y = section(x, 374, "6", "Where the modes sit")
slide.shapes.add_picture(FIG + r"\f_map.png", Mm(x), Mm(y + 1), width=Mm(CW))
_, tf, p = text(x, 546, CW, 9)
run(p, "Fig. 4 \u2014 dominant mode per cell; dot area \u221d mean daily departures.", 12, GREY, False, True)

bx, by, bw, bh = x, 558, CW, 68
rect(bx, by, bw, bh, fill=PALE)
rect(bx, by, 2.2, bh, fill=AMBER)
_, tf, p = text(bx + 7, by + 7, bw - 13, bh - 12, spacing=1.1)
tf.vertical_anchor = MSO_ANCHOR.MIDDLE
run(p, "Smooth in score, mixed in label.", 15, NAVY, True)
p2 = para(tf); p2.line_spacing = 1.1
run(p2, "Moran\u2019s I on the mode scores is 0.17\u20130.35 (p < 0.001): timing varies smoothly in space. Yet only 44% of adjacent cells share a mode label (42% expected, p = 0.15) \u2014 the modes are interleaved, not zoned.", 13, BODY)
p3 = para(tf); p3.line_spacing = 1.1
p3.space_before = Pt(3)
run(p3, "A district-level plan averages over cells that peak at different hours; a cell-level plan does not.", 13, INK, True)

_, tf, p = text(x, 634, 58, 8)
run(p, "WHAT EACH MODE IMPLIES", 9.5, LGREY, True, spc="60")
_, tf, p = text(x, 644, CW, 50, spacing=1.08)
run(p, "Early-bird (144 cells) \u2014 stage bikes before 06:00.", 12.5, BODY)
p2 = para(tf); p2.line_spacing = 1.08
run(p2, "Late-morning (116) \u2014 hold the fleet until 09:00 instead of 07:00.", 12.5, BODY)
p3 = para(tf); p3.line_spacing = 1.08
run(p3, "Commuter (27) \u2014 concentrate everything on the 08:00 spike.", 12.5, BODY)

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
_, tf, p = text(x, y, CW, 20, spacing=1.04)
run(p, "The forest ranks cells by P(high demand); the mode label says which hour. Used together: rebalance the top-ranked cells of each mode before its peak.", 13.5, BODY)
slide.shapes.add_picture(FIG + r"\f_dispatch.png", Mm(x), Mm(419), width=Mm(CW))
_, tf, p = text(x, 556, CW, 14, spacing=1.03)
run(p, "Fig. 6 \u2014 predicted probability of a top-30% cell; the 118.10\u2013118.15 corridor concentrates risk. Probabilities are in-sample, read as a ranking aid.", 12, GREY, False, True)

y = section(x, 576, "9", "What this does not show")
_, tf, p = text(x, y, CW, 56)
body(tf, [
    ("b", "The label is built from the same four hours as the features: this tests whether the representation carries information, not forecast skill on a new day."),
    ("b", "Features are fitted once, before cross-validation (mild optimism), and every learner keeps fixed defaults; nested CV with tuning is the fix."),
    ("b", "Five weekdays, one city, one season; no weather, events or dock capacity. Sparse PCA is non-convex, though ten seeds agree here."),
], size=13, spacing=1.03, gap_after=2)

bx, by, bw, bh = x, 648, CW, 56
rect(bx, by, bw, bh, fill=NAVY)
_, tf, p = text(bx + 8, by + 8, bw - 15, bh - 14, spacing=1.1)
tf.vertical_anchor = MSO_ANCHOR.MIDDLE
run(p, "TAKEAWAY", 11, PALEBLUE, True, spc="140")
p2 = para(tf); p2.line_spacing = 1.1
p2.space_before = Pt(3)
run(p2, "Across six learners, sparsity costs no significant accuracy \u2014 and it is the only basis whose axes are hours. The map then says the unit of rebalancing is the cell, not the district.", 14, WHITE)

# ================================================================== footer
FY = 746
rect(0, FY, W, H - FY, fill=NAVY)

_, tf, p = text(ML, FY + 8, 300, 8)
run(p, "REFERENCES", 10.5, PALEBLUE, True, spc="160")

refs_l = [
    "[1]  Zou, H., Hastie, T. & Tibshirani, R. (2006). Sparse principal component analysis. J. Comput. Graph. Statist. 15(2), 265\u2013286.",
    "[2]  Jolliffe, I. T., Trendafilov, N. T. & Uddin, M. (2003). A modified principal component technique based on the LASSO. J. Comput. Graph. Statist. 12(3), 531\u2013547.",
    "[3]  Erichson, N. B., Zheng, P., Manohar, K., Brunton, S. L., Kutz, J. N. & Aravkin, A. Y. (2020). Sparse PCA via variable projection. SIAM J. Appl. Math. 80(2), 977\u20131002.",
    "[4]  Breiman, L. (2001). Random forests. Machine Learning 45(1), 5\u201332.",
]
refs_r = [
    "[5]  Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. Biometrika 37(1\u20132), 17\u201323.",
    "[6]  Pedregosa, F. et al. (2011). Scikit-learn: machine learning in Python. JMLR 12, 2825\u20132830.",
    "[7]  Cai, J., Wen, Q., Chen, T., Xie, L., Yu, J. & Liu, Y. (2026). Comprehensive spatiotemporal dataset of shared bicycle operations in Xiamen China. Sci. Data 13, 217.",
    "[8]  Lei, X. & Yang, J. (2025). Dispatching strategy of shared bicycles for morning peak tidal travel based on spatial distribution. Sustain. Futures.",
]
for rx, block in ((ML, refs_l), (ML + 184, refs_r)):
    _, tf, p = text(rx, FY + 18, 176, 68, spacing=1.06)
    first = True
    for s in block:
        pp = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        pp.line_spacing = 1.1
        pp.space_after = Pt(3)
        run(pp, s, 10.5, RGBColor(0xC3, 0xD3, 0xDE))

chip_x, chip_y, chip_w, chip_h = 400, FY + 15, 172, 27
rect(chip_x, chip_y, chip_w, chip_h, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.10)
_, tf, p = text(chip_x + 8, chip_y + 4.5, chip_w - 13, 7)
run(p, "CODE, FIGURES, NOTEBOOKS", 9, GREY, True, spc="40")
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



