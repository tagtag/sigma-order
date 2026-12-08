# =============================================================================
# power_sensitivity.R -- sensitivity power analysis for the comparisons between
# causal texts and non-causal texts (Methods, "Sample sizes").
#
# Every comparison of the paper between causal texts and non-causal texts uses the
# rank-biserial correlation r and the two-sided Mann-Whitney U test.  The sample
# sizes were fixed before this analysis (Ref. [1]'s corpora in full; the
# Claude-Gemini corpus and the ChatGPT corpus as built).  For each comparison,
# this script gives the smallest detectable r: the smallest r that the two-sided
# Mann-Whitney U test at level alpha detects with the given power.
#
# Formula (Noether 1987, J. Am. Stat. Assoc. 82(398):645-647,
# doi:10.1080/01621459.1987.10478478):
#   N = (z_{1-alpha/2} + z_{power})^2 / (12 c (1 - c) (p - 1/2)^2)
# with N the number of written texts, c the fraction of causal texts and
# p = P(causal value > non-causal value).  With r = 2 p - 1:
#   r_min = (z_{1-alpha/2} + z_{power}) / sqrt(3 c (1 - c) N)
#
# Check by simulation: causal values ~ Normal(d, 1), non-causal values
# ~ Normal(0, 1), with d = sqrt(2) qnorm((1 + r_min) / 2), so that
# P(causal > non-causal) = (1 + r_min) / 2.  The share of simulated data sets in
# which wilcox.test (two-sided, normal approximation) gives p < alpha estimates
# the power at r_min.
#
# The numbers of causal texts and non-causal texts are counted from the stored
# results of Qwen3-4B-Base with setting 1 (every written text of every corpus).
#
# Usage:
#   Rscript power_sensitivity.R <results_delta dir> [alpha] [power] [nsim] [seed]
# Base R and jsonlite only.  Runs in about a minute.
# =============================================================================

suppressPackageStartupMessages(library(jsonlite))

args  <- commandArgs(trailingOnly = TRUE)
if (length(args) < 1) stop("usage: Rscript power_sensitivity.R <results_delta dir> [alpha] [power] [nsim] [seed]")
dir   <- args[1]
alpha <- if (length(args) >= 2) as.numeric(args[2]) else 0.05
power <- if (length(args) >= 3) as.numeric(args[3]) else 0.80
nsim  <- if (length(args) >= 4) as.integer(args[4]) else 10000L
seed  <- if (length(args) >= 5) as.integer(args[5]) else 20261208L

cat(sprintf("# %s; jsonlite %s\n", R.version.string, as.character(packageVersion("jsonlite"))))
cat(sprintf("# alpha = %g (two-sided), power = %g, nsim = %d, seed = %d\n", alpha, power, nsim, seed))

# ---- numbers of causal texts and non-causal texts per corpus ----------------
files <- sort(list.files(dir, pattern = "^blkord_Qwen_Qwen3-4B-Base__.*\\.json$", full.names = TRUE))
if (length(files) == 0) stop("no results of Qwen3-4B-Base in ", dir)
counts <- list()
for (f in files) {
    j <- fromJSON(f, simplifyVector = FALSE)
    corpus <- sub("^fixed_text_(.*)\\.json$", "\\1", basename(j$corpus))
    cats <- vapply(j$records, function(r) r$category, "")
    if (is.null(counts[[corpus]])) counts[[corpus]] <- c(causal = 0L, noncausal = 0L)
    counts[[corpus]]["causal"]    <- counts[[corpus]]["causal"]    + sum(cats == "causal")
    counts[[corpus]]["noncausal"] <- counts[[corpus]]["noncausal"] + sum(cats == "noncausal")
    cat(sprintf("# read %s: %d causal, %d non-causal\n", basename(f), sum(cats == "causal"), sum(cats == "noncausal")))
}

ref1   <- c("Fable5", "GPT54", "GPT56", "Gemini31", "Opus46")
needed <- c(ref1, "graphcorpus", "graphcorpus_gpt")
miss   <- setdiff(needed, names(counts))
if (length(miss) > 0) stop("corpora missing in ", dir, ": ", paste(miss, collapse = ", "))

comparisons <- list()
for (k in ref1) comparisons[[paste0("Ref. [1] corpus ", k)]] <- counts[[k]]
comparisons[["Ref. [1] five corpora pooled"]] <- Reduce(`+`, counts[ref1])
comparisons[["Claude-Gemini corpus"]]         <- counts[["graphcorpus"]]
comparisons[["ChatGPT corpus"]]               <- counts[["graphcorpus_gpt"]]

# ---- smallest detectable r and the simulation check -------------------------
zsum <- qnorm(1 - alpha / 2) + qnorm(power)
r_min_of <- function(n1, n2) {
    N <- n1 + n2; cc <- n1 / N
    zsum / sqrt(3 * cc * (1 - cc) * N)
}
set.seed(seed)
cat("\ncomparison\tn_causal\tn_noncausal\tsmallest_detectable_r\tP(causal>noncausal)\tsimulated_power\tmc_se\n")
for (nm in names(comparisons)) {
    n1 <- unname(comparisons[[nm]]["causal"]); n2 <- unname(comparisons[[nm]]["noncausal"])
    r  <- r_min_of(n1, n2)
    d  <- sqrt(2) * qnorm((1 + r) / 2)
    hit <- 0L
    for (s in seq_len(nsim)) {
        x <- rnorm(n1, mean = d); y <- rnorm(n2)
        if (wilcox.test(x, y, exact = FALSE)$p.value < alpha) hit <- hit + 1L
    }
    pw <- hit / nsim
    cat(sprintf("%s\t%d\t%d\t%.3f\t%.3f\t%.3f\t%.3f\n", nm, n1, n2, r, (1 + r) / 2, pw, sqrt(pw * (1 - pw) / nsim)))
}
cat("\n# smallest_detectable_r: smallest rank-biserial r detected with the stated power by the\n")
cat("# two-sided Mann-Whitney U test at the stated alpha (Noether 1987).\n")
cat("# simulated_power: share of simulated data sets with p < alpha at that r (normal location shift).\n")
