# =============================================================================
# fig_r_compare.R -- Figure 2 of version 5 of the paper (Section 3.4).
#
# For every model, quantity and corpus group: the rank-biserial correlation r of
# the midrank of the written arrangement between causal texts and non-causal
# texts, the p-value of the two-sided Mann-Whitney U test and a 95% bootstrap
# confidence interval of r.
#
#   Delta_block of the five autoregressive models (setting 1): the stored
#     midrank of the written arrangement (percentile_written of block_order_pll.py).
#   Delta_block of LLaDA-8B-Base and iLLaDA-8B-Base: [lP_l2r(x_pi) - lP_l2r(x_pibar)]/L
#     from the per-arrangement log-probabilities of block_sigma_fb.py (setting 1),
#     as in mlm_delta_l2r.py.
#   sigma of the same two MLMs: sigma_fb of block_sigma_fb.py, as in
#     sigma_midrank.py.
# Midrank: (n_below + n_equal/2)/24, ties within 1e-12, as in the two Python
# scripts.  r = 2U/(n_causal n_noncausal) - 1, with U the Mann-Whitney statistic of
# the causal texts; p from wilcox.test (normal approximation with continuity
# correction, as scipy's mannwhitneyu).
# Bootstrap: texts are resampled with replacement within each stratum (corpus x
# category), B replicates; the interval is the 2.5% and 97.5% percentiles of r.
#
# Corpus groups: the Claude-Gemini corpus (graphcorpus), the ChatGPT corpus
# (graphcorpus_gpt) and the five corpora of Ref. [1] pooled.
#
# Usage:
#   Rscript fig_r_compare.R <order-intervention dir> <data dir> <out dir> [B] [seed]
# Output: <out dir>/r_compare.tsv, <out dir>/fig2_r.pdf
# Base R (grDevices, graphics) and jsonlite only.
# =============================================================================

suppressPackageStartupMessages(library(jsonlite))

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 3) stop("usage: Rscript fig_r_compare.R <order-intervention dir> <data dir> <out dir> [B] [seed]")
oi   <- args[1]
data <- args[2]
out  <- args[3]
B    <- if (length(args) >= 4) as.integer(args[4]) else 2000L
seed <- if (length(args) >= 5) as.integer(args[5]) else 20261217L
dir.create(out, showWarnings = FALSE, recursive = TRUE)
cat(sprintf("# %s; jsonlite %s\n", R.version.string, as.character(packageVersion("jsonlite"))))
cat(sprintf("# B = %d bootstrap replicates, seed = %d\n", B, seed))

REF1 <- c("Fable5", "GPT54", "GPT56", "Gemini31", "Opus46")
TIE  <- 1e-12
midrank <- function(v, x) (sum(v < x - TIE) + 0.5 * sum(abs(v - x) <= TIE)) / length(v)
group_of <- function(corpus) ifelse(corpus == "graphcorpus", "Claude-Gemini",
                           ifelse(corpus == "graphcorpus_gpt", "ChatGPT",
                           ifelse(corpus %in% REF1, "Ref1", NA)))

# ---- autoregressive models: stored midrank of the written arrangement -------
read_ar <- function(model_tag, files) {
    rows <- list()
    for (f in files) {
        j <- fromJSON(f, simplifyVector = FALSE)
        corpus <- sub("^fixed_text_(.*)\\.json$", "\\1", basename(j$corpus))
        if (isTRUE(j$prefix_space) == FALSE) stop("not setting 1: ", f)
        for (r in j$records) {
            if (r$n_perms != 24) next
            rows[[length(rows) + 1]] <- data.frame(model = model_tag, quantity = "Delta_block",
                corpus = corpus, category = r$category, midrank = r$percentile_written,
                stringsAsFactors = FALSE)
        }
        cat(sprintf("# read %s (%s): %d records\n", basename(f), corpus, length(j$records)))
    }
    do.call(rbind, rows)
}
AR <- c("gpt2", "gpt2-medium", "gpt2-large", "gpt2-xl")
d_all <- list()
for (m in AR) {
    f1 <- file.path(oi, "results_blkord_sagawa", sprintf("blkord_%s__%s__0-1.json", m, REF1))
    f2 <- Sys.glob(file.path(data, "runpod_prefix", "results_delta", sprintf("blkord_%s__graphcorpus*__*.json", m)))
    d_all[[m]] <- read_ar(m, c(f1, f2))
}
d_all[["Qwen3-4B-Base"]] <- read_ar("Qwen3-4B-Base",
    Sys.glob(file.path(data, "runpod_prefix", "results_delta", "blkord_Qwen_Qwen3-4B-Base__*__*.json")))

