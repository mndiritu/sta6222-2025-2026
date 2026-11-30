# -------------------------------------------------------------
# Course : STA 6222 – Models for Disease Transmission and Management
# Year   : 2025–2026
# Week   : 05 – Parameter Estimation & Model Fitting
# Script : build_week05_deck.py
# Purpose: Build the Week 5 lecture deck (.pptx) in the Week 1 visual style,
#          using the Week 1 deck as the theme template. Scope follows the
#          original Lecture 05a slides (introductory level).
# Needs  : python-pptx; pdflatex + pdftoppm (equations);
#          figures from R/week05_parameter_estimation/week05_estimation_demo.R
# Usage  : python slides/week05/build_week05_deck.py   (from repo root)
# -------------------------------------------------------------
import copy, os, subprocess, tempfile
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

TEMPLATE = "docs/Lecture_01_Introduction_to_Disease_Transmission_Modelling.pptx"
OUT = "docs/Lecture_05_Parameter_Estimation_and_Model_Fitting.pptx"
FIG = "handouts/week05/figures"
EQ = "slides/week05/equations"

NAVY, NAVY2, ACCENT, SKY = "0F172A", "1E293B", "0284C7", "38BDF8"
SLATE, MUTED, BORDER, BADGE, BG, WHITE = "475569", "94A3B8", "E2E8F0", "EFF6FF", "F8FAFC", "FFFFFF"
rgb = RGBColor.from_string

# ---------- equations rendered once with LaTeX ----------
EQUATIONS = {
    "growth": r"I(t)\approx I_0e^{rt},\qquad T_d=\frac{\ln 2}{r}",
    "glm": r"Y_t\sim\mathrm{Poisson}(\lambda_t),\qquad \log\lambda_t=a+rt",
    "r0sir": r"R_0=1+\frac{r}{\gamma}",
    "r0seir": r"R_0=\Big(1+\frac{r}{\sigma}\Big)\Big(1+\frac{r}{\gamma}\Big)",
    "eulerlotka": r"\frac{1}{R_0}=\int_0^\infty e^{-r\tau}\,w(\tau)\,d\tau",
    "poisll": r"\ell(\beta)=\sum_{t}\big[\,y_t\log\lambda_t(\beta)-\lambda_t(\beta)\,\big]+\text{const}",
    "finalsize": r"Z=1-e^{-R_0Z}\quad\Longrightarrow\quad R_0=\frac{-\ln(1-Z)}{Z}",
}

def render_equations():
    os.makedirs(EQ, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, tex in EQUATIONS.items():
            out = os.path.join(EQ, name + ".png")
            if os.path.exists(out):
                continue
            src = os.path.join(tmp, name + ".tex")
            with open(src, "w") as f:
                f.write(r"\documentclass[border=3pt]{standalone}\usepackage{amsmath,amssymb,mathpazo,xcolor}"
                        r"\definecolor{n}{HTML}{0F172A}\begin{document}\color{n}$\displaystyle " + tex + r"$\end{document}")
            subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", tmp, src],
                           check=True, stdout=subprocess.DEVNULL)
            subprocess.run(["pdftoppm", "-png", "-r", "400", "-singlefile",
                            os.path.join(tmp, name + ".pdf"), out[:-4]], check=True)

