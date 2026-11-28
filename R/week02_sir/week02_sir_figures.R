# -------------------------------------------------------------
# Course : STA 6222 – Models for Disease Transmission and Management
# Year   : 2025–2026
# Week   : 02 – Classical Epidemic Models: The SIR Framework
# Script : week02_sir_figures.R
# Purpose: Figures and numbers for the Week 2 handout
# Learning objectives:
#   - Solve the SIR ODEs (proportions) for several R0 values
#   - Track Re(t) = R0 s(t) and see the epidemic turn at s = 1/R0
#   - Draw the (s, i) phase plane and check the conserved quantity
#   - Compare final size and peak with the herd immunity threshold
#   - Explore permanent vs temporary reductions in beta
#   - Check the Kermack–McKendrick sech^2 approximation
# Usage  : Rscript R/week02_sir/week02_sir_figures.R   (from repo root)
# -------------------------------------------------------------

library(deSolve)
fig_dir <- "handouts/week02/figures"
dir.create(fig_dir, recursive = TRUE, showWarnings = FALSE)
blue <- "#003366"; gold <- "#b8860b"; red <- "#a52a2a"; green <- "#2e8b57"; grey <- "grey50"

save_fig <- function(name, f, w = 6, h = 3.8) {
  pdf(file.path(fig_dir, paste0(name, ".pdf")), width = w, height = h)
  par(mar = c(4.2, 4.2, 1.2, 1)); f(); invisible(dev.off())
}

# SIR in proportions; beta may be a function of time
sir_prop <- function(R0, gamma = 0.2, i0 = 1e-3, times = seq(0, 250, by = 0.1),
                     beta_t = function(t) R0 * gamma, s0 = 1 - i0) {
  f <- function(t, y, p) {
    inf <- beta_t(t) * y[1] * y[2]
    list(c(-inf, inf - gamma * y[2], gamma * y[2]))
  }
  out <- as.data.frame(ode(c(s = s0, i = i0, r = 1 - s0 - i0), times, f, NULL, method = "lsoda"))
  out
}
# Final size z = 1 - s_inf. Exact: log(s0 / s_inf) = R0 (1 - s_inf) (r0 = 0); s0 -> 1 gives 1 - z = exp(-R0 z)
final_size <- function(R0, s0 = 1) {
  f <- function(z) log(s0 / (1 - z)) - R0 * z
  if (s0 == 1 && R0 <= 1) return(0)
  uniroot(f, c(if (s0 == 1) 1e-9 else 0, 1 - 1e-12))$root
}
peak_formula <- function(R0) 1 - (1 + log(R0)) / R0

## ---- 1. Curves for R0 = 1.2, 2.5, 5 (gamma = 0.2, D = 5 days) ----
R0s <- c(1.2, 2.5, 5); cols <- c(gold, blue, green)
runs <- lapply(R0s, sir_prop, times = seq(0, 400, by = 0.1))
save_fig("fig_r0_curves", function() {
  plot(NA, xlim = c(0, 250), ylim = c(0, 0.5), xlab = "Time (days)", ylab = "Infectious proportion i(t)")
  for (k in seq_along(R0s)) lines(runs[[k]]$time, runs[[k]]$i, lwd = 2, col = cols[k])
  legend("topright", bty = "n", lwd = 2, col = cols, legend = paste0("R0 = ", R0s))
})
tab <- t(sapply(seq_along(R0s), function(k) {
  o <- runs[[k]]
  c(R0 = R0s[k], peak = max(o$i), t_peak = o$time[which.max(o$i)], z_ode = tail(o$r + o$i, 1),
    z_formula = final_size(R0s[k]), z_exact_s0 = final_size(R0s[k], 1 - 1e-3), peak_formula = peak_formula(R0s[k]), hit = 1 - 1 / R0s[k])
}))