# ---- MLMs: Delta_block (left-to-right) and sigma from the stored runs -------
read_mlm <- function(model_tag, files) {
    rows <- list()
    for (f in files) {
        j <- fromJSON(f, simplifyVector = FALSE)
        corpus <- sub("__[0-9]+-[0-9]+\\.json$", "", sub("^sigfb_[^_]+(-[^_]+)*__", "", basename(f)))
        for (r in j$records) {
            if (length(r$perms) != 24) next
            keys <- names(r$perms)
            l2r <- vapply(r$perms, function(v) v$ll_l2r, 0)
            sg  <- vapply(r$perms, function(v) v$sigma_fb, 0)
            rev_key <- vapply(strsplit(keys, ","), function(k) paste(rev(k), collapse = ","), "")
            L <- as.numeric(r$T)
            dl <- (l2r - l2r[rev_key]) / L
            w <- "0,1,2,3"
            rows[[length(rows) + 1]] <- data.frame(model = model_tag,
                quantity = c("Delta_block", "sigma"), corpus = corpus, category = r$category,
                midrank = c(midrank(dl, dl[w]), midrank(sg, sg[w])), stringsAsFactors = FALSE)
        }
        cat(sprintf("# read %s (%s): %d records\n", basename(f), corpus, length(j$records)))
    }
    do.call(rbind, rows)
}
d_all[["LLaDA-8B-Base"]]  <- read_mlm("LLaDA-8B-Base",
    Sys.glob(file.path(data, "runpod_prefix", "results_sigma", "sigfb_LLaDA-8B-Base__*.json")))
d_all[["iLLaDA-8B-Base"]] <- read_mlm("iLLaDA-8B-Base",
    Sys.glob(file.path(data, "runpod_illada", "results_sigma", "sigfb_iLLaDA-8B-Base__*.json")))
d <- do.call(rbind, d_all)
d$group <- group_of(d$corpus)
if (any(is.na(d$group))) stop("unknown corpus: ", paste(unique(d$corpus[is.na(d$group)]), collapse = ", "))

