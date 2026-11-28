# -------------------------------------------------------------
# Course : STA 6222 – Models for Disease Transmission and Management
# Year   : 2025–2026
# Week   : 05 – Parameter Estimation & Model Fitting
# Script : week05_estimation_demo.R
# Purpose: Simulate an outbreak with KNOWN parameters, then recover them
#          three ways (early growth GLM, full-trajectory likelihood,
#          final size from serology). Produces every figure and number in
#          the Week 5 slides and handout.
# Learning objectives:
#   - Fit Poisson and negative-binomial GLMs to early incidence
#   - Convert growth rate r into R0 under different generation intervals
#   - Fit an SIR model with a negative-binomial observation model by ML
#   - Build a profile-likelihood CI and see non-identifiability
# Usage  : Rscript R/week05_parameter_estimation/week05_estimation_demo.R
#          (from repo root)
# -------------------------------------------------------------

library(deSolve)
library(MASS)
set.seed(5222)
fig_dir <- "handouts/week05/figures"
dir.create(fig_dir, recursive = TRUE, showWarnings = FALSE)
blue <- "#003366"; gold <- "#b8860b"; red <- "#a52a2a"; green <- "#2e8b57"

# Save each figure as PDF (handout) and PNG (slides)
save_fig <- function(name, expr, w = 6, h = 3.8) {
  pdf(file.path(fig_dir, paste0(name, ".pdf")), width = w, height = h)
  par(mar = c(4.2, 4.2, 1.2, 1)); expr_fun <- expr; expr_fun(); invisible(dev.off())
  png(file.path(fig_dir, paste0(name, ".png")), width = w, height = h, units = "in", res = 200)
  par(mar = c(4.2, 4.2, 1.2, 1)); expr_fun(); invisible(dev.off())
}

## ---- 1. Truth: SIR process + negative-binomial reporting ----

N <- 1e6; I0 <- 50; gamma <- 0.2            # mean infectious period 5 days
beta_true <- 0.3; rho_true <- 0.2; k_true <- 20
days <- 0:200

# Expected daily incidence (new infections) from the SIR ODE
sir_incidence <- function(beta, I0, gamma = 0.2, N = 1e6, t = days) {
  f <- function(t, y, p) {
    inf <- beta * y[1] * y[2] / N
    list(c(-inf, inf - gamma * y[2], inf))
  }
  out <- ode(c(S = N - I0, I = I0, C = 0), t, f, NULL, method = "lsoda")
  pmax(diff(out[, "C"]), 1e-10)             # length(t) - 1 values, days 1..200
}

lambda_true <- sir_incidence(beta_true, I0)
cases <- rnbinom(length(lambda_true), mu = rho_true * lambda_true, size = k_true)
outbreak <- data.frame(day = days[-1], cases = cases)
write.csv(outbreak, "data/week5_synthetic_outbreak.csv", row.names = FALSE)

z_true <- uniroot(function(z) z - 1 + exp(-beta_true / gamma * z), c(1e-6, 1))$root
sero_n <- 800; sero_pos <- rbinom(1, sero_n, z_true)   # end-of-epidemic serosurvey

save_fig("fig_data", function() {
  plot(outbreak$day, outbreak$cases, pch = 16, cex = 0.6, col = blue,
       xlab = "Day", ylab = "Reported cases", ylim = c(0, 1.05 * max(outbreak$cases)))
  lines(outbreak$day, rho_true * lambda_true, lwd = 2, col = gold)
  legend("topright", bty = "n", pch = c(16, NA), lwd = c(NA, 2), col = c(blue, gold),
         legend = c("Observed (simulated) cases", expression("True mean " * rho * lambda[t])))
})

## ---- 2. Early growth rate by GLM ----

win <- outbreak[outbreak$day <= 40, ]
fit_pois <- glm(cases ~ day, family = poisson, data = win)
fit_nb   <- glm.nb(cases ~ day, data = win)
r_pois <- coef(fit_pois)["day"]; r_nb <- coef(fit_nb)["day"]
ci_pois <- confint.default(fit_pois)["day", ]
ci_nb   <- confint.default(fit_nb)["day", ]
disp    <- sum(residuals(fit_pois, "pearson")^2) / df.residual(fit_pois)

