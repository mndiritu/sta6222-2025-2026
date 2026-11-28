# -------------------------------------------------------------
# Course : STA 6222 – Models for Disease Transmission and Management
# Year   : 2025–2026
# Week   : 01 – Introduction to Disease Transmission Modelling
# Script : week01_intro_figures.R
# Purpose: Deterministic vs stochastic transmission – figures and
#          numbers quoted in the Week 1 student handout
# Learning objectives:
#   - Simulate a Galton–Watson branching process and estimate the
#     extinction probability by Monte Carlo
#   - Solve the deterministic SIR ODEs and check final size / peak
#   - Simulate the stochastic (Markov) SIR model with Gillespie's
#     algorithm and compare with the ODE solution
# Usage  : Rscript R/week01_intro/week01_intro_figures.R   (from repo root)
# -------------------------------------------------------------

library(deSolve)
set.seed(6222)
out_dir <- "handouts/week01/figures"
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

## ---- 1. Galton–Watson branching process ----

# Number of generations until extinction (Inf if still alive at max_gen
# or above cap, i.e. a "major" outbreak).
gw_extinct <- function(roffspring, max_gen = 50, cap = 1e4) {
  z <- 1
  for (g in seq_len(max_gen)) {
    z <- sum(roffspring(z))
    if (z == 0) return(TRUE)
    if (z > cap) return(FALSE)
  }
  FALSE
}

# Extinction probability: smallest root of G(s) = s, by fixed-point iteration
q_fixed <- function(G, n = 5000) { q <- 0; for (i in 1:n) q <- G(q); q }

R_grid <- seq(0.2, 4, by = 0.02)
q_pois <- sapply(R_grid, function(R) q_fixed(function(s) exp(-R * (1 - s))))
q_binom <- sapply(R_grid[R_grid <= 2], function(R) {
  p <- R / 2; q_fixed(function(s) (1 - p + p * s)^2)
})
q_geom <- pmin(1, 1 / R_grid)

# Monte Carlo check, Poisson offspring
R_mc <- c(0.5, 1, 1.5, 2, 3)
q_mc <- sapply(R_mc, function(R)
  mean(replicate(4000, gw_extinct(function(n) rpois(n, R)))))

pdf(file.path(out_dir, "fig_extinction.pdf"), width = 6, height = 4)
par(mar = c(4.2, 4.2, 1, 1))
plot(R_grid, q_pois, type = "l", lwd = 2, col = "#003366", ylim = c(0, 1),
     xlab = expression("Mean offspring " * R), ylab = "Extinction probability q")
lines(R_grid[R_grid <= 2], q_binom, lwd = 2, lty = 2, col = "#b8860b")
lines(R_grid, q_geom, lwd = 2, lty = 3, col = "#a52a2a")
points(R_mc, q_mc, pch = 19, col = "#003366")
abline(v = 1, col = "grey60")
legend("topright", bty = "n", lwd = 2, lty = c(1, 2, 3, NA), pch = c(NA, NA, NA, 19),
       col = c("#003366", "#b8860b", "#a52a2a", "#003366"),
       legend = c("Poisson(R)", "Binomial(2, R/2)", "Geometric, mean R",
                  "Simulated (Poisson, 4000 runs)"))
invisible(dev.off())

# Classroom coin game: Binomial(2, 1/2), critical case R = 1
coin_q <- Reduce(function(q, i) (0.5 + 0.5 * q)^2, 1:5, 0, accumulate = TRUE)[-1]
coin_sizes <- replicate(20000, {
  z <- 1; tot <- 1
  for (g in 1:1000) { z <- rbinom(1, 2 * z, 0.5); tot <- tot + z; if (z == 0) break }
  tot
})

## ---- 2. Deterministic SIR ----

N <- 1000; beta <- 0.3; gamma <- 0.1; R0 <- beta / gamma; I0 <- 1
times <- seq(0, 150, by = 0.25)
sir <- function(t, y, p) with(as.list(y), {
  inf <- beta * S * I / N
  list(c(S = -inf, I = inf - gamma * I, R = gamma * I))
})
ode_out <- as.data.frame(ode(c(S = N - I0, I = I0, R = 0), times, sir, NULL))

pdf(file.path(out_dir, "fig_sir_ode.pdf"), width = 6, height = 3.8)
par(mar = c(4.2, 4.2, 1, 1))
matplot(ode_out$time, ode_out[, c("S", "I", "R")], type = "l", lty = 1, lwd = 2,
        col = c("#d2691e", "#003366", "#2e8b57"),
        xlab = "Time (days)", ylab = "Number of individuals")
