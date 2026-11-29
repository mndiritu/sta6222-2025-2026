# -------------------------------------------------------------
# Course : STA 6222 – Models for Disease Transmission and Management
# Year   : 2025–2026
# Week   : 03 – SEIR Models (Latent Period)
# Script : week03_seir_figures.R
# Purpose: Figures and numbers for the Week 3 handout
# Learning objectives:
#   - Compare SEIR with SIR at the same R0 (lecture baseline beta=0.5,
#     sigma=0.2, gamma=0.1)
#   - Quantify how the latent period changes growth rate, peak timing and
#     peak height but not R0 or the final size
#   - Derive the SEIR growth rate from the linearised (E, I) system
#   - Explore Erlang-distributed latent periods (linear chain trick)
#   - Compare Euler with an adaptive solver
# Usage  : Rscript R/week03_seir/week03_seir_figures.R   (from repo root)
# -------------------------------------------------------------

library(deSolve)
fig_dir <- "handouts/week03/figures"
dir.create(fig_dir, recursive = TRUE, showWarnings = FALSE)
blue <- "#003366"; gold <- "#b8860b"; red <- "#a52a2a"; green <- "#2e8b57"; grey <- "grey50"
save_fig <- function(name, f, w = 6, h = 3.8) {
  pdf(file.path(fig_dir, paste0(name, ".pdf")), width = w, height = h)
  par(mar = c(4.2, 4.2, 1.2, 1)); f(); invisible(dev.off())
}

# SEIR in proportions with k latent stages (k = 1: standard SEIR; k = 0: SIR)
seir_k <- function(beta, sigma, gamma, k = 1, e0 = 0.01, times = seq(0, 400, by = 0.1), beta_t = NULL) {
  if (is.null(beta_t)) beta_t <- function(t) beta
  if (k == 0) {
    f <- function(t, y, p) { inf <- beta_t(t) * y[1] * y[2]; list(c(-inf, inf - gamma * y[2], gamma * y[2])) }
    o <- as.data.frame(ode(c(S = 1 - e0, I = e0, R = 0), times, f, NULL))
    o$E <- 0; return(o)
  }
  f <- function(t, y, p) {
    S <- y[1]; E <- y[2:(k + 1)]; I <- y[k + 2]
    inf <- beta_t(t) * S * I
    dE <- numeric(k); dE[1] <- inf - k * sigma * E[1]
    if (k > 1) for (j in 2:k) dE[j] <- k * sigma * (E[j - 1] - E[j])
    list(c(-inf, dE, k * sigma * E[k] - gamma * I, gamma * I))
  }
  y0 <- c(1 - e0, e0, rep(0, k - 1), 0, 0)
  o <- as.data.frame(ode(y0, times, f, NULL))
  names(o) <- c("time", "S", paste0("E", 1:k), "I", "R")
  o$E <- rowSums(o[, paste0("E", 1:k), drop = FALSE]); o
}
summ <- function(o) c(peak_I = max(o$I), t_peak = o$time[which.max(o$I)], z = 1 - tail(o$S, 1))
final_size <- function(R0) uniroot(function(z) 1 - z - exp(-R0 * z), c(1e-9, 1))$root
# Exact early growth rate: dominant root of (r + sigma)(r + gamma) = sigma beta
r_seir <- function(beta, sigma, gamma) (-(sigma + gamma) + sqrt((sigma - gamma)^2 + 4 * sigma * beta)) / 2

b <- 0.5; s <- 0.2; g <- 0.1; R0 <- b / g

## ---- 1. SEIR vs SIR at the same R0 ----
seir <- seir_k(b, s, g); sir <- seir_k(b, s, g, k = 0)
save_fig("fig_seir_vs_sir", function() {
  plot(seir$time, seir$I, type = "l", lwd = 2, col = red, xlim = c(0, 120), ylim = c(0, 0.65),
       xlab = "Time (days)", ylab = "Proportion of population")
  lines(seir$time, seir$E, lwd = 2, col = gold)
  lines(sir$time, sir$I, lwd = 2, lty = 2, col = blue)
  legend("topright", bty = "n", lwd = 2, lty = c(1, 1, 2), col = c(red, gold, blue),
         legend = c("SEIR: infectious I(t)", "SEIR: exposed E(t)", "SIR: infectious I(t)"))
})

## ---- 2. Varying the latent period at fixed R0 = 5 ----
Ls <- c(2, 5, 10); cols <- c(green, red, blue)
lat <- lapply(Ls, function(L) seir_k(b, 1 / L, g))
save_fig("fig_latent", function() {
  plot(NA, xlim = c(0, 150), ylim = c(0, 0.6), xlab = "Time (days)", ylab = "Infectious proportion I(t)")
  lines(sir$time, sir$I, lwd = 2, lty = 2, col = grey)
  for (k in seq_along(Ls)) lines(lat[[k]]$time, lat[[k]]$I, lwd = 2, col = cols[k])
  legend("topright", bty = "n", lwd = 2, lty = c(2, 1, 1, 1), col = c(grey, cols),
         legend = c("SIR (no latency)", paste0("latent period ", Ls, " days")))
})
lat_tab <- rbind(SIR = c(L = 0, r = b - g, summ(sir)),
                 t(sapply(seq_along(Ls), function(k) c(L = Ls[k], r = r_seir(b, 1 / Ls[k], g), summ(lat[[k]])))))

