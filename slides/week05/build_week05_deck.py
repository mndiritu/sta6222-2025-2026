# -------------------------------------------------------------
# Course : STA 6222 – Models for Disease Transmission and Management
# Year   : 2025–2026
# Week   : 05 – Parameter Estimation & Model Fitting
# Script : build_week05_deck.py
# Purpose: Build the Week 5 lecture deck (.pptx) in the Week 1 visual style,
#          using the Week 1 deck as the theme template.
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
    "glm": r"Y_t\sim\mathrm{Poisson}(\lambda_t)\ \text{or}\ \mathrm{NB}(\lambda_t,\theta),\qquad \log\lambda_t=a+rt",
    "eulerlotka": r"\frac{1}{R_0}=\int_0^\infty e^{-r\tau}\,w(\tau)\,d\tau=M_w(-r)",
    "nb": r"\ell(\theta)=\sum_{t}\log \mathrm{NB}\!\left(y_t\;\middle|\;\mu_t=\rho\,\lambda_t(\beta,I_0),\ k\right),"
          r"\quad \mathrm{Var}(Y_t)=\mu_t+\frac{\mu_t^2}{k}",
    "profile": r"\ell_p(R_0)=\max_{\rho,k}\ \ell(R_0,\rho,k),\qquad"
               r"\left\{R_0:\ \ell_p(R_0)\ge \ell_p(\hat R_0)-\tfrac12\chi^2_{1,0.95}\right\}",
    "finalsize": r"Z=1-e^{-R_0Z}\quad\Longrightarrow\quad R_0=\frac{-\ln(1-Z)}{Z}",
    "renewal": r"\mathbb{E}[I_t]=R_t\sum_{s\ge1}w_s\,I_{t-s}",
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
Welcome back. For four weeks we have built models: SIR, SEIR, branching processes. Every one of them needed numbers, a transmission rate, a recovery rate, an initial number infected, and so far we have simply assumed them.
Today we turn the problem around. Given surveillance data, how do we learn those numbers, and how sure can we be?
This is where the course becomes recognisably statistics: likelihoods, GLMs, overdispersion, confidence intervals and identifiability. Your MSc training is the main asset here.""")

    # 2 Learning outcomes
    s = new_slide(prs); heading(s, "Learning Outcomes")
    cards(s, ["Separate the process model from the observation model.",
              "Estimate the growth rate r with Poisson and NB GLMs.",
              "Convert r into R₀ under a stated generation interval.",
              "Fit an SIR model to incidence by maximum likelihood.",
              "Diagnose identifiability and report uncertainty honestly."], y=0.85, h=0.72, gap=0.12)
    figure(s, f"{FIG}/fig_fit.png", caption="SIR model fitted to a simulated outbreak by maximum likelihood")
    notes(s, """
By the end of today you should be able to do five things.
First, distinguish the process model, which describes the biology, from the observation model, which describes how data are generated from that biology. This one distinction prevents most beginner errors.
Second, estimate the early epidemic growth rate using a GLM, and know when to prefer negative binomial over Poisson.
Third, translate that growth rate into a reproduction number. You will see this step cannot be done without an assumption about the generation interval.
Fourth, fit a full SIR trajectory to data by maximum likelihood. The figure shows the end product we will build today.
Fifth, recognise when parameters are not identifiable, and report uncertainty that is honest rather than flattering.""")

    # 3 Why it matters
    s = new_slide(prs); heading(s, "Why Parameter Estimation Matters")
    cards(s, [("Forecasting", "Peak timing and health-service demand depend on r and R₀."),
              ("Intervention planning", "Herd immunity threshold 1 − 1/R₀ sets vaccination targets."),
              ("Comparing settings", "Is transmission higher in Nairobi than Kisumu? Only estimates can say."),
              ("Quantifying uncertainty", "A decision based on R₀ = 1.5 ± 0.5 differs from one on 1.5 ± 0.05.")],
          y=0.95, h=0.7)
    callout(s, "Key idea", "We never fit 'the model' to data. We fit model predictions to noisy observations through an explicit observation model.",
            x=5.52, y=1.6, w=4.06, h=1.9)
    notes(s, """
