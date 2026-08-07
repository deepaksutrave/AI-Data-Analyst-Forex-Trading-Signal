# ForexGPT R prototype
# Purpose: replicate core signal analytics for the assignment's R deliverable.

suppressPackageStartupMessages({
  if (requireNamespace("readr", quietly = TRUE)) library(readr)
  if (requireNamespace("dplyr", quietly = TRUE)) library(dplyr)
})

`%||%` <- function(x, y) if (is.null(x)) y else x
script_path <- tryCatch(sys.frame(1)$ofile, error = function(e) NULL) %||% "."
project_root <- normalizePath(file.path(dirname(script_path), ".."), mustWork = FALSE)
raw_dir <- file.path(project_root, "data", "raw")
processed_dir <- file.path(project_root, "data", "processed")
dir.create(processed_dir, showWarnings = FALSE, recursive = TRUE)

read_csv_safe <- function(path) {
  if (requireNamespace("readr", quietly = TRUE)) {
    readr::read_csv(path, show_col_types = FALSE)
  } else {
    read.csv(path, stringsAsFactors = FALSE)
  }
}

sma <- function(x, n) {
  stats::filter(x, rep(1 / n, n), sides = 1)
}

ema <- function(x, n) {
  alpha <- 2 / (n + 1)
  out <- rep(NA_real_, length(x))
  out[n] <- mean(x[1:n], na.rm = TRUE)
  for (i in (n + 1):length(x)) {
    out[i] <- alpha * x[i] + (1 - alpha) * out[i - 1]
  }
  out
}

rsi <- function(close, n = 14) {
  delta <- c(NA, diff(close))
  gains <- pmax(delta, 0, na.rm = FALSE)
  losses <- abs(pmin(delta, 0, na.rm = FALSE))
  avg_gain <- ema(replace(gains, is.na(gains), 0), n)
  avg_loss <- ema(replace(losses, is.na(losses), 0), n)
  rs <- avg_gain / ifelse(avg_loss == 0, NA, avg_loss)
  100 - (100 / (1 + rs))
}

price <- read_csv_safe(file.path(raw_dir, "forex_price_data.csv"))
price$DateTime <- as.POSIXct(price$DateTime, tz = "UTC")
price <- price[order(price$PairName, price$DateTime), ]

price$SMA_20 <- sma(price$Close, 20)
price$EMA_20 <- ema(price$Close, 20)
price$RSI_14 <- rsi(price$Close, 14)
price$Return_1 <- c(NA, diff(price$Close) / head(price$Close, -1))
price$SignalType <- ifelse(
  price$Close > price$EMA_20 & price$RSI_14 < 70,
  "BUY",
  ifelse(price$Close < price$EMA_20 & price$RSI_14 > 30, "SELL", "HOLD")
)
price$Direction <- ifelse(price$SignalType == "BUY", 1, ifelse(price$SignalType == "SELL", -1, 0))
lagged_direction <- c(0, head(price$Direction, -1))
price$StrategyReturn <- lagged_direction * replace(price$Return_1, is.na(price$Return_1), 0)
price$Equity <- 100000 * cumprod(1 + replace(price$StrategyReturn, is.na(price$StrategyReturn), 0))

write.csv(price, file.path(processed_dir, "r_signal_output.csv"), row.names = FALSE)

cat("R prototype complete\n")
cat("Rows:", nrow(price), "\n")
cat("Final equity:", tail(price$Equity, 1), "\n")
