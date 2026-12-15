analyse <- function(path) {
  d <- read.csv(path, stringsAsFactors = FALSE, na.strings = c("", "NA"))
  s <- d$score[!is.na(d$score)]
  n <- length(s)
  list(mean = if (n > 0) sum(s) / n else NaN, n = n)
}