Why does estimation matter? A transmission model is only as useful as its parameters.
Forecasting: when will cases peak, how many beds will we need? Both depend on the growth rate and R0.
Intervention planning: the herd immunity threshold, one minus one over R0, converts directly into vaccination targets. An error in R0 becomes an error in the target.
Comparing settings: to say transmission differs between two counties we need estimates with uncertainty, not guesses.
Uncertainty: a decision-maker should act differently if R0 is 1.5 plus or minus 0.5 than if it is 1.5 plus or minus 0.05.
The key idea on the right is the thread for today: we never fit the model directly. We fit what the model predicts we should observe, through a statement of how the data were generated.""")

    # 4 Process vs observation
    s = new_slide(prs); heading(s, "Process Model vs Observation Model", "The biology is hidden; the data are a filtered, delayed, incomplete view of it")
    box(s, 0.42, 1.15, 4.45, 2.85)
    text(s, 0.6, 1.25, 4.1, 2.7, [("Process model (biology)", 14, True, ACCENT),
        ("States S, E, I, R evolve by ODEs or a stochastic process.", 11, False, NAVY),
        ("Parameters: β, γ, σ, N, I₀.", 11, False, NAVY),
        ("Output: true incidence λₜ (new infections per day).", 11, False, NAVY),
        ("This is the 'hidden truth'. We never observe it directly.", 10, False, SLATE)])
    box(s, 5.13, 1.15, 4.45, 2.85)
    text(s, 5.31, 1.25, 4.1, 2.7, [("Observation model (data)", 14, True, ACCENT),
        ("Reported cases Yₜ ~ NB(ρ λₜ, k).", 11, False, NAVY),
        ("ρ = reporting fraction; k = overdispersion.", 11, False, NAVY),
        ("Also: reporting delays, weekly aggregation, changing case definitions.", 11, False, NAVY),
        ("Get this wrong and correct biology still gives wrong estimates.", 10, False, SLATE)])
    callout(s, "Statistical model = process model + observation model",
            "Likelihood: p(data | θ) = Πₜ p(yₜ | λₜ(θ)). Every estimate today comes from writing this down.", y=4.15, w=9.16, h=1.0)
    notes(s, """
This is the most important slide today.
On the left, the process model, the biology. The states S, E, I, R evolve over time according to parameters like beta and gamma. Its output is true incidence, lambda t, the number of new infections each day. We never see this directly.
On the right, the observation model: how the data are generated from the hidden truth. Only a fraction rho of infections are reported. Counts fluctuate more than Poisson, which we capture with a negative binomial with dispersion k. There are delays, weekly aggregation, and case definitions that change during an outbreak.
Together they give a likelihood: the probability of the data given the parameters. Every method today, from the simple GLM to the full trajectory fit, is a particular choice of these two models.
Ask the class: in COVID-19 data from Kenya, what would the observation model need to capture? Testing capacity, which changed hugely; weekend effects; reporting delays.""")

    # 5 Data types
    s = new_slide(prs); heading(s, "Types of Epidemic Data")
    cards(s, [("Incidence", "New cases per day or week. Most common; affected by delays and testing."),
              ("Prevalence", "Number currently infected. Hard to measure except in surveys."),
              ("Seroprevalence", "Cumulative exposure from antibodies. Informs final size and under-reporting."),
              ("Deaths / hospitalisations", "Delayed but often more complete; depend on the infection fatality rate."),
              ("Contact & clinical studies", "Give γ, σ and contact rates independently of the epidemic curve.")],
          y=0.85, h=0.72, gap=0.12)
    callout(s, "Combine data streams", "Cases tell us about growth; serology tells us about total infections; their ratio estimates the reporting fraction ρ.",
            x=5.52, y=1.6, w=4.06, h=1.9)
    notes(s, """
What data do we actually have?
Incidence is the workhorse: new reported cases per day or week. It is affected by testing policy, reporting delays and weekend effects.
Prevalence, the number currently infected, is rarely measured except in dedicated surveys, though it is what the I compartment represents.
Seroprevalence measures antibodies, so it tells us the cumulative proportion ever infected. This is very powerful for final size and for estimating under-reporting. A Kenyan example: KEMRI-Wellcome serosurveys of blood donors in 2020 showed far more infection than case counts suggested.
Deaths and hospitalisations are delayed but often more complete than cases.
Finally, some parameters should not come from the epidemic curve at all. The infectious period and latent period come from clinical and household studies, and contact rates from contact surveys such as POLYMOD.
The callout is a key practical message: combining data streams resolves problems that a single stream cannot.""")

    # 6 Parameters are rates
    s = new_slide(prs); heading(s, "Parameters Are Rates, Not Probabilities")
    cards(s, [("β = c × p  (transmission rate)", "Contacts per day × probability of transmission per contact. Units: per day."),
              ("γ = 1 / D  (recovery rate)", "D = mean infectious period. 5 days gives γ = 0.2 per day."),
              ("σ = 1 / L  (incubation rate)", "L = mean latent period."),
              ("Rate → probability", "P(event within Δt) = 1 − e^(−rate × Δt). γ = 0.2 gives 18% recover per day."),
              ("R₀ = β / γ  (SIR)", "Combines a rate with a duration; dimensionless.")],
          y=0.85, h=0.72, gap=0.12)
    callout(s, "Where should each come from?",
            "γ and σ: clinical and household studies.\nβ (or R₀): epidemic data, given γ.\nρ, I₀: epidemic data, often poorly identified.",
            x=5.52, y=1.3, w=4.06, h=2.5)
    notes(s, """
