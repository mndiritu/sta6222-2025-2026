# -------------------------------------------------------------
# Course : STA 6222 – Models for Disease Transmission and Management
# Script : build_notation_slides.py
# Purpose: One-slide notation guides (symbol, how to say it, meaning) for
#          Lecture 02 (SIR) and Lecture 03 (SEIR), each in its deck's style,
#          using that deck as the theme template.
# Usage  : python slides/build_notation_slides.py   (from repo root)
# -------------------------------------------------------------
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR

NAVY, SLATE, BORDER, WHITE, RED = "0F172A", "475569", "E2E8F0", "FFFFFF", "B91C1C"
rgb = RGBColor.from_string

SIR = dict(
    template="docs/Lecture_02_Classical_Epidemic_Models_SIR.pptx", out="docs/Lecture_02_SIR_Notation_Slide.pptx",
    style="pill", accent="0284C7", title=("Reading the SIR Model: ", "Symbols & Pronunciation"),
    comps=[("S", "2563EB"), ("I", "DC2626"), ("R", "16A34A")], rates=["β S I / N", "γ I"],
    rows=[  # symbol, colour (None = navy, or compartment letter), say it, meaning
        ("S(t)", "S", "“S of t”", "Susceptible: people who can still be infected, at time t"),
        ("I(t)", "I", "“I of t”", "Infectious: people infected and able to transmit, at time t"),
        ("R(t)", "R", "“R of t”", "Removed: recovered (immune), isolated or dead; no longer transmit"),
        ("N", None, "“N”", "Total population, N = S + I + R (constant: closed population)"),
        ("s, i, r", None, "“small s of t” …", "Proportions s = S/N, i = I/N, r = R/N, so s + i + r = 1"),
        ("dS/dt", None, "“d S by d t”", "Rate of change of S: people per day (negative = S falling)"),
        ("β", None, "“beta”", "Transmission rate: infections caused per infectious person per day in a fully susceptible population"),
        ("γ", None, "“gamma”", "Recovery (removal) rate per day; 1/γ = mean infectious period"),
        ("R₀ = β/γ", None, "“R nought”", "Basic reproduction number: secondary cases per case in a fully susceptible population"),
        ("Rₜ = R₀ s(t)", RED, "“R t” (or Rₑ, “R e”)", "Effective reproduction number at time t. Not the same as R(t)!"),
    ],
    eqs=[("dS/dt", "S", " = − β S I / N"), ("dI/dt", "I", "  = β S I / N − γ I"), ("dR/dt", "R", " = γ I")],
    say="“dS by dt equals minus beta S I over N”.",
    warn="R(t) is a compartment (people). Rₜ is a reproduction number (cases per case). "
         "R₀ is said “R nought” (UK/Kenya) or “R zero” (US).",
)

SEIR = dict(
    template="docs/Lecture_03_SEIR_Models.pptx", out="docs/Lecture_03_SEIR_Notation_Slide.pptx",
    style="rule", accent="16697A", rule="FFA351", title=("Reading the SEIR Model: ", "Symbols & Pronunciation"),
    comps=[("S", "16697A"), ("E", "FFA351"), ("I", "E63946"), ("R", "06A77D")], rates=["βSI", "σE", "γI"],
    rows=[
        ("S(t)", "S", "“S of t”", "Susceptible: can still be infected, at time t"),
        ("E(t)", "E", "“E of t”", "Exposed: infected but not yet infectious (latent stage)"),
        ("I(t)", "I", "“I of t”", "Infectious: infected and able to transmit"),
        ("R(t)", "R", "“R of t”", "Recovered / removed: immune, isolated or dead"),
        ("S + E + I + R = 1", None, "“S plus E plus I plus R equals one”", "Here S, E, I, R are proportions of a closed population (multiply by N for numbers)"),
        ("β", None, "“beta”", "Transmission rate: new infections per infectious person per day when everyone is susceptible"),
        ("σ", "E", "“sigma”", "Rate of becoming infectious; 1/σ = mean latent period"),
        ("γ", None, "“gamma”", "Recovery rate; 1/γ = mean infectious period"),
        ("R₀ = β/γ", None, "“R nought”", "Basic reproduction number: unchanged by the latent period (no deaths)"),
        ("r", None, "“r” (growth rate)", "Early epidemic growth rate: (r + σ)(r + γ) = σβ; doubling time = ln 2 / r"),
    ],
    eqs=[("dS/dt", "S", " = − β S I"), ("dE/dt", "E", " = β S I − σ E"), ("dI/dt", "I", "  = σ E − γ I"), ("dR/dt", "R", " = γ I")],
    say="“dE by dt equals beta S I minus sigma E”.",
    warn="Latent period (infection → infectious) is not the incubation period (infection → symptoms). "
         "σ (“sigma”) is a rate, not the proportion s. Same growth rate r ⇒ larger R₀ under SEIR than SIR.",
)