## ---- 2. Re(t) and s(t) for R0 = 2.5 ----
o <- runs[[2]]
save_fig("fig_re", function() {
  par(mar = c(4.2, 4.2, 1.2, 4.2))
  plot(o$time, 2.5 * o$s, type = "l", lwd = 2, col = red, xlim = c(0, 150), ylim = c(0, 2.6),
       xlab = "Time (days)", ylab = expression(R[e](t) == R[0] * s(t)))
  abline(h = 1, lty = 2, col = grey)
  tp <- o$time[which.max(o$i)]; abline(v = tp, lty = 3)
  par(new = TRUE)
  plot(o$time, o$i, type = "l", lwd = 2, col = blue, xlim = c(0, 150), axes = FALSE, xlab = "", ylab = "")
  axis(4, col.axis = blue); mtext("i(t)", side = 4, line = 2.5, col = blue)
  legend("right", bty = "n", lwd = 2, col = c(red, blue), legend = c(expression(R[e](t)), "i(t)"))
  text(tp, 0.02, "peak: Re = 1", pos = 4, cex = 0.8)
})

## ---- 3. Phase plane (s, i), R0 = 2.5 ----
save_fig("fig_phase", function() {
  plot(NA, xlim = c(0, 1), ylim = c(0, 0.6), xlab = "Susceptible proportion s", ylab = "Infectious proportion i")
  polygon(c(0, 1, 0), c(1, 0, 0), col = "grey95", border = NA)
  for (s0 in c(0.999, 0.9, 0.8, 0.7, 0.6, 0.5)) {
    i0 <- if (s0 > 0.99) 1e-3 else 0.02
    p <- sir_prop(2.5, i0 = i0, s0 = s0, times = seq(0, 400, by = 0.2))
    lines(p$s, p$i, lwd = 1.8, col = blue)
    k <- which.max(p$i); arrows(p$s[k], p$i[k], p$s[k + 3], p$i[k + 3], length = 0.07, col = blue)
  }
  abline(v = 1 / 2.5, lty = 2, col = red)
  text(1 / 2.5, 0.57, "s = 1/R0", pos = 4, col = red, cex = 0.85)
  lines(c(0, 1), c(1, 0), col = grey)
})
# Conserved quantity check: V = i + s - (1/R0) log s
V <- with(o, i + s - log(s) / 2.5); cons_err <- diff(range(V))

## ---- 4. Final size and peak vs R0 against the HIT ----
Rg <- seq(1.01, 6, by = 0.01)
zg <- sapply(Rg, final_size)
save_fig("fig_overshoot", function() {
  plot(Rg, zg, type = "l", lwd = 2, col = blue, ylim = c(0, 1), xlab = expression(R[0]),
       ylab = "Proportion of population")
  lines(Rg, 1 - 1 / Rg, lwd = 2, lty = 2, col = red)
  lines(Rg, peak_formula(Rg), lwd = 2, lty = 3, col = green)
  legend("bottomright", bty = "n", lwd = 2, lty = c(1, 2, 3), col = c(blue, red, green),
         legend = c("Final size z (ever infected)", "Herd immunity threshold 1 - 1/R0", "Peak prevalence"))
})

## ---- 5. Interventions: beta reduced by 30% ----
# seeded with i0 = 1e-6 so the epidemic peaks after the intervention starts
R0i <- 2.5; g <- 0.2; i0i <- 1e-6
base <- sir_prop(R0i, i0 = i0i, times = seq(0, 400, by = 0.1))
perm <- sir_prop(R0i, i0 = i0i, times = seq(0, 400, by = 0.1), beta_t = function(t) R0i * g * ifelse(t >= 25, 0.7, 1))
temp <- sir_prop(R0i, i0 = i0i, times = seq(0, 400, by = 0.1), beta_t = function(t) R0i * g * ifelse(t >= 25 & t < 55, 0.7, 1))
save_fig("fig_intervention", function() {
  plot(base$time, base$i, type = "l", lwd = 2, col = grey, xlim = c(0, 250), ylim = c(0, 0.25),
       xlab = "Time (days)", ylab = "Infectious proportion i(t)")
  lines(perm$time, perm$i, lwd = 2, col = blue)
  lines(temp$time, temp$i, lwd = 2, col = gold, lty = 2)
  rect(25, -1, 55, 1, col = rgb(0, 0, 0, 0.06), border = NA)
  legend("topright", bty = "n", lwd = 2, lty = c(1, 1, 2), col = c(grey, blue, gold),
         legend = c("No intervention", "beta -30% from day 25 (permanent)", "beta -30% days 25-55 only"))
})
iv <- sapply(list(none = base, permanent = perm, temporary = temp), function(x)
  c(peak = max(x$i), t_peak = x$time[which.max(x$i)], z = tail(x$r + x$i, 1)))