save_fig("fig_early_growth", function() {
  plot(win$day, win$cases, log = "y", pch = 16, col = blue, xlab = "Day",
       ylab = "Reported cases (log scale)")
  lines(win$day, fitted(fit_nb), lwd = 2, col = gold)
  legend("topleft", bty = "n", pch = c(16, NA), lwd = c(NA, 2), col = c(blue, gold),
         legend = c("Days 1-40", sprintf("NB GLM: r = %.3f / day", r_nb)))
})

# Sensitivity of r-hat to the end of the fitting window
win_end <- seq(20, 110, by = 5)
r_by_win <- t(sapply(win_end, function(e) {
  f <- glm.nb(cases ~ day, data = outbreak[outbreak$day <= e, ])
  c(coef(f)["day"], confint.default(f)["day", ])
}))
save_fig("fig_window", function() {
  plot(win_end, r_by_win[, 1], ylim = range(r_by_win, 0), pch = 16, col = blue,
       xlab = "Last day of fitting window", ylab = expression(hat(r) ~ "(per day)"))
  arrows(win_end, r_by_win[, 2], win_end, r_by_win[, 3], angle = 90, code = 3,
         length = 0.03, col = blue)
  abline(h = beta_true - gamma, lty = 2, col = red)
  text(105, beta_true - gamma, "true r = 0.1", pos = 3, col = red, cex = 0.8)
})

# r -> R0 under different generation-interval assumptions
r_hat <- unname(r_nb)
R0_sir  <- 1 + r_hat / gamma                          # exponential GI, mean 5 d
R0_seir <- (1 + r_hat * 3) * (1 + r_hat / gamma)      # + 3-day latent period
gi_shape <- 4; gi_scale <- 1.25                       # gamma GI, mean 5, sd 2.5
R0_gamma <- (1 + r_hat * gi_scale)^gi_shape

## ---- 3. Full-trajectory maximum likelihood ----

# theta = (log beta, logit rho, log k); I0 and gamma treated as known
nll <- function(theta, data = outbreak, I0_val = I0) {
  beta <- exp(theta[1]); rho <- plogis(theta[2]); k <- exp(theta[3])
  lam <- sir_incidence(beta, I0_val)[data$day]
  -sum(dnbinom(data$cases, mu = rho * lam, size = k, log = TRUE))
}
mle <- optim(c(log(0.25), qlogis(0.3), log(5)), nll, method = "Nelder-Mead",
             control = list(maxit = 2000, reltol = 1e-10))
beta_hat <- exp(mle$par[1]); rho_hat <- plogis(mle$par[2]); k_hat <- exp(mle$par[3])

# Profile likelihood for R0 = beta / gamma
R0_grid <- seq(1.49, 1.51, by = 0.0005)
prof <- sapply(R0_grid, function(R0) {
  optim(mle$par[2:3], function(th) nll(c(log(R0 * gamma), th)),
        control = list(reltol = 1e-10))$value
})
prof_ll <- -(prof - min(prof))
inside <- R0_grid[prof_ll > -qchisq(0.95, 1) / 2]
R0_ci <- range(inside)

save_fig("fig_fit", function() {
  plot(outbreak$day, outbreak$cases, pch = 16, cex = 0.6, col = blue,
       xlab = "Day", ylab = "Reported cases", ylim = c(0, 1.05 * max(outbreak$cases)))
  mu_hat <- rho_hat * sir_incidence(beta_hat, I0)
  lines(outbreak$day, mu_hat, lwd = 2, col = gold)
  lines(outbreak$day, qnbinom(0.025, mu = mu_hat, size = k_hat), lty = 2, col = gold)
  lines(outbreak$day, qnbinom(0.975, mu = mu_hat, size = k_hat), lty = 2, col = gold)
  legend("topright", bty = "n", pch = c(16, NA, NA), lwd = c(NA, 2, 1), lty = c(NA, 1, 2),
         col = c(blue, gold, gold),
         legend = c("Data", "MLE fit", "95% predictive interval"))
})

save_fig("fig_profile", function() {
  plot(R0_grid, prof_ll, type = "l", lwd = 2, col = blue,
       xlab = expression(R[0]), ylab = "Profile log-likelihood")
  abline(h = -qchisq(0.95, 1) / 2, lty = 2, col = red)
  abline(v = beta_true / gamma, lty = 3)
  text(min(R0_grid), -qchisq(0.95, 1) / 2, "95% cut-off", pos = 3, adj = 0, col = red, cex = 0.8)
}, w = 5.5, h = 3.6)