def text(slide, x, y, w, h, runs, size=12, anchor=MSO_ANCHOR.TOP, align=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tb.word_wrap = True; tb.vertical_anchor = anchor
    for i, line in enumerate(runs):
        p = tb.paragraphs[0] if i == 0 else tb.add_paragraph()
        if align: p.alignment = align
        for t, col, bold in line:
            r = p.add_run(); r.text = t
            r.font.name = "Arial"; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = rgb(col)
    return tb

def card(slide, x, y, w, h, fill=WHITE, line=BORDER, shape=MSO_SHAPE.ROUNDED_RECTANGLE, adj=0.06):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if adj is not None: s.adjustments[0] = adj
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill); s.shadow.inherit = False
    if line: s.line.color.rgb = rgb(line)
    else: s.line.fill.background()
    return s

def build(c):
    col = dict(c["comps"]); pick = lambda k: col.get(k, k) if k else NAVY
    prs = Presentation(c["template"])
    layout = prs.slides[1].slide_layout
    ids = prs.slides._sldIdLst
    for sid in list(ids):  # drop the lecture slides, keep the theme
        prs.part.drop_rel(sid.rId); ids.remove(sid)
    slide = prs.slides.add_slide(layout)
    for ph in list(slide.placeholders):
        ph._element.getparent().remove(ph._element)

    a = c["accent"]
    if c["style"] == "pill":  # Lecture 02: badge + two-tone title
        card(slide, 0.5, 0.25, 1.9, 0.28, fill="EFF6FF", line=None, adj=0.5)
        text(slide, 0.5, 0.25, 1.9, 0.28, [[("STA 6222 • NOTATION", a, True)]], 8, MSO_ANCHOR.MIDDLE, 2)
        text(slide, 0.5, 0.55, 9, 0.5, [[(c["title"][0], NAVY, False), (c["title"][1], a, False)]], 24)
    else:  # Lecture 03: bold teal title over an orange rule
        text(slide, 0.42, 0.3, 9, 0.5, [[(c["title"][0], a, True), (c["title"][1], c["rule"], True)]], 24)
        card(slide, 0.5, 0.86, 9.0, 0.03, fill=c["rule"], line=None, shape=MSO_SHAPE.RECTANGLE, adj=None)

    # notation table
    card(slide, 0.5, 1.15, 6.25, 4.2)
    x0, y0, rh = 0.62, 1.22, 0.385
    for dx, w, h in [(0, 1.25, "SYMBOL"), (1.3, 1.45, "SAY IT"), (2.8, 3.2, "WHAT IT REPRESENTS")]:
        text(slide, x0 + dx, y0, w, 0.3, [[(h, SLATE, True)]], 8)
    for k, (sym, sc, say, meaning) in enumerate(c["rows"]):
        y = y0 + 0.27 + k * rh
        if k:
            card(slide, x0, y, 6.0, 0.012, fill=BORDER, line=None, shape=MSO_SHAPE.RECTANGLE, adj=None)
        text(slide, x0, y, 1.3, rh, [[(sym, pick(sc), True)]], 12 if len(sym) <= 12 else 9.5, MSO_ANCHOR.MIDDLE)
        text(slide, x0 + 1.3, y, 1.5, rh, [[(say, SLATE, False)]], 9.5 if len(say) < 22 else 8, MSO_ANCHOR.MIDDLE)
        text(slide, x0 + 2.8, y, 3.2, rh, [[(meaning, NAVY, False)]], 8.5, MSO_ANCHOR.MIDDLE)

    # right card: flow diagram + equations + tips
    card(slide, 6.95, 1.15, 2.55, 4.2)
    text(slide, 7.05, 1.22, 2.35, 0.3, [[("THE MODEL", SLATE, True)]], 8)
    n = len(c["comps"]); bw = 0.5 if n == 3 else 0.4; step = 2.3 / n
    for j, (lab, cc) in enumerate(c["comps"]):
        b = card(slide, 7.1 + j * step, 1.55, bw, 0.45, fill=cc, line=None)
        tf = b.text_frame; tf.text = lab; r = tf.paragraphs[0].runs[0]; tf.paragraphs[0].alignment = 2
        r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = rgb(WHITE); r.font.name = "Arial"
    for j, rate in enumerate(c["rates"]):
        ax = 7.1 + j * step + bw + (step - bw - 0.22) / 2
        ar = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(ax), Inches(1.68), Inches(0.22), Inches(0.2))
        ar.fill.solid(); ar.fill.fore_color.rgb = rgb(SLATE); ar.line.fill.background(); ar.shadow.inherit = False
        text(slide, ax - 0.3, 2.0, 0.82, 0.25, [[(rate, SLATE, False)]], 7.5, align=2)
    text(slide, 7.05, 2.35, 2.4, 1.3, [[(l, pick(k), True), (rhs, NAVY, False)] for l, k, rhs in c["eqs"]], 11)
    ty = 2.35 + 0.25 * len(c["eqs"]) + 0.2
    text(slide, 7.05, ty, 2.4, 5.2 - ty, [
        [("Say: ", a, True), (c["say"], SLATE, False)], [("", SLATE, False)],
        [("Watch out: ", RED, True), (c["warn"], SLATE, False)]], 8.5)
    prs.save(c["out"]); print("wrote", c["out"])

for cfg in (SIR, SEIR):
    build(cfg)
