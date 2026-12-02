# =============================================================================
#  02_did_analysis.R
#  Did ending the Umweltbonus reduce Germany's BEV share?
#  Difference-in-differences, Germany vs Austria, current (PW1) design
#
#  Design
#    outcome   Y_ct = 100 * BEV_ct / N_ct  (BEV share of new passenger cars)
#    model     Y_ct = a_c + l_t + beta * (D_c x Post_t) + e_ct
#    pre       Jan-Oct 2022            (full grant)
#    dropped   Nov 2022 - Dec 2023     (cuts, announcements, pull-forward buying)
#    post      Jan-Dec 2024            (no grant)
#    extension 2025, reported separately (Austria ended its own bonus Feb 2025)
#
#  With two units and month fixed effects, beta equals the change in the
#  monthly Germany-minus-Austria gap, so inference is done on the gap series
#  with Newey-West (HAC) standard errors, plus placebo tests in time and space.
#
#  INPUT   data/acea_panel_monthly.csv
#  OUTPUT  output/tables/did_estimates.csv
#          output/tables/did_placebo_space.csv
#          output/tables/gap_monthly.csv
#
#  STATUS  Preliminary. Part of Project Work 2; numbers are not yet reviewed
#          and are not reported in the thesis text.
#
#  Run from the repository root:   Rscript code/02_did_analysis.R
#  Packages: install.packages(c("dplyr","tidyr","readr","fixest","sandwich"))
#            remotes::install_github("synth-inference/synthdid")
# =============================================================================
suppressMessages({
  library(dplyr); library(tidyr); library(readr)
  library(fixest); library(sandwich); library(synthdid)
})

IN <- "data/acea_panel_monthly.csv"
if (!file.exists(IN)) stop("Data file not found: ", IN,
                           "\nRun this script from the repository root. No simulated fallback exists on purpose.")
dir.create("output/tables", showWarnings = FALSE, recursive = TRUE)

TREATED     <- "Germany"
MAIN        <- "Austria"
ROBUSTNESS  <- c("Netherlands", "Spain", "Finland", "Portugal", "Czechia")
EXTENDED    <- c("France", "Italy", "Belgium")

panel <- read_csv(IN, show_col_types = FALSE) |>
  mutate(date  = as.Date(paste0(month, "-01")),
         share = 100 * bev / total,
         period = case_when(
           date <= as.Date("2022-10-01") ~ "pre",
           date <= as.Date("2023-12-01") ~ "transition",
           date <= as.Date("2024-12-01") ~ "post",
           TRUE                          ~ "extension"))
stopifnot(!anyNA(panel$share), all(count(panel, country)$n == 48))

# ---- helpers -----------------------------------------------------------------
# gap series: treated minus comparison, one row per month
gap_series <- function(treated, control, months = NULL) {
  g <- panel |> filter(country %in% c(treated, control)) |>
    select(country, date, period, share) |>
    pivot_wider(names_from = country, values_from = share) |>
    mutate(gap = .data[[treated]] - .data[[control]])
  if (!is.null(months)) g <- g |> filter(!format(date, "%m") %in% months)
  g
}

# 2x2 DiD on the gap: beta = mean(gap | post) - mean(gap | pre), HAC SE
did_gap <- function(g, post_periods = "post", pre_periods = "pre", lag = 3) {
  d <- g |> filter(period %in% c(pre_periods, post_periods)) |>
    mutate(post = as.integer(period %in% post_periods))
  m <- lm(gap ~ post, data = d)
  se <- sqrt(NeweyWest(m, lag = lag, prewhite = FALSE)["post", "post"])
  b  <- unname(coef(m)["post"])
  tibble(estimate = b, se = se, ci_low = b - 1.96 * se, ci_high = b + 1.96 * se,
         p_hac = 2 * pnorm(-abs(b / se)), n_months = nrow(d))
}

# same estimate from the two-way fixed-effects regression (check)
did_twfe <- function(treated, control) {
  d <- panel |> filter(country %in% c(treated, control), period %in% c("pre", "post")) |>
    mutate(D = as.integer(country == treated), Post = as.integer(period == "post"))
  unname(coef(feols(share ~ D:Post | country + date, data = d))[1])
}

# ---- 1. Main estimate and robustness -----------------------------------------
g_main <- gap_series(TREATED, MAIN)
write_csv(g_main, "output/tables/gap_monthly.csv")

