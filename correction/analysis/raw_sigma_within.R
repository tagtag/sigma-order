#!/usr/bin/env Rscript
# =============================================================================
# raw_sigma_within.R
#
# Tests on sigma in its own units (per token), with no conversion to ranks.
# Per text, from the 24 arrangements:
#   excess     sigma(written order ABCD) - mean sigma over the other 23
#   slope      OLS slope of sigma on the number of causal-order violations
#              (0..3, chain_reference_violations: counted against A->B->C->D; for empty texts the
#              same count against the written order, as a placebo)
#   slope_fs   the same slope with the first sentence as a fixed effect
#              (sigma ~ violations + first sentence), i.e. within orders that
#              share their first sentence
#   written    sigma of the written order itself
# Per group (chain / empty): mean, sd, one-sample t-test against 0.
# Chain vs empty: Welch t-test on the means, difference and its 95 % CI.
#
# usage: Rscript raw_sigma_within.R sigma.csv corpus.jsonl outdir
#   sigma.csv     long table (evaluator, id, order, sigma)
#   corpus.jsonl  per text: id, graph (chain / empty), permutations (order, violations)
# output: outdir/raw_sigma_within.csv, outdir/raw_sigma_within_log.txt
# =============================================================================
suppressPackageStartupMessages(library(jsonlite))
a <- commandArgs(trailingOnly = TRUE)
if (length(a) != 3) { cat("usage: Rscript raw_sigma_within.R sigma.csv corpus.jsonl outdir\n"); quit(status = 1) }
dir.create(a[3], showWarnings = FALSE, recursive = TRUE)
lf <- file(file.path(a[3], "raw_sigma_within_log.txt"), open = "wt"); sink(lf, split = TRUE)
cat("raw_sigma_within.R ", format(Sys.time()), "\n", R.version.string, "\n", sep = "")
for (f in a[1:2]) cat("input:", normalizePath(f), unname(tools::md5sum(f)), "\n")

s <- read.csv(a[1], stringsAsFactors = FALSE)
perm <- do.call(rbind, lapply(readLines(a[2]), function(l) {
  j <- fromJSON(l)
  p <- j$permutations
  data.frame(id = j$id, graph = j$graph, order = p$order, violations = p$chain_reference_violations,
             stringsAsFactors = FALSE)
}))
d <- merge(s, perm, by = c("id", "order"))
d$first <- substr(d$order, 1, 1)

per_text <- do.call(rbind, lapply(split(d, list(d$evaluator, d$id), drop = TRUE), function(x) {
  if (nrow(x) != 24) return(NULL)
  w <- x$sigma[x$order == "ABCD"]
  data.frame(evaluator = x$evaluator[1], id = x$id[1], graph = x$graph[1],
             written = w,
             excess = w - mean(x$sigma[x$order != "ABCD"]),
             slope = unname(coef(lm(sigma ~ violations, data = x))["violations"]),
             slope_fs = unname(coef(lm(sigma ~ violations + first, data = x))["violations"]),
             stringsAsFactors = FALSE)
}))
write.csv(per_text, file.path(a[3], "per_text_raw.csv"), row.names = FALSE)

rows <- list()
for (ev in unique(per_text$evaluator)) for (m in c("written", "excess", "slope", "slope_fs")) {
  x <- per_text[per_text$evaluator == ev, ]
  ch <- x[[m]][x$graph == "chain"]; em <- x[[m]][x$graph == "empty"]
  tt <- t.test(ch, em)
  rows[[length(rows) + 1]] <- data.frame(
    evaluator = ev, measure = m, n_chain = length(ch), n_empty = length(em),
    mean_chain = mean(ch), p_chain_vs0 = t.test(ch)$p.value,
    mean_empty = mean(em), p_empty_vs0 = t.test(em)$p.value,
    diff = mean(ch) - mean(em), ci_lo = tt$conf.int[1], ci_hi = tt$conf.int[2],
    p_welch = tt$p.value, stringsAsFactors = FALSE)
}
res <- do.call(rbind, rows)
write.csv(res, file.path(a[3], "raw_sigma_within.csv"), row.names = FALSE)
cat("\nsigma per token; diff = chain - empty; t-tests (one-sample against 0, Welch between groups)\n")
print(res, digits = 3, row.names = FALSE)
sink(); close(lf)