A common source of confusion: in ODE models parameters are rates, events per unit time, not probabilities.
Beta is contacts per day times probability of transmission per contact, so its units are per day.
Gamma is one over the mean infectious period. With a five-day infectious period gamma is 0.2 per day.
Sigma is one over the mean latent period.
To convert a rate to a probability over an interval, use one minus e to the minus rate times delta t. Gamma of 0.2 gives about 18 percent recovering per day, not 20. For small rates the two are close; for large rates they are not.
R0 equals beta over gamma in the SIR model: a rate times a duration, so dimensionless.
The callout matters for study design. Gamma and sigma are best estimated from clinical studies. If you try to estimate everything from one epidemic curve you will run into identifiability problems, which we will see later.""")

    # 7 Synthetic outbreak
    s = new_slide(prs); heading(s, "Our Test Case: An Outbreak With Known Truth")
    table(s, [["Parameter", "True value"], ["Population N", "1 000 000"], ["Transmission rate β", "0.30 / day"],
              ["Recovery rate γ", "0.20 / day (D = 5 days)"], ["R₀ = β / γ", "1.5"], ["Growth rate r = β − γ", "0.10 / day"],
              ["Initial infecteds I₀", "50"], ["Reporting fraction ρ", "0.20"], ["NB dispersion k", "20"]],
          0.42, 0.95, 4.6, col_w=[2.5, 2.1], row_h=0.34, font=10)
    text(s, 0.42, 4.2, 4.6, 1.0, [("Simulated: 200 days, 114 390 reported cases, peak 3 329 on day 88. "
                                   "Because we know the truth, we can check whether each method recovers it.", 10, False, SLATE)])
    figure(s, f"{FIG}/fig_data.png", caption="Simulated daily reported cases (dots) and true mean ρλₜ (line)")
    notes(s, """
To learn estimation methods we need a case where we know the answer. So we simulated an outbreak from an SIR model with the parameters in the table: R0 of 1.5, a five-day infectious period, and only 20 percent of infections reported, with negative binomial noise.
The data are in the course repository, data slash week5 synthetic outbreak dot csv, and the R script that generated them is in R slash week05.
In the rest of the lecture we pretend we do not know the table, apply three estimation workflows, and check each against the truth.
This simulate-then-recover approach is good practice in real projects too. Before trusting a method on real data, check that it can recover known parameters from simulated data.""")

    # 8 Section A
    section(prs, "Workflow A", "Early Growth Rate", "Fit a GLM to the exponential phase, then convert r to R₀", """
Workflow A is the quickest and most widely used in the first weeks of an outbreak: estimate the exponential growth rate from early case counts, then convert it to R0.""")

    # 9 Exponential growth
    s = new_slide(prs); heading(s, "Early Exponential Growth")
    equation(s, "growth", 0.42, 0.95, 4.9, 0.85)
    cards(s, [("Why exponential?", "While S ≈ N, dI/dt ≈ (β − γ) I, so r = β − γ in the SIR model."),
              ("Log-linear", "log I(t) is a straight line with slope r: plot on a log scale."),
              ("Short-window approximation", "Fails once behaviour changes, testing expands or susceptibles deplete.")],
          y=1.95, h=0.7)
    figure(s, f"{FIG}/fig_early_growth.png", caption="Days 1–40 on a log scale with NB GLM fit")
    notes(s, """
In the early phase, when almost everyone is susceptible, the SIR equation for I reduces to dI/dt approximately equal to beta minus gamma times I. That is exponential growth with rate r equal to beta minus gamma.
The doubling time is ln 2 over r. With r equal to 0.1 per day, cases double roughly every seven days.
On a log scale exponential growth is a straight line, which is why epidemiologists plot early curves on log axes. The figure shows our first forty days; the line is a GLM fit we will meet next.
The warning matters: this approximation holds only for a window. Once people change behaviour, testing expands, or enough people are immune, the slope changes.""")

    # 10 GLM
    s = new_slide(prs); heading(s, "Estimating r: Use a GLM, Not OLS on log(cases)")
    equation(s, "glm", 0.42, 0.9, 9.16, 0.7)
    cards(s, [("Why not linear regression on log y?", "Zeros give log(0); variance is not constant; back-transformation is biased."),
              ("Poisson GLM", "Counts with mean = variance. Log link makes the coefficient of t equal r."),
              ("Check overdispersion", "Pearson χ² / df ≫ 1 means Poisson standard errors are too small."),
              ("Negative binomial GLM", "Var = λ + λ²/θ. Wider, honest confidence intervals.")],
          y=1.75, h=0.75, w=5.4)
    callout(s, "Window choice", "Before major interventions, before testing changes, before depletion. Choose it in advance and report it.",
            x=6.0, y=1.75, w=3.58, h=2.0)
    notes(s, """