# ---- r, p and bootstrap interval ---------------------------------------------
r_of <- function(c, n) {
    rk <- rank(c(c, n))
    U <- sum(rk[seq_along(c)]) - length(c) * (length(c) + 1) / 2
    2 * U / (length(c) * length(n)) - 1
}
set.seed(seed)
models <- c(AR, "Qwen3-4B-Base", "LLaDA-8B-Base", "iLLaDA-8B-Base")
res <- list()
for (g in c("Claude-Gemini", "ChatGPT", "Ref1")) for (m in models) for (q in c("Delta_block", "sigma")) {
    x <- d[d$group == g & d$model == m & d$quantity == q, ]
    if (nrow(x) == 0) next
    c0 <- x$midrank[x$category == "causal"]; n0 <- x$midrank[x$category == "noncausal"]
    r <- r_of(c0, n0)
    p <- suppressWarnings(wilcox.test(c0, n0, exact = FALSE, correct = TRUE)$p.value)
    strata <- split(seq_len(nrow(x)), paste(x$corpus, x$category))
    rb <- replicate(B, {
        idx <- unlist(lapply(strata, function(s) s[sample.int(length(s), length(s), replace = TRUE)]))
        y <- x[idx, ]
        r_of(y$midrank[y$category == "causal"], y$midrank[y$category == "noncausal"])
    })
    ci <- quantile(rb, c(0.025, 0.975), names = FALSE)
    res[[length(res) + 1]] <- data.frame(group = g, model = m, quantity = q,
        n_causal = length(c0), n_noncausal = length(n0), r = r, p = p,
        ci_lo = ci[1], ci_hi = ci[2], stringsAsFactors = FALSE)
}
res <- do.call(rbind, res)
write.table(res, file.path(out, "r_compare.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
cat("\n# r of the midrank of the written arrangement, causal vs non-causal\n")
print(transform(res, r = round(r, 3), p = signif(p, 2), ci_lo = round(ci_lo, 3), ci_hi = round(ci_hi, 3)),
      row.names = FALSE)

# ---- Figure 2 ----------------------------------------------------------------
# Rows from top: five autoregressive models (Delta_block), then for each MLM
# Delta_block and sigma.  Filled circles: Delta_block; open triangles: sigma.
rows <- data.frame(model = c(AR, "Qwen3-4B-Base", "LLaDA-8B-Base", "LLaDA-8B-Base", "iLLaDA-8B-Base", "iLLaDA-8B-Base"),
                   quantity = c(rep("Delta_block", 6), "sigma", "Delta_block", "sigma"),
                   stringsAsFactors = FALSE)
ypos <- c(10, 9, 8, 7, 6, 4, 3, 1.5, 0.5)
col_ar <- "#3D3D3D"; col_mlm <- "#1F5FA8"; col_sig <- "#C0560B"
# Shows: Figure 2: dot plot of r with 95% bootstrap intervals, three panels (Claude-Gemini, ChatGPT, Ref. [1] pooled); rows: Delta_block of 5 AR models and 2 MLMs, sigma of 2 MLMs. Delta_block r +0.14 to +0.57; sigma r -0.15 to +0.05.
# Methods:
# 1. Per written text, the midrank of the written arrangement among its 24 values of Delta_block or sigma (setting 1).
# 2. Texts grouped by corpus group (Claude-Gemini, ChatGPT, the five corpora of Ref. [1] pooled) and by category.
# 3. r = rank-biserial correlation, causal vs non-causal texts (two-sided Mann-Whitney U).
# 4. Bars: 2.5% and 97.5% percentiles of r over B bootstrap replicates, texts resampled within corpus x category.
# 5. Filled circles: Delta_block; open triangles: sigma; dashed line: r = 0.
# Width 6.9 in: printed at natural size within the text width of the SciPost
# class (A4, 16 mm margins, 178 mm); smallest text 7 pt.  cairo_pdf embeds the
# fonts; where R has no cairo, pdf() is used and the fonts are not embedded.
f2 <- file.path(out, "fig2_r.pdf")
if (isTRUE(capabilities("cairo"))) {
    cairo_pdf(f2, width = 6.9, height = 2.9, pointsize = 8, family = "Helvetica")
} else {
    cat("# no cairo in this R: pdf() without embedded fonts\n")
    pdf(f2, width = 6.9, height = 2.9, pointsize = 8, family = "Helvetica", encoding = "WinAnsi.enc")
}
op <- par(mfrow = c(1, 3), oma = c(2.6, 10.4, 0.3, 0.3), mar = c(0.4, 0.6, 1.6, 0.6),
          mgp = c(1.6, 0.4, 0), tcl = -0.25, las = 1, cex = 1)
titles <- c("Claude-Gemini" = "Claude\u2013Gemini corpus", "ChatGPT" = "ChatGPT corpus",
            "Ref1" = "Corpora of Ref. [1] (pooled)")
if (!isTRUE(capabilities("cairo"))) titles[1] <- "Claude-Gemini corpus"
for (k in seq_along(titles)) {
    g <- names(titles)[k]
    plot(NA, xlim = c(-0.35, 0.75), ylim = c(0, 10.9), axes = FALSE, xlab = "", ylab = "")
    abline(v = 0, col = "#9A9A9A", lwd = 0.6, lty = 2)
    for (i in seq_len(nrow(rows))) {
        z <- res[res$group == g & res$model == rows$model[i] & res$quantity == rows$quantity[i], ]
        col <- if (rows$quantity[i] == "sigma") col_sig else if (i <= 5) col_ar else col_mlm
        segments(z$ci_lo, ypos[i], z$ci_hi, ypos[i], col = col, lwd = 1)
        points(z$r, ypos[i], pch = if (rows$quantity[i] == "sigma") 2 else 16, col = col, cex = 0.9)
    }
    ticklab <- if (isTRUE(capabilities("cairo"))) c("\u22120.25", "0", "0.25", "0.5", "0.75") else
        expression(-0.25, 0, 0.25, 0.5, 0.75)
    axis(1, at = c(-0.25, 0, 0.25, 0.5, 0.75), labels = ticklab,
         cex.axis = 7 / 8, lwd = 0.6)
    box(bty = "l", lwd = 0.6)
    title(main = titles[k], adj = 0, font.main = 1, cex.main = 9 / 8, line = 0.4)
    if (k == 1) {
        labs <- list("gpt2", "gpt2-medium", "gpt2-large", "gpt2-xl", "Qwen3-4B-Base",
                     bquote("LLaDA-8B-Base," ~ Delta[block]), bquote("LLaDA-8B-Base," ~ sigma),
                     bquote("iLLaDA-8B-Base," ~ Delta[block]), bquote("iLLaDA-8B-Base," ~ sigma))
        for (i in seq_along(labs)) mtext(labs[[i]], side = 2, at = ypos[i], line = 0.5, cex = 1, las = 1, adj = 1)
        # group headers, left-aligned at the left edge of the figure
        mtext(expression("Autoregressive models," ~ Delta[block]), side = 2, at = 10.85, line = 10.2,
              cex = 7 / 8, las = 1, adj = 0, col = "#555555")
        mtext("MLMs", side = 2, at = 4.95, line = 10.2, cex = 7 / 8, las = 1, adj = 0, col = "#555555")
    }
}
mtext(expression("Rank-biserial correlation" ~ italic(r) ~ "of the midrank of the written arrangement (causal vs non-causal)"),
      side = 1, outer = TRUE, line = 1.5, cex = 1)
par(op)
invisible(dev.off())
cat(sprintf("\n# wrote %s and %s\n", file.path(out, "r_compare.tsv"), file.path(out, "fig2_r.pdf")))
