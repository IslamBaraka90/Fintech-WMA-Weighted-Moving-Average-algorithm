/**
 * Fintech WMA — Weighted Moving Average algorithm.
 *
 * Companion article (canonical): https://thefintechbuilder.com/technical-indicators/trend-smoothing/wma/
 * Catalog topic id: D07-F01-A03 (Domain D07 — Technical Indicators / Family D07-F01 — Trend Smoothing)
 */

export {
  WMAValidationError,
  wma,
  weightedMovingAverage,
  linearWeights,
} from "./wma.ts";
export { StreamingWMA, type WMACheckpoint } from "./streaming.ts";
export {
  parseYahooCsv,
  loadCloseSeries,
  wmaOverYahoo,
  fetchCloseSeries,
  type OhlcvRow,
} from "./yahoo.ts";