How do we estimate r? A tempting approach is to take logs of the case counts and run linear regression. There are three problems: days with zero cases break the log; the variance of log counts is not constant; and transforming back gives a biased estimate of the mean.
The statistician's answer is a GLM. Model the counts as Poisson with a log link, log lambda t equals a plus r t. The coefficient of time is directly the growth rate.
Poisson assumes mean equals variance. Surveillance data almost always vary more. Check the Pearson chi-squared statistic divided by its degrees of freedom. If it is well above one, switch to a negative binomial GLM, glm.nb in the MASS package. Otherwise your confidence intervals will be too narrow.
Finally, the window. Choose it on epidemiological grounds before looking at the fit, and report it.""")

    # 11 Results
    s = new_slide(prs); heading(s, "Results: Poisson vs Negative Binomial", "Days 1–40, 1 484 reported cases; true r = 0.100")
    table(s, [["Model", "r̂ (per day)", "95% CI", "CI width"],
              ["Poisson GLM", "0.097", "(0.091, 0.103)", "0.012"],
              ["NB GLM (θ̂ = 18)", "0.101", "(0.091, 0.111)", "0.020"]],
          0.42, 1.2, 9.16, col_w=[3.0, 2.0, 2.4, 1.76], row_h=0.45, font=12)
    cards(s, [("Pearson dispersion = 3.12", "Variance about 3× the mean. Poisson ignores this."),
              ("Same point estimate, honest uncertainty", "NB CI is 1.65× wider, close to √3.12 = 1.77."),
              ("Doubling time", "ln 2 / 0.101 = 6.9 days.")],
          y=2.75, h=0.72, w=9.16)
    notes(s, """
Here are the results from our first forty days.
Both models give similar point estimates, close to the true value of 0.1. The difference is in the uncertainty. The Pearson dispersion statistic is 3.12, so the variance is about three times the mean. The Poisson model ignores this and gives a confidence interval that is too narrow. Its interval happens to contain the truth here, but in repeated samples it would undercover.
The negative binomial interval is about 1.65 times wider, close to the square root of the dispersion, 1.77. That is the variance inflation you would expect.
The doubling time is about 6.9 days.
The lesson: the point estimate is the easy part. The statistical contribution is getting the uncertainty right.""")

    # 12 Window
    s = new_slide(prs); heading(s, "The Fitting Window Changes the Answer")
    cards(s, [("Too short", "Few cases: unbiased but very uncertain (days 1–20: r̂ = 0.114, wide CI)."),
              ("About right", "Days 1–40 to 1–60: r̂ ≈ 0.10, stable."),
              ("Too long", "Susceptible depletion bends the curve: days 1–110 gives r̂ = 0.067."),
              ("Practice", "Show a sensitivity plot like this one in every report.")],
          y=0.95, h=0.78)
    figure(s, f"{FIG}/fig_window.png", caption="r̂ and 95% CI by last day of window (dashed: true r)")
    notes(s, """
How sensitive is r-hat to the window? We refitted the NB GLM with windows ending from day 20 to day 110.
Short windows have few cases, so the estimate is roughly right but very uncertain.
Windows ending between days 40 and 60 give stable estimates close to 0.1.
Beyond about day 65 the estimate drifts downwards, and the confidence intervals, being narrow, confidently exclude the truth. That is because susceptible depletion bends the curve, so the exponential model is misspecified. More data plus a wrong model gives precise wrong answers.
Recommended practice: always show a window-sensitivity plot.""")

    # 13 r to R0
    s = new_slide(prs); heading(s, "From r to R₀: The Generation Interval Decides")
    equation(s, "eulerlotka", 0.42, 0.9, 4.9, 0.95)
    text(s, 0.42, 1.9, 4.9, 0.6, [("w(τ) = generation-interval density; M_w = its moment generating function (Wallinga & Lipsitch, 2007).", 9.5, False, SLATE)])
    table(s, [["Generation-interval assumption (mean 5 d)", "R₀ from r̂ = 0.101"],
              ["Exponential (SIR): 1 + r/γ", "1.51"],
              ["Gamma, sd 2.5: (1 + r·scale)^shape", "1.61"],
              ["Fixed 5 days: e^(5r)", "1.66"],
              ["SEIR, +3-day latent: (1 + 3r)(1 + r/γ)", "1.96"]],
          0.42, 2.5, 4.9, col_w=[3.4, 1.5], row_h=0.38, font=10)
    callout(s, "Same data, different R₀", "r is identified by the data; R₀ is not. It depends on an assumption about the generation interval, which must come from elsewhere (e.g. contact-tracing studies).",
            x=5.52, y=0.9, w=4.06, h=2.2)
    callout(s, "Bounds", "For a given mean Tg: 1 + rTg ≤ R₀ ≤ e^(rTg). Exponential and fixed intervals are the two extremes.",
            x=5.52, y=3.3, w=4.06, h=1.5)
    notes(s, """