## ---- 4. Identifiability: reporting fraction vs initial size ----

I0_grid  <- exp(seq(log(10), log(250), length.out = 30))
rho_grid <- seq(0.04, 0.6, length.out = 30)
surf <- function(data) outer(I0_grid, rho_grid, Vectorize(function(i0, rho)
  -nll(c(log(beta_true), qlogis(rho), log(k_true)), data, i0)))
ll_early <- surf(outbreak[outbreak$day <= 40, ])
ll_full  <- surf(outbreak)

save_fig("fig_identifiability", function() {
  par(mfrow = c(1, 2), mar = c(4.2, 4.2, 2, 0.8))
  for (s in list(list(ll_early, "Days 1-40 only"), list(ll_full, "All 200 days"))) {
    z <- s[[1]] - max(s[[1]])
    contour(log10(I0_grid), rho_grid, z, levels = c(-1, -3, -10, -30),
            xlab = expression(log[10] ~ I[0]), ylab = expression(rho), main = s[[2]],
            col = blue, labcex = 0.6)
    points(log10(I0), rho_true, pch = 4, col = red, lwd = 2)
  }
}, w = 7, h = 3.4)

## ---- 5. Final size from serology ----

Z_hat <- sero_pos / sero_n
Z_ci  <- binom.test(sero_pos, sero_n)$conf.int
R0_from_Z <- function(Z) -log(1 - Z) / Z
R0_sero <- R0_from_Z(Z_hat); R0_sero_ci <- R0_from_Z(Z_ci)

## ---- 6. Numbers quoted in the slides and handout ----

cat(sprintf("Truth: beta=%.2f gamma=%.2f R0=%.2f r=%.2f rho=%.2f k=%g I0=%g z=%.4f\n",
            beta_true, gamma, beta_true / gamma, beta_true - gamma, rho_true, k_true, I0, z_true))
cat(sprintf("Total reported cases: %d (peak %d on day %d)\n", sum(cases), max(cases),
            outbreak$day[which.max(cases)]))
cat(sprintf("Early window days 1-40: %d cases; Pearson dispersion = %.2f\n", sum(win$cases), disp))
cat(sprintf("Poisson GLM r = %.4f (%.4f, %.4f); NB GLM r = %.4f (%.4f, %.4f); NB theta = %.1f\n",
            r_pois, ci_pois[1], ci_pois[2], r_nb, ci_nb[1], ci_nb[2], fit_nb$theta))
cat(sprintf("Doubling time = %.2f days\n", log(2) / r_hat))
cat(sprintf("R0 from r: SIR %.3f | SEIR(latent 3d) %.3f | gamma GI(mean 5, sd 2.5) %.3f\n",
            R0_sir, R0_seir, R0_gamma))
cat(sprintf("r-hat by window end: %s\n",
            paste(sprintf("%d:%.3f", win_end, r_by_win[, 1]), collapse = " ")))
cat(sprintf("MLE: beta=%.4f R0=%.4f rho=%.4f k=%.2f; NLL=%.2f\n",
            beta_hat, beta_hat / gamma, rho_hat, k_hat, mle$value))
cat(sprintf("Profile 95%% CI for R0: (%.4f, %.4f)\n", R0_ci[1], R0_ci[2]))
cat(sprintf("Serology: %d/%d positive, Z=%.4f (%.4f, %.4f); R0=%.3f (%.3f, %.3f)\n",
            sero_pos, sero_n, Z_hat, Z_ci[1], Z_ci[2], R0_sero, R0_sero_ci[1], R0_sero_ci[2]))
cat(sprintf("Implied reporting fraction: total cases / (Z_hat * N) = %.3f\n",
            sum(cases) / (Z_hat * N)))

# Self-checks: each method recovers the truth it was built to recover
stopifnot(abs(r_hat - 0.1) < 0.02,
          abs(beta_hat / gamma - 1.5) < 0.03,
          abs(rho_hat - rho_true) < 0.02,
          R0_ci[1] < 1.5, R0_ci[2] > 1.5,
          R0_sero_ci[1] < 1.5, R0_sero_ci[2] > 1.5)