# alternative transition: only Jul-Dec 2023 left out, Jan-Jun 2023 joins the pre-period
g_alt <- g_main |> mutate(period = ifelse(date >= as.Date("2022-11-01") & date <= as.Date("2023-06-01"),
                                          "pre", period))

est <- bind_rows(
  did_gap(g_main)                                 |> mutate(spec = "Main: Germany vs Austria", group = "Main"),
  did_gap(g_main, post_periods = "extension")     |> mutate(spec = "2025 instead of 2024 (extension)", group = "Timing"),
  did_gap(g_main, post_periods = c("post","extension")) |> mutate(spec = "Post = 2024-2025", group = "Timing"),
  did_gap(g_alt)                                  |> mutate(spec = "Shorter transition (Jul-Dec 2023 left out)", group = "Timing"),
  did_gap(gap_series(TREATED, MAIN, c("12","01"))) |> mutate(spec = "December and January dropped", group = "Seasonality"),
  bind_rows(lapply(ROBUSTNESS, function(cn)
    did_gap(gap_series(TREATED, cn)) |> mutate(spec = paste("Comparison:", cn), group = "Other comparison country"))),
  bind_rows(lapply(EXTENDED, function(cn)
    did_gap(gap_series(TREATED, cn)) |> mutate(spec = paste("Comparison:", cn), group = "Extended pool")))
)

stopifnot(abs(est$estimate[1] - did_twfe(TREATED, MAIN)) < 1e-8)   # TWFE == gap DiD

# ---- 2. Synthetic control and synthetic DiD (Austria + robustness donors) -----
to_synth <- function(treated, donors) {
  d <- panel |> filter(country %in% c(treated, donors), period %in% c("pre", "post")) |>
    mutate(W = as.integer(country == treated & period == "post")) |>
    select(country, date, share, W) |> as.data.frame()
  panel.matrices(d, unit = 1, time = 2, outcome = 3, treatment = 4)
}
donors <- c(MAIN, ROBUSTNESS)
s      <- to_synth(TREATED, donors)
sdid   <- synthdid_estimate(s$Y, s$N0, s$T0)
sc     <- sc_estimate(s$Y, s$N0, s$T0)
se_sdid <- sqrt(vcov(sdid, method = "placebo"))
est <- bind_rows(est,
  tibble(spec = "Synthetic DiD (6 donors)", group = "Other estimator", estimate = as.numeric(sdid),
         se = as.numeric(se_sdid), ci_low = as.numeric(sdid) - 1.96 * as.numeric(se_sdid),
         ci_high = as.numeric(sdid) + 1.96 * as.numeric(se_sdid), n_months = 22),
  tibble(spec = "Synthetic control (6 donors)", group = "Other estimator", estimate = as.numeric(sc), n_months = 22))
sc_w <- attr(sc, "weights")$omega; names(sc_w) <- rownames(s$Y)[1:s$N0]

# ---- 3. Placebo tests ------------------------------------------------------------
# in time: pretend the grant ended in June 2022 (pre-period only: Jan-May vs Jun-Oct 2022)
g_fake <- g_main |> filter(period == "pre") |>
  mutate(period = ifelse(date >= as.Date("2022-06-01"), "post", "pre"))
est <- bind_rows(est, did_gap(g_fake, lag = 2) |> mutate(spec = "Placebo: fake end in June 2022", group = "Placebo"))

# in space: give the 'treatment' to each robustness country, compared with Austria
plac <- bind_rows(lapply(c(ROBUSTNESS, EXTENDED), function(cn)
  did_gap(gap_series(cn, MAIN)) |> mutate(placebo_treated = cn)))
rank_p    <- mean(abs(c(est$estimate[1], plac$estimate)) >= abs(est$estimate[1]))   # two-sided
rank_p_lo <- mean(c(est$estimate[1], plac$estimate) <= est$estimate[1])               # one-sided (a fall)
write_csv(plac, "output/tables/did_placebo_space.csv")

est <- est |> select(group, spec, everything())
write_csv(est, "output/tables/did_estimates.csv")

cat("\nMain DiD (Germany vs Austria, 2024 vs Jan-Oct 2022):",
    sprintf("%.2f pp (HAC SE %.2f)", est$estimate[1], est$se[1]), "\n")
cat("Rank-based placebo p (in space): two-sided", round(rank_p, 3), "| one-sided", round(rank_p_lo, 3), "\n")
cat("Synthetic control weights:\n"); print(round(sort(sc_w, decreasing = TRUE), 3))
print(est, n = Inf, width = Inf)