This slide is subtle and important. The data give us r. We want R0. The link is the Euler-Lotka equation: one over R0 equals the moment generating function of the generation interval evaluated at minus r.
The table shows that the same growth rate gives different R0 values depending on the assumed generation interval. With an exponential interval, which the SIR model implicitly assumes, we get 1.51, close to the truth because the data came from an SIR model. A gamma interval with the same mean gives 1.61. A fixed five-day interval gives 1.66. Adding a three-day latent period gives nearly 2.
For a given mean generation time, R0 lies between 1 plus r Tg and e to the r Tg.
This is why early COVID-19 estimates of R0 ranged from about 2 to nearly 6: different assumptions about the generation interval, as well as about the data. Always state your generation-interval assumption.""")

    # 14 Section B
    section(prs, "Workflow B", "Full-Trajectory Likelihood", "Fit the whole epidemic curve with an explicit observation model", """
Workflow B uses all the data, not just the early phase. We solve the SIR model, link its predictions to the counts through a negative binomial likelihood, and maximise.""")

    # 15 Five steps
    s = new_slide(prs); heading(s, "Five Steps to Fitting a Transmission Model")
    cards(s, [("Choose the process model", "e.g. SIR with parameters θ = (β, I₀); fix γ from clinical data."),
              ("Solve numerically", "deSolve::ode gives S(t), I(t) and daily incidence λₜ(θ)."),
              ("Link to observations", "Yₜ ~ NB(ρ λₜ, k): reporting fraction and overdispersion."),
              ("Estimate", "Maximise the log-likelihood with optim (MLE), or sample a posterior (Bayesian)."),
              ("Validate", "Residuals, predictive intervals, sensitivity to fixed values.")],
          y=0.85, h=0.72, gap=0.12)
    callout(s, "Practical tips", "Optimise on unconstrained scales: log β, logit ρ, log k.\nTry several starting values.\nCheck convergence codes.",
            x=5.52, y=1.3, w=4.06, h=2.2)
    notes(s, """
Here is the general recipe, which applies to any compartmental model.
One: choose the process model and decide which parameters to estimate and which to fix. We estimate beta, fix gamma at 0.2 from clinical data, and for now treat I0 as known.
Two: solve the model numerically for any candidate parameters to get predicted daily incidence.
Three: link predictions to observations with a likelihood. We use negative binomial counts with mean rho times lambda t.
Four: estimate, by maximum likelihood with optim in R, or by Bayesian methods, covered in Crash Unit B.
Five: validate. Look at residuals, predictive intervals, and how sensitive the conclusions are to the values you fixed.
Practical tips: transform parameters to unconstrained scales so the optimiser cannot propose negative rates, use several starting values, and always check the convergence code.""")

    # 16 NB likelihood
    s = new_slide(prs); heading(s, "The Negative-Binomial Likelihood")
    equation(s, "nb", 0.42, 0.9, 9.16, 0.85)
    cards(s, [("Mean from the process model", "μₜ = ρ λₜ(β, I₀): each likelihood evaluation solves the ODEs."),
              ("Variance from the observation model", "k → ∞ gives Poisson; small k gives heavy overdispersion."),
              ("Independence given λₜ", "All randomness is treated as observation noise. Process noise is ignored, so CIs may be too narrow."),
              ("Never fit cumulative cases", "Cumulative counts are strongly autocorrelated, which makes CIs falsely narrow (King et al., 2015).")],
          y=1.9, h=0.72, w=9.16, gap=0.1)
    notes(s, """
The likelihood is a sum over days of negative binomial log-probabilities. The mean comes from the process model, rho times lambda t, and the variance is mu plus mu squared over k.
Note what this assumes. Given the deterministic trajectory, the daily counts are independent. All the randomness is observation noise. In reality the epidemic process itself is stochastic, as we saw in Week 1. Ignoring process noise tends to make confidence intervals too narrow, which we will see on the next slides.
A specific, common error: fitting cumulative case counts instead of daily incidence. Cumulative counts are highly autocorrelated; treating them as independent pretends we have far more information than we do. King and colleagues showed in 2015 that this was behind many overconfident Ebola forecasts. Always fit incidence.""")

    # 17 Fit results
    s = new_slide(prs); heading(s, "Maximum-Likelihood Fit")
    table(s, [["Parameter", "True", "MLE"], ["β", "0.300", "0.300"], ["R₀ = β/γ", "1.500", "1.501"],
              ["ρ", "0.200", "0.198"], ["k", "20", "20.1"]],
          0.42, 0.95, 4.9, col_w=[2.0, 1.45, 1.45], row_h=0.4, font=11)
    cards(s, [("Excellent recovery", "Every parameter is within 1% of the truth."),
              ("Predictive interval", "Dashed lines: 95% NB interval. About 95% of points should lie inside.")],
          y=3.15, h=0.85)
    figure(s, f"{FIG}/fig_fit.png", caption="Data, MLE fit and 95% predictive interval")
    notes(s, """
