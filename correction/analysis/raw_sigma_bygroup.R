#!/usr/bin/env Rscript
# =============================================================================
# raw_sigma_bygroup.R
#
# The plain comparison: sigma of each text as written (order ABCD; nothing is
# rearranged), causal (chain) against non-causal (empty), in sigma units.
# Overall and within each subgroup (the corpus a text came from, or its
# generator). Welch t-test on the means; per group, a one-sample t-test of
# sigma = 0.
#
# usage: Rscript raw_sigma_bygroup.R sigma.csv corpus.jsonl outdir [by]
#   by = "generator" (a field of corpus.jsonl) or "prefix" (the part of the id
#        before the first "_", e.g. the corpus name); default "prefix"
# output: outdir/raw_sigma_bygroup.csv, outdir/raw_sigma_bygroup_log.txt
# =============================================================================
suppressPackageStartupMessages(library(jsonlite))
a <- commandArgs(trailingOnly = TRUE)
if (length(a) < 3) { cat("usage: Rscript raw_sigma_bygroup.R sigma.csv corpus.jsonl outdir [by]\n"); quit(status = 1) }
by <- if (length(a) >= 4) a[4] else "prefix"
dir.create(a[3], showWarnings = FALSE, recursive = TRUE)
lf <- file(file.path(a[3], "raw_sigma_bygroup_log.txt"), open = "wt"); sink(lf, split = TRUE)
cat("raw_sigma_bygroup.R ", format(Sys.time()), "  by = ", by, "\n", R.version.string, "\n", sep = "")
for (f in a[1:2]) cat("input:", normalizePath(f), unname(tools::md5sum(f)), "\n")
s <- read.csv(a[1], stringsAsFactors = FALSE)
meta <- do.call(rbind, lapply(readLines(a[2]), function(l) {
  j <- fromJSON(l)
  data.frame(id = j$id, graph = j$graph,
             sub = if (by == "generator") j$generator else sub("_.*$", "", j$id),
             stringsAsFactors = FALSE) }))
w <- merge(s[s$order == "ABCD", ], meta, by = "id")
one <- function(x, label) {
  ch <- x$sigma[x$graph == "chain"]; em <- x$sigma[x$graph == "empty"]
  tt <- t.test(ch, em)
  data.frame(evaluator = x$evaluator[1], subgroup = label,
             n_causal = length(ch), mean_causal = mean(ch), p_causal_vs0 = t.test(ch)$p.value,
             n_noncausal = length(em), mean_noncausal = mean(em), p_noncausal_vs0 = t.test(em)$p.value,
             diff = mean(ch) - mean(em), ci_lo = tt$conf.int[1], ci_hi = tt$conf.int[2],
             p_welch = tt$p.value, stringsAsFactors = FALSE)
}
rows <- list()
for (ev in unique(w$evaluator)) {
  x <- w[w$evaluator == ev, ]
  rows[[length(rows) + 1]] <- one(x, "all")
  for (g in sort(unique(x$sub))) rows[[length(rows) + 1]] <- one(x[x$sub == g, ], g)
}
res <- do.call(rbind, rows)
write.csv(res, file.path(a[3], "raw_sigma_bygroup.csv"), row.names = FALSE)
cat("\nwritten text only (no rearrangement); sigma per token; diff = causal - non-causal\n")
print(res, digits = 3, row.names = FALSE)
sink(); close(lf)