abline(h = N / R0, lty = 3, col = "grey40")
text(140, N / R0, expression(S == N / R[0]), pos = 3, cex = 0.8)
legend("right", bty = "n", lwd = 2, col = c("#d2691e", "#003366", "#2e8b57"),
       legend = c("S(t)", "I(t)", "R(t)"))
invisible(dev.off())

z_final <- uniroot(function(z) z - 1 + exp(-R0 * z), c(1e-6, 1))$root
I_peak_theory <- N * (1 - (1 + log(R0)) / R0)

## ---- 3. Stochastic SIR (Gillespie) ----

gillespie_sir <- function(N, beta, gamma, I0, tmax) {
  S <- N - I0; I <- I0; t <- 0
  ts <- t; Is <- I
  while (I > 0 && t < tmax) {
    a1 <- beta * S * I / N; a2 <- gamma * I
    t <- t + rexp(1, a1 + a2)
    if (runif(1) < a1 / (a1 + a2)) { S <- S - 1; I <- I + 1 } else I <- I - 1
    ts <- c(ts, t); Is <- c(Is, I)
  }
  list(t = ts, I = Is, final = N - S)
}

runs <- replicate(40, gillespie_sir(N, beta, gamma, I0, 150), simplify = FALSE)
pdf(file.path(out_dir, "fig_sir_stoch.pdf"), width = 6, height = 3.8)
par(mar = c(4.2, 4.2, 1, 1))
plot(NA, xlim = c(0, 150), ylim = c(0, 470), xlab = "Time (days)",
     ylab = "Infectious I(t)")
for (r in runs) lines(r$t, r$I, type = "s",
                      col = if (r$final < 50) "#a52a2a80" else "#00336650")
lines(ode_out$time, ode_out$I, lwd = 3, col = "black")
legend("topright", bty = "n", lwd = c(3, 1, 1),
       col = c("black", "#003366", "#a52a2a"),
       legend = c("Deterministic ODE", "Stochastic: major outbreak",
                  "Stochastic: minor outbreak (< 50 cases)"))
invisible(dev.off())

finals <- replicate(2000, gillespie_sir(N, beta, gamma, I0, Inf)$final)
pdf(file.path(out_dir, "fig_final_size.pdf"), width = 6, height = 3.4)
par(mar = c(4.2, 4.2, 1, 1))
hist(finals, breaks = seq(0, N, by = 20), col = "#00336680", border = "white",
     main = "", xlab = "Final epidemic size (total ever infected, N = 1000)",
     ylab = "Number of runs (of 2000)")
abline(v = N * z_final, lwd = 2, lty = 2)
invisible(dev.off())

## ---- 4. Numbers quoted in the handout ----

cat(sprintf("Coin game P(extinct by gen n), n=1..5: %s\n",
            paste(round(coin_q, 4), collapse = ", ")))
cat(sprintf("Coin game total size: median %g, mean %.1f, P(>100) %.3f, max %g\n",
            median(coin_sizes), mean(coin_sizes), mean(coin_sizes > 100), max(coin_sizes)))
cat(sprintf("Poisson q at R = %s: theory %s | simulated %s\n",
            paste(R_mc, collapse = "/"),
            paste(round(sapply(R_mc, function(R) q_fixed(function(s) exp(-R * (1 - s)))), 3), collapse = "/"),
            paste(round(q_mc, 3), collapse = "/")))
cat(sprintf("SIR: R0 = %g, final size z = %.4f (%.0f people)\n", R0, z_final, N * z_final))
cat(sprintf("SIR: peak I ODE = %.1f at t = %.1f; formula = %.1f\n",
            max(ode_out$I), ode_out$time[which.max(ode_out$I)], I_peak_theory))
cat(sprintf("SIR: ODE final size = %.1f\n", tail(ode_out$R, 1)))
cat(sprintf("Gillespie: P(minor, < 50) = %.3f (theory 1/R0 = %.3f); mean size of major = %.1f\n",
            mean(finals < 50), 1 / R0, mean(finals[finals >= 50])))

# Self-checks: theory vs numerics
stopifnot(abs(tail(ode_out$R, 1) / N - z_final) < 0.01,
          abs(max(ode_out$I) - I_peak_theory) < 2,
          abs(mean(finals < 50) - 1 / R0) < 0.05,
          abs(q_mc[R_mc == 2] - 0.2032) < 0.03)
