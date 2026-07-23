/**
 * Quickstart: linear WMA, streaming WMA, and custom weights.
 *
 * Run:  node --experimental-strip-types examples/quickstart.ts
 */

import { StreamingWMA } from "../src/streaming.ts";
import { linearWeights, weightedMovingAverage, wma } from "../src/wma.ts";

const prices = [10, 13, 12, 15, 14, 18];

// 1) Canonical linear WMA (weights 1..window, newest-heavy).
console.log("linear wma(window=3):", wma(prices, 3));
console.log("weights            :", linearWeights(3));

// 2) The same numbers, one tick at a time (for live feeds).
const stream = new StreamingWMA(3);
console.log(
  "streaming          :",
  prices.map((price) => stream.update(price)),
);

// 3) Generalize to any custom weight vector (oldest -> newest, auto-normalized).
console.log("custom [1,1,5]     :", weightedMovingAverage(prices, [1, 1, 5]));