The fit recovers the truth almost exactly: beta 0.300, R0 1.501, rho 0.198, k about 20.
The dashed lines are a 95 percent predictive interval from the negative binomial. If the model is adequate, about 95 percent of points lie within it, which you can check.
Do not be too impressed. This is the best possible case. The data were generated by exactly the model we fitted, we fixed gamma and I0 at their true values, and there are over 100,000 cases. Real data never satisfy the first condition. Next we look at uncertainty and what can go wrong.""")

    # 18 Profile likelihood
    s = new_slide(prs); heading(s, "Profile Likelihood for R₀")
    equation(s, "profile", 0.42, 0.9, 9.16, 0.75)
    cards(s, [("Result", "95% CI for R₀: (1.498, 1.505). It contains the truth, 1.5."),
              ("Why profile, not Wald?", "Respects asymmetry and parameter bounds; invariant to reparameterisation."),
              ("Too good to be true?", "This interval assumes γ, I₀, N and the model are exactly right. With γ uncertain in [1/7, 1/4], R₀ = 1 + r/γ ranges 1.4–1.7.")],
          y=1.8, h=0.95, w=4.9)
    figure(s, f"{FIG}/fig_profile.png", x=5.52, y=1.8, w=4.06, h=3.4)
    notes(s, """
For confidence intervals we use the profile likelihood. For each fixed value of R0, re-maximise over the other parameters, rho and k. Plot the resulting log-likelihood. The 95 percent interval is the set of R0 values whose profile log-likelihood is within 1.92, half the chi-squared one critical value, of the maximum.
Profile intervals are preferred to Wald intervals for nonlinear models because they can be asymmetric and do not depend on parameterisation.
Our interval is 1.498 to 1.505. It contains the truth, but it is extraordinarily narrow. That precision is conditional on everything we fixed being right. If gamma is only known to lie between one-seventh and one-quarter per day, R0 alone ranges from about 1.4 to 1.7, an interval twenty times wider. Structural and fixed-parameter uncertainty usually dominate statistical uncertainty. Report them.""")

    # 19 Identifiability
    s = new_slide(prs); heading(s, "Identifiability: Can the Data Tell Parameters Apart?")
    cards(s, [("Early data: ρ and I₀ trade off", "Reported ≈ ρ I₀ e^(rt): only the product ρI₀ is identified, so the likelihood has a ridge."),
              ("Full data resolve it", "Depletion of susceptibles (via N) pins down the true epidemic size, so ρ separates from I₀."),
              ("β and γ", "Early growth identifies only r = β − γ; γ must come from elsewhere."),
              ("Remedies", "Add data streams (serology), use informative priors, or fix parameters, and say so.")],
          y=0.95, h=0.78, w=4.9)
    figure(s, f"{FIG}/fig_identifiability.png", y=0.95, h=3.6, caption="Log-likelihood contours over (log₁₀ I₀, ρ); × marks the truth")
    notes(s, """
Identifiability asks whether different parameter values give the same distribution of the data. If they do, no amount of data can separate them.
The left panel uses only the first forty days. The likelihood is a long curved ridge: reported cases are approximately rho times I0 times e to the r t, so only the product rho times I0 is identified. A high reporting fraction with few initial cases fits as well as a low reporting fraction with many.
The right panel uses all 200 days. The ridge collapses to a small ellipse around the truth, because the epidemic turns over when susceptibles are depleted, and that tells us the true number of infections relative to N.
Similarly, early growth only tells us beta minus gamma; one of them has to come from elsewhere.
Distinguish structural non-identifiability, which is impossible even with perfect data, from practical non-identifiability, which is a lack of information in the data you have. Remedies include extra data streams, priors, and fixing parameters transparently.""")

    # 20 Final size
    s = new_slide(prs); heading(s, "Workflow C: Final Size From Serology")
    equation(s, "finalsize", 0.42, 0.9, 4.9, 0.85)
    cards(s, [("Serosurvey after the wave", "451 of 800 positive: Ẑ = 0.564 (0.529, 0.599)."),
              ("Transform the CI", "R₀ = 1.47 (1.42, 1.53): the truth, 1.5, is inside."),
              ("Imperfect tests", "Correct first (Rogan–Gladen): p = (p̂ + Sp − 1) / (Se + Sp − 1)."),
              ("Bonus: reporting fraction", "114 390 cases / (0.564 × 10⁶) ≈ 0.20 = ρ.")],
          y=1.9, h=0.7, w=4.9, gap=0.1)
    callout(s, "When to use it", "A single wave in a closed population, with stable parameters, measured after the epidemic ends. It assumes homogeneous mixing; heterogeneity makes the SIR formula underestimate R₀. Antibody waning also biases Ẑ downwards.",
            x=5.52, y=0.9, w=4.06, h=2.6)
    notes(s, """