## ---- 3. Growth rate vs latent period at fixed R0 ----
Lg <- seq(0.01, 14, by = 0.05)
save_fig("fig_growth", function() {
  plot(Lg, sapply(Lg, function(L) r_seir(b, 1 / L, g)), type = "l", lwd = 2, col = blue,
       xlab = "Mean latent period 1/sigma (days)", ylab = "Early growth rate r (per day)", ylim = c(0, 0.42))
  abline(h = b - g, lty = 2, col = grey); text(10, b - g, "SIR: r = beta - gamma", pos = 3, cex = 0.8)
})

## ---- 4. Erlang-distributed latent periods (same mean 5 days) ----
ks <- c(1, 2, 4, 16); kc <- c(red, gold, green, blue)
erl <- lapply(ks, function(k) seir_k(b, s, g, k = k))
save_fig("fig_erlang", function() {
  plot(NA, xlim = c(0, 100), ylim = c(0, 0.5), xlab = "Time (days)", ylab = "Infectious proportion I(t)")
  for (j in seq_along(ks)) lines(erl[[j]]$time, erl[[j]]$I, lwd = 2, col = kc[j])
  legend("topright", bty = "n", lwd = 2, col = kc,
         legend = c("k = 1 (exponential)", "k = 2", "k = 4", "k = 16 (nearly fixed)"))
})
# Growth rate with Erlang(k) latency: root of (1 + r/(k sigma))^k (1 + r/gamma) = R0
r_erl <- function(k) uniroot(function(r) (1 + r / (k * s))^k * (1 + r / g) - R0, c(1e-6, 2))$root
erl_tab <- t(sapply(seq_along(ks), function(j) c(k = ks[j], r = r_erl(ks[j]), summ(erl[[j]]))))

## ---- 5. Intervention: lockdown reduces beta (not sigma) ----
lock <- seir_k(b, s, g, beta_t = function(t) ifelse(t >= 30, 0.6 * b, b))
save_fig("fig_intervention", function() {
  plot(seir$time, seir$I, type = "l", lwd = 2, col = grey, xlim = c(0, 200), ylim = c(0, 0.45),
       xlab = "Time (days)", ylab = "Infectious proportion I(t)")
  lines(lock$time, lock$I, lwd = 2, col = blue)
  abline(v = 30, lty = 3)
  legend("topright", bty = "n", lwd = 2, col = c(grey, blue),
         legend = c("No intervention (R0 = 5)", "beta reduced 40% from day 30"))
})

## ---- 6. Euler vs adaptive solver (peak I) ----
euler_peak <- function(dt, tmax = 200) {
  S <- 0.99; E <- 0.01; I <- 0; R <- 0; pk <- 0
  for (n in seq_len(tmax / dt)) {
    inf <- b * S * I
    S2 <- S - inf * dt; E2 <- E + (inf - s * E) * dt; I2 <- I + (s * E - g * I) * dt
    S <- S2; E <- E2; I <- I2; pk <- max(pk, I)
  }
  pk
}
eul <- sapply(c(1, 0.5, 0.1, 0.01), euler_peak)

## ---- 7. Conserved quantity V = S + E + I - (1/R0) log S ----
V <- with(seir, S + E + I - log(S) / R0); cons <- diff(range(V))

## ---- 8. Numbers ----
cat(sprintf("Baseline: R0 = %.1f, r_SEIR = %.4f, r_SIR = %.2f, doubling SEIR %.2f d, SIR %.2f d, mean GI %.0f d\n",
            R0, r_seir(b, s, g), b - g, log(2) / r_seir(b, s, g), log(2) / (b - g), 1 / s + 1 / g))
cat(sprintf("Check R0 from r: (1+r/sigma)(1+r/gamma) = %.4f\n", (1 + r_seir(b, s, g) / s) * (1 + r_seir(b, s, g) / g)))
cat("Latent-period table (R0 = 5):\n"); print(round(lat_tab, 4))
cat(sprintf("Final size formula z(5) = %.4f\n", final_size(R0)))
cat("Erlang table (mean latent 5 d):\n"); print(round(erl_tab, 4))
cat(sprintf("Lockdown: peak %.4f day %.1f, final %.4f (vs %.4f day %.1f, %.4f)\n",
            max(lock$I), lock$time[which.max(lock$I)], 1 - tail(lock$S, 1), max(seir$I), seir$time[which.max(seir$I)], 1 - tail(seir$S, 1)))
cat(sprintf("Euler peak I, dt = 1, 0.5, 0.1, 0.01: %s (adaptive: %.4f)\n", paste(round(eul, 4), collapse = ", "), max(seir$I)))
cat(sprintf("Conserved V range: %.2e\n", cons))
cat(sprintf("With demography mu = 1/(50*365): R0 = %.4f\n", {mu <- 1 / (50 * 365); b * s / ((s + mu) * (g + mu))}))

stopifnot(cons < 1e-5,
          all(abs(lat_tab[, "z"] - final_size(R0)) < 0.002),           # final size independent of latency
          diff(lat_tab[-1, "t_peak"]) > 0,                                # longer latency -> later peak
          abs(r_seir(b, s, g) - lat_tab[3, "r"]) < 1e-12,
          abs(eul[4] - max(seir$I)) < 1e-3)