## ---- 6. Kermack–McKendrick sech^2 approximation ----
km_approx <- function(R0, s0, gamma, t) {
  a <- sqrt((s0 * R0 - 1)^2 + 2 * s0 * R0^2 * (1 - s0))
  phi <- atanh((s0 * R0 - 1) / a)
  gamma * a^2 / (2 * s0 * R0^2) / cosh(a * gamma * t / 2 - phi)^2     # dr/dt
}
km_check <- lapply(c(1.1, 2.5), function(R0) {
  ex <- sir_prop(R0, times = seq(0, 1000, by = 0.1))
  list(R0 = R0, t = ex$time, exact = 0.2 * ex$i, approx = km_approx(R0, 1 - 1e-3, 0.2, ex$time))
})
save_fig("fig_km", function() {
  par(mfrow = c(1, 2), mar = c(4.2, 4.2, 2, 0.8))
  for (k in km_check) {
    plot(k$t, k$exact, type = "l", lwd = 2, col = blue, xlim = c(0, if (k$R0 < 2) 1000 else 120),
         xlab = "Time (days)", ylab = "Removal rate dr/dt", main = bquote(R[0] == .(k$R0)))
    lines(k$t, k$approx, lwd = 2, lty = 2, col = red)
    if (k$R0 < 2) legend("topright", bty = "n", lwd = 2, lty = c(1, 2), col = c(blue, red),
                         legend = c("Exact (ODE)", "KM sech^2"), cex = 0.8)
  }
}, w = 7.5, h = 3.4)
km_err <- sapply(km_check, function(k) max(abs(k$approx - k$exact)) / max(k$exact))

## ---- 7. Euler vs ODE solver (step-size illustration) ----
euler <- function(R0, dt, tmax = 150, gamma = 0.2, i0 = 1e-3) {
  s <- 1 - i0; i <- i0; ipk <- i
  for (n in seq_len(tmax / dt)) { inf <- R0 * gamma * s * i; s <- s - inf * dt; i <- i + (inf - gamma * i) * dt; ipk <- max(ipk, i) }
  c(dt = dt, peak = ipk)
}
eul <- t(sapply(c(2, 1, 0.5, 0.1, 0.01), euler, R0 = 2.5))

## ---- 8. Numbers quoted in the handout ----
cat("R0 table (gamma = 0.2):\n"); print(round(tab, 4))
cat(sprintf("Conserved quantity range along R0=2.5 trajectory: %.2e\n", cons_err))
cat("Intervention (R0 = 2.5, i0 = 1e-6, beta -30% from day 25):\n"); print(round(iv, 4))
cat(sprintf("KM sech^2 max relative error: R0=1.1 %.3f, R0=2.5 %.3f\n", km_err[1], km_err[2]))
cat("Euler peak by step size (exact peak above):\n"); print(round(eul, 4))
cat(sprintf("Exercise numbers: z(1.5)=%.4f, z(2)=%.4f, z(3)=%.4f; R0 from c=10,p=0.05,D=5: %.2f\n",
            final_size(1.5), final_size(2), final_size(3), 10 * 0.05 * 5))

stopifnot(cons_err < 1e-4,
          all(abs(tab[, "z_ode"] - tab[, "z_exact_s0"]) < 1e-4),
          all(abs(tab[, "peak"] - tab[, "peak_formula"]) < 2e-3),
          all(zg > 1 - 1 / Rg),            # overshoot: final size always exceeds HIT
          km_err[1] < 0.1)