Workflow C uses a completely different data source. Suppose that after the epidemic we test a random sample of 800 people for antibodies and 451 are positive. The final attack rate Z is 0.564, with an exact binomial confidence interval.
The SIR final-size equation from Week 1 can be inverted: R0 equals minus log of one minus Z, divided by Z. Because it is monotone, we can transform the confidence limits directly. This gives R0 of 1.47, with interval 1.42 to 1.53, containing the truth.
Two practical points. Serological tests are imperfect: correct the observed prevalence for sensitivity and specificity with the Rogan-Gladen estimator before transforming. And combining serology with case counts gives the reporting fraction: total cases divided by estimated infections is 0.20, the true rho.
The callout lists the assumptions. Real populations are heterogeneous, and antibodies wane, which biases the estimate.""")

    # 21 Comparison
    s = new_slide(prs); heading(s, "Comparing the Three Workflows")
    table(s, [["", "A. Early growth (GLM)", "B. Full likelihood", "C. Final size"],
              ["Data needed", "Early incidence", "Whole incidence curve", "Post-epidemic serosurvey"],
              ["Key assumption", "Exponential window; GI distribution", "Correct process + observation model", "Single closed wave; homogeneous mixing"],
              ["Main output", "r, then R₀", "All parameters + forecasts", "R₀ (and ρ with case data)"],
              ["Speed", "Minutes, in real time", "Slower; needs ODE solver", "Only after the epidemic"],
              ["Main pitfall", "Window choice; GI assumption", "Identifiability; overconfidence", "Test accuracy; waning; heterogeneity"],
              ["Our estimate", "R₀ ≈ 1.51 (SIR GI)", "R₀ = 1.501", "R₀ = 1.47"]],
          0.42, 0.95, 9.16, col_w=[1.6, 2.5, 2.5, 2.56], row_h=0.55, font=10)
    notes(s, """
Here are the three workflows side by side.
Workflow A is fast and works in real time, but depends on the window and on the generation-interval assumption.
Workflow B uses all the data and gives every parameter plus forecasts, but needs the full model to be right and is prone to identifiability problems and overconfidence.
Workflow C needs a serosurvey after the epidemic, so it cannot inform real-time decisions, but it checks the others independently.
In our test case all three give R0 close to 1.5. With real data they often disagree, and the disagreement itself is informative. It usually signals a violated assumption.""")

    # 22 Pitfalls
    s = new_slide(prs); heading(s, "Pitfalls and Good Practice")
    cards(s, [("Initial conditions", "A wrong I₀ or start date biases β and R₀. Estimate it or test sensitivity."),
              ("Delays", "Incubation and reporting delays shift peaks. Model them or use onset dates."),
              ("Time-varying transmission", "Interventions change β. A constant-β fit over a lockdown is misspecified."),
              ("Heterogeneity", "Age, space and networks: one 'average' β may not reproduce the dynamics."),
              ("Report everything", "Model, data, window, fixed values, code (EPIFORGE 2020 guidelines).")],
          y=0.85, h=0.72, gap=0.12)
    callout(s, "Simulate, then recover", "Before fitting real data, check that your code recovers known parameters from data simulated by your own model, as we did today.",
            x=5.52, y=1.3, w=4.06, h=2.0)
    notes(s, """
