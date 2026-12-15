analyse <- function(path) {
  d <- read.csv(path, stringsAsFactors = FALSE, na.strings = c("", "NA"))
  d <- d[complete.cases(d$pre, d$post), ]
  r <- t.test(d$post, d$pre, paired = TRUE)
  list(mean_difference = mean(d$post - d$pre), t = unname(r$statistic), p = r$p.value, n_pairs = nrow(d))
}
