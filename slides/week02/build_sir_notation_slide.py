# -------------------------------------------------------------
# Course : STA 6222 – Models for Disease Transmission and Management
# Week   : 02 – Classical Epidemic Models: SIR
# Script : build_sir_notation_slide.py
# Purpose: One slide of SIR notation (symbol, how to say it, meaning) in the
#          Lecture 02 style, using the Lecture 02 deck as the theme template.
# Usage  : python slides/week02/build_sir_notation_slide.py   (from repo root)
# -------------------------------------------------------------
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR

TEMPLATE = "docs/Lecture_02_Classical_Epidemic_Models_SIR.pptx"
OUT = "docs/Lecture_02_SIR_Notation_Slide.pptx"
NAVY, ACCENT, SLATE, BORDER, BADGE, WHITE = "0F172A", "0284C7", "475569", "E2E8F0", "EFF6FF", "FFFFFF"
S_C, I_C, R_C, RED = "2563EB", "DC2626", "16A34A", "B91C1C"
rgb = RGBColor.from_string

ROWS = [  # symbol, colour, say it, meaning
    ("S(t)", S_C, "“S of t”", "Susceptible: people who can still be infected, at time t"),
    ("I(t)", I_C, "“I of t”", "Infectious: people infected and able to transmit, at time t"),
    ("R(t)", R_C, "“R of t”", "Removed: recovered (immune), isolated or dead; no longer transmit"),
    ("N", NAVY, "“N”", "Total population, N = S + I + R (constant: closed population)"),
    ("s, i, r", NAVY, "“small s of t” …", "Proportions s = S/N, i = I/N, r = R/N, so s + i + r = 1"),
    ("dS/dt", NAVY, "“d S by d t”", "Rate of change of S: people per day (negative = S falling)"),
    ("β", NAVY, "“beta”", "Transmission rate: infections caused per infectious person per day in a fully susceptible population"),
    ("γ", NAVY, "“gamma”", "Recovery (removal) rate per day; 1/γ = mean infectious period"),
    ("R₀ = β/γ", NAVY, "“R nought”", "Basic reproduction number: secondary cases per case in a fully susceptible population"),
    ("Rₜ = R₀ s(t)", RED, "“R t” (or Rₑ, “R e”)", "Effective reproduction number at time t. Not the same as R(t)!"),
]

def text(slide, x, y, w, h, runs, size=12, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tb.word_wrap = True; tb.vertical_anchor = anchor
    for i, line in enumerate(runs):
        p = tb.paragraphs[0] if i == 0 else tb.add_paragraph()
        for t, col, bold in line:
            r = p.add_run(); r.text = t
            r.font.name = "Arial"; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = rgb(col)
    return tb

def card(slide, x, y, w, h, fill=WHITE, line=BORDER):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.06; s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    s.line.color.rgb = rgb(line); s.shadow.inherit = False
    return s

prs = Presentation(TEMPLATE)
layout = prs.slides[1].slide_layout  # content layout used in the deck (light background)
sldIdLst = prs.slides._sldIdLst
for sid in list(sldIdLst):  # drop the lecture slides, keep the theme
    prs.part.drop_rel(sid.rId); sldIdLst.remove(sid)
slide = prs.slides.add_slide(layout)
for ph in list(slide.placeholders):
    ph._element.getparent().remove(ph._element)

pill = card(slide, 0.5, 0.25, 1.9, 0.28, fill=BADGE, line=BADGE); pill.adjustments[0] = 0.5
text(slide, 0.5, 0.25, 1.9, 0.28, [[("STA 6222 • NOTATION", ACCENT, True)]], 8, MSO_ANCHOR.MIDDLE).paragraphs[0].alignment = 2
text(slide, 0.5, 0.55, 9, 0.5, [[("Reading the SIR Model: ", NAVY, False), ("Symbols & Pronunciation", ACCENT, False)]], 24)

# notation table
card(slide, 0.5, 1.15, 6.25, 4.2)
x0, y0, rh = 0.62, 1.22, 0.385
text(slide, x0, y0, 1.25, 0.3, [[("SYMBOL", SLATE, True)]], 8)
text(slide, x0 + 1.3, y0, 1.45, 0.3, [[("SAY IT", SLATE, True)]], 8)
text(slide, x0 + 2.8, y0, 3.2, 0.3, [[("WHAT IT REPRESENTS", SLATE, True)]], 8)
for k, (sym, col, say, meaning) in enumerate(ROWS):
    y = y0 + 0.27 + k * rh
    if k:
        ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x0), Inches(y), Inches(6.0), Inches(0.012))
        ln.fill.solid(); ln.fill.fore_color.rgb = rgb(BORDER); ln.line.fill.background(); ln.shadow.inherit = False
    text(slide, x0, y, 1.3, rh, [[(sym, col, True)]], 12, MSO_ANCHOR.MIDDLE)
    text(slide, x0 + 1.3, y, 1.5, rh, [[(say, SLATE, False)]], 9.5, MSO_ANCHOR.MIDDLE)
    text(slide, x0 + 2.8, y, 3.2, rh, [[(meaning, NAVY, False)]], 8.5, MSO_ANCHOR.MIDDLE)

# right: flow diagram + equations
card(slide, 6.95, 1.15, 2.55, 4.2)
text(slide, 7.05, 1.22, 2.35, 0.3, [[("THE MODEL", SLATE, True)]], 8)
for j, (lab, col) in enumerate([("S", S_C), ("I", I_C), ("R", R_C)]):
    b = card(slide, 7.12 + j * 0.8, 1.55, 0.5, 0.45, fill=col, line=col)
    tf = b.text_frame; tf.text = lab; r = tf.paragraphs[0].runs[0]
    r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = rgb(WHITE); r.font.name = "Arial"
    tf.paragraphs[0].alignment = 2
text(slide, 7.55, 1.98, 0.7, 0.25, [[("β S I / N", SLATE, False)]], 7.5)
text(slide, 8.42, 1.98, 0.6, 0.25, [[("γ I", SLATE, False)]], 7.5)
for j in range(2):
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(7.64 + j * 0.8), Inches(1.68), Inches(0.26), Inches(0.2))
    a.fill.solid(); a.fill.fore_color.rgb = rgb(SLATE); a.line.fill.background()
text(slide, 7.05, 2.35, 2.4, 1.3, [
    [("dS/dt", S_C, True), (" = − β S I / N", NAVY, False)],
    [("dI/dt", I_C, True), ("  = β S I / N − γ I", NAVY, False)],
    [("dR/dt", R_C, True), (" = γ I", NAVY, False)]], 11)
text(slide, 7.05, 3.25, 2.4, 1.95, [
    [("Say: ", ACCENT, True), ("“dS by dt equals minus beta S I over N”.", SLATE, False)],
    [("", SLATE, False)],
    [("Watch out: ", RED, True), ("R(t) is a compartment (people). Rₜ is a reproduction number (cases per case). R₀ is said “R nought” (UK/Kenya) or “R zero” (US).", SLATE, False)]], 8.5)

prs.save(OUT)
print("wrote", OUT)