Some pitfalls. Initial conditions: if I0 or the start date is wrong, beta must compensate. Delays: an epidemic curve by report date lags infections by the incubation period plus the reporting delay. Time-varying transmission: a single constant beta fitted across a lockdown cannot be right. Heterogeneity: age structure, geography and contact networks mean one average beta may not reproduce the observed dynamics.
Report everything needed to reproduce your analysis. The EPIFORGE 2020 guidelines give a checklist for epidemic forecasting studies.
The callout is the habit I most want you to adopt: test your pipeline on simulated data with known parameters before trusting it on real data.""")

    # 23 Going further
    s = new_slide(prs); heading(s, "Going Further")
    equation(s, "renewal", 5.52, 0.95, 4.06, 0.8)
    cards(s, [("Time-varying Rₜ", "Renewal equation; Cori et al. (2013), EpiEstim in R."),
              ("Bayesian inference", "Priors carry external knowledge (e.g. on γ); MCMC gives posteriors. Crash Unit B."),
              ("Stochastic process models", "Particle filters / particle MCMC and ABC include process noise."),
              ("Ensembles", "Combine several models' forecasts to address structural uncertainty.")],
          y=0.95, h=0.78, w=4.9)
    callout(s, "Renewal equation", "Expected incidence today = Rₜ × recent incidence weighted by the generation interval w. A conjugate Gamma prior gives a closed-form posterior for Rₜ.",
            x=5.52, y=1.95, w=4.06, h=1.6)
    notes(s, """
Where does this lead? Four directions, each a research area.
Time-varying reproduction numbers: the renewal equation says expected incidence today is R t times recent incidence weighted by the generation interval. Cori and colleagues showed that with a gamma prior the posterior for R t is available in closed form. The EpiEstim package implements this and was used by many countries, including Kenya, during COVID-19.
Bayesian inference lets you encode external knowledge as priors rather than fixing values. We cover this in Crash Unit B.
Stochastic process models: particle filters and particle MCMC fit models where the process itself is random, so their intervals account for process noise.
Ensembles combine models to address structural uncertainty, the uncertainty about which model is right.""")

    # 24 Lab
    s = new_slide(prs); heading(s, "Lab: Recover the Parameters Yourself")
    cards(s, [("Run the script", "R/week05_parameter_estimation/week05_estimation_demo.R reproduces every number today."),
              ("Change the window", "Find where r̂ starts to drift; explain why."),
              ("Mis-specify I₀", "Fit with I₀ = 10 instead of 50 (fixed). What happens to β̂ and ρ̂?"),
              ("Change the GI", "Recompute R₀ with a 3-day latent period. Which is 'right'?"),
              ("Try the app", "docs/parameter_estimation_app.html: interactive fitting and quiz.")],
          y=0.85, h=0.72, gap=0.12)
    callout(s, "Deliverable", "One page: your r̂ and R₀ with CIs under two generation-interval assumptions, plus a window-sensitivity plot.",
            x=5.52, y=1.3, w=4.06, h=1.8)
    notes(s, """
In the lab you will reproduce today's analysis and then break it.
Run the script; it regenerates every figure and number. Then change the window, mis-specify I0, and change the generation-interval assumption, and record what happens to the estimates.
The interactive app in the docs folder lets you fit by hand and has a short quiz.
The deliverable is one page: estimates with confidence intervals under two generation-interval assumptions, and a window-sensitivity plot, with a few sentences of interpretation.""")

    # 25 Wrap-up
    s = new_slide(prs); heading(s, "Wrap-up", "Key takeaways")
    cards(s, [("Process + observation model = likelihood", "Every estimate follows from writing both down explicitly."),
              ("r is identified; R₀ needs the generation interval", "State the assumption; show the sensitivity."),
              ("Overdispersion and window choice matter", "Use NB GLMs; show window sensitivity."),
              ("Precision is not accuracy", "Narrow CIs are conditional on fixed values and the model being right."),
              ("Combine data streams", "Serology + cases resolve what one stream cannot.")],
          y=1.05, h=0.7, w=9.16, gap=0.1)
    notes(s, """
To summarise. Estimation starts by writing down two models, process and observation; together they give the likelihood.
The data identify the growth rate; turning it into R0 needs a generation-interval assumption, which you must state.
Use negative binomial models for overdispersed counts and always show sensitivity to the fitting window.
A narrow confidence interval is only as good as the assumptions behind it.
And when one data stream cannot separate parameters, add another.""")

    # 26 Next steps
    s = new_slide(prs); heading(s, "Next Steps & Beyond", "Reading, assignment and next week")
    cards(s, [("Required reading", "Wallinga & Lipsitch (2007); King et al. (2015). Optional: Chowell (2017)."),
              ("Assignment", "Lab deliverable: r̂ and R₀ under two GI assumptions (1 page)."),
              ("Next week", "Parasitic infections: micro- vs macroparasites.")],
          y=1.2, h=0.85, w=9.16, gap=0.15)
    notes(s, """
For next week, read Wallinga and Lipsitch on generation intervals and King and colleagues on avoidable errors in outbreak modelling. Both are short and directly relevant to today. Chowell's primer is optional for those who want more on uncertainty and identifiability.
Submit the lab deliverable.
Next week we move to parasitic infections and the distinction between micro- and macroparasite models.""")

    prs.save(OUT)
    print("saved", OUT, len(prs.slides), "slides")

if __name__ == "__main__":
    build()