# ---------- drawing helpers ----------
def box(slide, x, y, w, h, fill=WHITE, line=BORDER, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line: s.line.color.rgb = rgb(line); s.line.width = Pt(0.75)
    else: s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = 0.08
    return s

def text(slide, x, y, w, h, runs, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT):
    """runs: list of paragraphs; each paragraph is (text, size, bold, colour)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, (t, size, bold, colour) in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = t
        r.font.name = "Arial"; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = rgb(colour)
        p.space_after = Pt(2)
    return tb

def new_slide(prs, dark=False):
    s = prs.slides.add_slide(prs.slide_layouts[10])  # BLANK
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(NAVY if dark else BG)
    return s

def pill(slide, x, y, label="STA 6222"):
    b = box(slide, x, y, 1.0, 0.26, fill=ACCENT, line=None)
    b.adjustments[0] = 0.5
    tf = b.text_frame; tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label; r.font.size = Pt(9); r.font.bold = True
    r.font.name = "Arial"; r.font.color.rgb = rgb(WHITE)

def heading(slide, title, sub=None):
    text(slide, 0.42, 0.22, 9.2, 0.5, [(title, 22, True, NAVY)])
    if sub: text(slide, 0.42, 0.68, 9.2, 0.3, [(sub, 11, False, SLATE)])

def cards(slide, items, x=0.42, y=1.05, w=4.9, h=0.68, gap=0.1, numbered=True):
    for i, item in enumerate(items):
        head, body = item if isinstance(item, tuple) else (item, None)
        yy = y + i * (h + gap)
        box(slide, x, yy, w, h)
        tx = x + 0.15
        if numbered:
            c = box(slide, x + 0.13, yy + h / 2 - 0.19, 0.38, 0.38, fill=BADGE, line=None, shape=MSO_SHAPE.OVAL)
            tf = c.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = f"{i + 1:02d}" if numbered is True else numbered[i]
            r.font.size = Pt(10); r.font.bold = True; r.font.name = "Arial"; r.font.color.rgb = rgb(ACCENT)
            tx = x + 0.62
        runs = [(head, 11.5, True, NAVY)] + ([(body, 9.5, False, SLATE)] if body else [])
        text(slide, tx, yy + 0.04, w - (tx - x) - 0.1, h - 0.08, runs, anchor=MSO_ANCHOR.MIDDLE)

def callout(slide, head, body, x=0.42, y=4.15, w=4.9, h=1.1):
    box(slide, x, y, w, h, fill=NAVY, line=None)
    text(slide, x + 0.2, y + 0.08, w - 0.4, h - 0.16,
         [(head, 12, True, SKY), (body, 10, False, "E2E8F0")], anchor=MSO_ANCHOR.MIDDLE)

def figure(slide, path, x=5.52, y=0.95, w=4.06, h=4.3, caption=None):
    box(slide, x, y, w, h)
    from PIL import Image
    iw, ih = Image.open(path).size
    cap_h = 0.35 if caption else 0
    aw, ah = w - 0.2, h - 0.2 - cap_h
    scale = min(aw / iw, ah / ih)
    pw, ph = iw * scale, ih * scale
    slide.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + 0.1 + (ah - ph) / 2), Inches(pw), Inches(ph))
    if caption:
        text(slide, x + 0.1, y + h - 0.1 - cap_h, w - 0.2, cap_h, [(caption, 8.5, False, SLATE)], align=PP_ALIGN.CENTER)

def equation(slide, name, x, y, w, h, border=True):
    if border: box(slide, x, y, w, h)
    from PIL import Image
    path = os.path.join(EQ, name + ".png")
    iw, ih = Image.open(path).size
    scale = min((w - 0.3) / iw, (h - 0.2) / ih)
    pw, ph = iw * scale, ih * scale
    slide.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))

def table(slide, rows, x, y, w, col_w=None, row_h=0.36, font=10):
    t = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows))).table
    if col_w:
        for j, cw in enumerate(col_w): t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = ""
            c.fill.solid(); c.fill.fore_color.rgb = rgb(NAVY if i == 0 else (WHITE if i % 2 else "F1F5F9"))
            c.margin_left = c.margin_right = Inches(0.06); c.margin_top = c.margin_bottom = Inches(0.03)
            p = c.text_frame.paragraphs[0]; r = p.add_run(); r.text = val
            r.font.name = "Arial"; r.font.size = Pt(font); r.font.bold = (i == 0)
            r.font.color.rgb = rgb(WHITE if i == 0 else NAVY)
    return t

def notes(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt.strip()

def section(prs, label, title, sub, note):
    s = new_slide(prs, dark=True)
    pill(s, 0.83, 1.7, label)
    text(s, 0.83, 2.05, 8.3, 1.0, [(title, 32, True, WHITE)])
    text(s, 0.83, 3.05, 8.3, 0.8, [(sub, 16, False, MUTED)])
    notes(s, note)
    return s


# ---------- deck ----------
def build():
    render_equations()
    prs = Presentation(TEMPLATE)
    # keep the theme and masters; drop the Week 1 slides
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        prs.part.drop_rel(sldId.rId); sldIdLst.remove(sldId)

    # 1 Title
    s = new_slide(prs, dark=True)
    pill(s, 0.83, 1.04)
    text(s, 0.83, 1.6, 8.3, 1.9, [("Week 5: Parameter Estimation & Model Fitting", 36, True, WHITE)])
    text(s, 0.83, 3.65, 8.3, 0.8, [("STA 6222 – Models for Disease Transmission and Management", 18, False, MUTED)])
    notes(s, """
So far we have assumed parameter values: a transmission rate, a recovery rate, a latent period. Today we ask the reverse question. Given case data from an outbreak, how do we get those numbers?
This is an introduction. We will learn three simple methods and the main things that can go wrong. Later units return to inference in more depth.""")

    # 2 Learning objectives
    s = new_slide(prs); heading(s, "Learning Objectives")
    cards(s, [("Estimate", "Calculate the early growth rate r and doubling time from incidence data."),
              ("Translate", "Convert r into R₀ using the SIR or SEIR model and the generation interval."),
              ("Fit", "Use a likelihood to fit an SIR model to observed counts."),
              ("Apply", "Use the final-size equation for retrospective analysis."),
              ("Identify", "Recognise pitfalls: window choice, identifiability, overdispersion, delays.")],
          y=0.85, h=0.72, gap=0.12)
    figure(s, f"{FIG}/fig_fit.png", caption="An SIR model fitted to a simulated outbreak")
    notes(s, """
Five things for today, matching the five words on the slide.
Estimate the growth rate from early data. Translate it into R0. Fit a model to a whole epidemic curve with a likelihood. Apply the final-size equation after an epidemic. And identify the common pitfalls.
The figure shows where we are heading: a model curve fitted through noisy daily case counts.""")

    # 3 Pipeline
    s = new_slide(prs); heading(s, "The Estimation Pipeline", "The biology is hidden; the data are a noisy, incomplete view of it")
    box(s, 0.42, 1.15, 4.45, 2.6)
    text(s, 0.6, 1.25, 4.1, 2.45, [("01  Process model: the biology", 14, True, ACCENT),
        ("The SIR / SEIR equations with parameters β (transmission), σ (latency) and γ (recovery).", 11, False, NAVY),
        ("Output: the true number of new infections each day, λₜ.", 11, False, NAVY),
        ("Unobserved: the 'hidden truth'.", 10, False, SLATE)])
    box(s, 5.13, 1.15, 4.45, 2.6)
    text(s, 5.31, 1.25, 4.1, 2.45, [("02  Observation model: the data", 14, True, ACCENT),
        ("What we actually record: reported cases, hospitalisations, deaths.", 11, False, NAVY),
        ("Only a fraction ρ of infections are reported; counts are noisy and delayed.", 11, False, NAVY),
        ("Simplest choice: Yₜ ~ Poisson(ρ λₜ).", 10, False, SLATE)])
    callout(s, "Key idea", "We fit the model's prediction of what we would observe to the data we actually observed. Estimation needs both models.",
            y=3.95, w=9.16, h=1.0)
    notes(s, """
Every estimation problem has two parts.
The process model is the biology: the compartments and their rates. Its output is the true number of new infections each day. We never see this directly.
The observation model describes how the data arise from that truth. Not everyone is tested, so only a fraction rho is reported. Counts bounce around from day to day, and reports arrive late.
The simplest observation model says reported cases are Poisson with mean rho times true incidence.
The key idea: we compare the model's predicted observations with the data. Keep this picture in mind for all three methods.""")

    # 4 Test case
    s = new_slide(prs); heading(s, "Our Test Case: An Outbreak With Known Truth")
    table(s, [["Parameter", "True value"], ["Population N", "1 000 000"], ["Transmission rate β", "0.30 / day"],
              ["Recovery rate γ", "0.20 / day (5 days infectious)"], ["R₀ = β / γ", "1.5"], ["Growth rate r = β − γ", "0.10 / day"],
              ["Initial infecteds I₀", "50"], ["Reporting fraction ρ", "0.20"]],
          0.42, 0.95, 4.6, col_w=[2.3, 2.3], row_h=0.36, font=10)
    text(s, 0.42, 4.0, 4.6, 1.0, [("We simulated 200 days of reported cases from an SIR model, then pretend we do not know the table. "
                                   "Can each method recover the truth?", 10, False, SLATE)])
    figure(s, f"{FIG}/fig_data.png", caption="Simulated daily reported cases (dots) and the true mean (line)")
    notes(s, """
To learn the methods we use an outbreak where we know the answer. We simulated an SIR epidemic with R0 of 1.5 and a five-day infectious period, in which only one infection in five is reported.
The data and the R script are in the course repository. For the rest of the lecture we pretend we do not know these values and check whether each method gets them back.""")

    # 5 Exponential growth
    s = new_slide(prs); heading(s, "Early Exponential Growth")
    equation(s, "growth", 0.42, 0.95, 4.9, 0.85)
    cards(s, [("Why exponential?", "Early on almost everyone is susceptible (S ≈ 1), so dI/dt ≈ (β − γ) I and r = β − γ."),
              ("Growth rate r", "The slope of log-incidence: plot cases on a log scale and look for a straight line."),
              ("Doubling time T_d", "T_d = ln 2 / r. Worked example: r = 0.10 per day gives T_d ≈ 6.9 days.")],
          y=1.95, h=0.78)
    figure(s, f"{FIG}/fig_early_growth.png", caption="First 40 days on a log scale: close to a straight line")
    notes(s, """
In the early phase almost everyone is susceptible, so the equation for I becomes dI/dt equals beta minus gamma times I. That is exponential growth with rate r equals beta minus gamma.
Two summary numbers. The growth rate r is the slope of log cases against time. The doubling time is ln 2 over r. With r of 0.1 per day, cases double about every seven days.
On a log scale the first forty days are nearly a straight line, as the figure shows. The line bends later, as susceptibles run out.""")

    # 6 r to R0
    s = new_slide(prs); heading(s, "From Growth Rate (r) to R₀")
    box(s, 0.42, 0.95, 4.45, 2.35)
    text(s, 0.6, 1.02, 4.1, 0.6, [("1. SIR model", 14, True, ACCENT), ("Exponential infectious period (rate γ):", 10.5, False, NAVY)])
    equation(s, "r0sir", 0.6, 1.65, 4.1, 0.75, border=False)
    text(s, 0.6, 2.45, 4.1, 0.8, [("A direct linear link between growth and reproduction.", 10, False, SLATE)])
    box(s, 5.13, 0.95, 4.45, 2.35)
    text(s, 5.31, 1.02, 4.1, 0.6, [("2. SEIR model", 14, True, ACCENT), ("Adds a latent period 1/σ:", 10.5, False, NAVY)])
    equation(s, "r0seir", 5.31, 1.65, 4.1, 0.75, border=False)
    text(s, 5.31, 2.45, 4.1, 0.8, [("For the same r, adding latency increases R₀. (1 + r/σ + r/γ is only an approximation: it drops r²/σγ.)", 10, False, SLATE)])
    table(s, [["Worked example: cases double every 7 days", "r", "R₀"],
              ["SIR, infectious period 5 days", "0.099", "1.50"],
              ["SEIR, + latent period 3 days", "0.099", "1.94"]],
          0.42, 3.5, 9.16, col_w=[5.9, 1.6, 1.66], row_h=0.4, font=11)
    notes(s, """
The data give us r. What we usually want is R0.
In the SIR model with an exponentially distributed infectious period, R0 equals one plus r over gamma. A straight-line relationship.
In the SEIR model we add a latent period. The exact relation is the product, one plus r over sigma, times one plus r over gamma. You may see one plus r over sigma plus r over gamma: that drops the small cross term and slightly underestimates R0.
The worked example: cases double every seven days, so r is about 0.099. With a five-day infectious period the SIR answer is 1.50. Add a three-day latent period and the same data give 1.94.
The message: the same epidemic curve gives different R0 values depending on what we assume about the natural history.""")

    # 7 Generation intervals
    s = new_slide(prs); heading(s, "The General Link: Generation Intervals")
    equation(s, "eulerlotka", 0.42, 0.95, 4.9, 0.95)
    cards(s, [("Generation interval w(τ)", "Time from a person being infected to them infecting someone else."),
              ("Euler–Lotka equation", "Links r to R₀ for any generation-interval distribution; SIR and SEIR are special cases."),
              ("It must come from elsewhere", "Contact tracing and household studies, not the epidemic curve.")],
          y=2.05, h=0.78)
    callout(s, "Intuition check", "Short generations + high growth → small R₀.\nLong generations + high growth → large R₀.\n\n“Faster generations mean you need fewer secondary cases to achieve the same speed.”",
            x=5.52, y=0.95, w=4.06, h=2.6)
    notes(s, """
The SIR and SEIR formulas are special cases of a general rule. The generation interval is the time between one person being infected and them infecting the next. The Euler-Lotka equation links r and R0 for any generation-interval distribution.
You do not need to manipulate the integral. You need the intuition on the right. If generations are short, an epidemic can grow fast with only a few secondary cases each. If generations are long, fast growth needs many secondary cases each.
And the generation interval cannot be read off the epidemic curve. It comes from contact-tracing or household studies.""")

    # 8 Section: three methods
    section(prs, "Methods", "Three Ways to Estimate", "1. GLM on early growth   2. Trajectory matching   3. Final size", """
We now look at three methods. The first uses only the early growth phase. The second fits the whole epidemic curve. The third uses only the total number infected at the end.""")

    # 9 GLM
    s = new_slide(prs); heading(s, "Method 1: The GLM Approach")
    equation(s, "glm", 0.42, 0.9, 4.9, 0.75)
    cards(s, [("Do not fit linear regression to log(cases)", "Zero counts break the log, and count variance grows with the mean."),
              ("The algorithm", "1. Select an early window (before the peak).  2. glm(cases ~ day, family = poisson).  3. The coefficient of day is r̂."),
              ("Result (days 1–40)", "r̂ = 0.097 per day, 95% CI (0.091, 0.103). Truth: 0.10. Doubling time ≈ 7 days.")],
          y=1.8, h=0.95, w=4.9)
    box(s, 5.52, 0.9, 4.06, 2.0)
    text(s, 5.67, 0.98, 3.8, 1.85, [("In R", 12, True, ACCENT),
        ("early <- subset(outbreak, day <= 40)", 10, False, NAVY),
        ("fit <- glm(cases ~ day, family = poisson,", 10, False, NAVY),
        ("           data = early)", 10, False, NAVY),
        ("coef(fit)[\"day\"]     # r-hat", 10, False, NAVY),
        ("confint(fit)[\"day\", ]", 10, False, NAVY)])
    callout(s, "Then translate", "R₀ ≈ 1 + r̂/γ = 1 + 0.097/0.2 ≈ 1.5 (SIR, 5-day infectious period).",
            x=5.52, y=3.1, w=4.06, h=1.3)
    notes(s, """
Method one. Case counts are counts, so we use a Poisson GLM with a log link. The log of the expected count is a straight line in time, and its slope is r.
Why not take logs and run ordinary regression? Days with zero cases have no log, and the spread of counts grows with their size, so the equal-variance assumption fails.
The algorithm has three steps: pick an early window before the peak, fit the GLM, read off the coefficient of time.
On our data, days one to forty give r-hat of 0.097 with a narrow interval, close to the true 0.1. Then translate: one plus 0.097 over 0.2 gives R0 of about 1.5.""")

    # 10 Trajectory matching
    s = new_slide(prs); heading(s, "Method 2: Trajectory Matching")
    cards(s, [("1. Solve the ODEs", "For a candidate β, solve the SIR equations numerically to get predicted daily cases λₜ(β)."),
              ("2. Compare with a likelihood", "How probable are the observed counts if β were true? (Poisson log-likelihood below.)"),
              ("3. Optimise", "Find the β̂ that maximises the likelihood: the maximum-likelihood estimate (MLE).")],
          y=0.9, h=0.78, w=4.9)
    equation(s, "poisll", 0.42, 3.62, 4.9, 0.7)
    text(s, 0.42, 4.38, 4.9, 0.8, [("We fix γ = 0.2 from clinical data and estimate β and ρ. Result: β̂ = 0.300, R̂₀ = 1.50, ρ̂ = 0.20: the truth is recovered.", 10, False, SLATE)])
    figure(s, f"{FIG}/fig_fit.png", caption="Data and the best-fitting SIR curve (dashed: 95% prediction band)")
    notes(s, """
Method two uses the whole epidemic curve.
Step one: choose a value of beta and solve the SIR equations to get the predicted number of cases each day.
Step two: measure how well that prediction matches the data with a likelihood. For Poisson counts, the log-likelihood is the sum of y log lambda minus lambda.
Step three: let the computer search for the beta that makes the likelihood largest. That is the maximum-likelihood estimate.
We fix gamma at 0.2 from clinical data, because the epidemic curve alone is not good at separating beta and gamma. In practice we used a negative binomial version of the likelihood to allow for extra noise; the idea is the same.
The fit recovers the truth almost exactly. Remember this is the ideal case: the data came from the very model we fitted.""")

    # 11 Final size
    s = new_slide(prs); heading(s, "Method 3: Final Size")
    equation(s, "finalsize", 0.42, 0.95, 4.9, 0.85)
    cards(s, [("Retrospective analysis", "If an epidemic burns out in a closed population, the total attack rate Z alone gives R₀. No time series needed."),
              ("Worked example", "After the wave, 451 of 800 people test antibody-positive: Z = 0.564."),
              ("Calculation", "R₀ = −ln(1 − 0.564) / 0.564 = 1.47. Truth: 1.5.")],
          y=1.95, h=0.78, w=4.9)
    callout(s, "When can we use it?", "One wave, closed population, homogeneous mixing, no interventions. Useful for checking estimates from case data against serological surveys.\n\nBonus: reported cases ÷ estimated infections gives the reporting fraction ρ (114 390 / 564 000 ≈ 0.20).",
            x=5.52, y=0.95, w=4.06, h=2.9)
    notes(s, """
Method three needs no time series at all. If an epidemic has burned out in a closed population, the final attack rate Z satisfies Z equals one minus e to the minus R0 Z, which we met in Week 2. Rearranged, R0 is minus log of one minus Z, all over Z.
Worked example: a serosurvey after the wave finds 451 of 800 people with antibodies. Z is 0.564, so R0 is 1.47, close to the truth.
Use it when there was a single wave in a closed population with no interventions. And note the bonus: comparing reported cases with estimated infections tells us the reporting fraction.""")

    # 12 Pitfalls
    s = new_slide(prs); heading(s, "Common Pitfalls & “Red Flags”")
    cards(s, [("Window selection", "Fitting r across an intervention or past the peak averages two regimes: days 1–110 gives r̂ = 0.067."),
              ("Identifiability", "Early data identify only r = β − γ, not β and γ separately. γ must come from clinical data."),
              ("Overdispersion", "Real data are clumpy (here variance ≈ 3 × mean). Poisson CIs are too narrow; use a negative binomial."),
              ("Delays", "Recent cases are always under-counted. Truncate the last few days.")],
          y=0.9, h=0.85, w=4.9, gap=0.12)
    figure(s, f"{FIG}/fig_window.png", caption="r̂ (95% CI) as the end of the fitting window moves; dashed: true r")
    notes(s, """
Four red flags.
Window selection. The figure refits r with windows ending later and later. Up to about day 60 the estimate sits near the truth. Past that, susceptibles run out, the curve bends, and the estimate drifts down, with a narrow interval that confidently excludes the truth.
Identifiability. Early growth tells you beta minus gamma, not each one. That is why we fix gamma from clinical studies.
Overdispersion. Real counts vary more than Poisson allows. In our data the variance is about three times the mean, so Poisson intervals are too narrow. A negative binomial model widens them honestly.
Delays. The most recent days are always incomplete because reports are still arriving. Drop the last few days or the epidemic will look as if it is slowing.""")

    # 13 Wrap-up
    s = new_slide(prs); heading(s, "Wrap-up: Examinable Skills")
    cards(s, [("Estimate the growth rate", "From daily cases, using GLM logic; give the doubling time."),
              ("Convert r to R₀", "Given the mean infectious (and latent) period, under SIR or SEIR."),
              ("Write the likelihood", "Poisson log-likelihood for count data; explain why γ is fixed from external data."),
              ("Use the final size", "Solve for R₀ given an attack rate Z, and state the assumptions.")],
          y=0.95, h=0.8, w=9.16, gap=0.12)
    notes(s, """
What you should be able to do for the exam.
Estimate a growth rate and doubling time from case data. Convert r into R0 given the infectious and latent periods. Write down a Poisson log-likelihood for count data and explain why we fix gamma rather than estimate it from the curve. And compute R0 from a final attack rate, stating when that is valid.""")

    # 14 Next steps
    s = new_slide(prs); heading(s, "Next Steps", "Reading, practice and next week")
    cards(s, [("Reading", "Vynnycky & White (2010), sections on estimating R₀; Wallinga & Lipsitch (2007), optional."),
              ("Practice", "Handout exercises; R/week05_parameter_estimation/week05_estimation_demo.R; the interactive app."),
              ("Next week", "Parasitic infections: micro- vs macroparasites.")],
          y=1.2, h=0.85, w=9.16, gap=0.15)
    notes(s, """
Read the sections of Vynnycky and White on estimating R0 from growth rates and final size. Wallinga and Lipsitch is optional for those who want the generation-interval theory.
Work through the handout exercises. The R script reproduces every number from today, and the interactive app lets you fit a model by hand.
Next week: parasitic infections.""")

    prs.save(OUT)
    print("saved", OUT, len(prs.slides), "slides")

if __name__ == "__main__":
    build()
