analyse <- function(path) {
  d <- read.csv(path, stringsAsFactors = FALSE)
  e <- tolower(trimws(d$eligible)) == "yes"
  p <- tolower(trimws(d$participated)) == "yes"
  n_e <- sum(e); n_p <- sum(e & p)
  list(rate = if (n_e > 0) n_p / n_e else NaN, n_eligible = n_e, n_participated = n_p)
}
