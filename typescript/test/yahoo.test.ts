import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";
import { test } from "node:test";

import { StreamingWMA } from "../src/streaming.ts";
import { wma } from "../src/wma.ts";
import { loadCloseSeries, wmaOverYahoo } from "../src/yahoo.ts";

const FIXTURE = fileURLToPath(new URL("./fixtures/synthetic_yahoo_ohlcv.csv", import.meta.url));

test("loadCloseSeries prefers adjusted close", () => {
  const closes = loadCloseSeries(FIXTURE);
  assert.equal(closes.length, 20);
  assert.ok(Math.abs(closes[0] - 100.8) < 1e-9);
});

test("wmaOverYahoo matches a manual pipeline", () => {
  const closes = loadCloseSeries(FIXTURE);
  assert.deepEqual(wmaOverYahoo(FIXTURE, 5), wma(closes, 5));
});

test("streaming and batch agree on market data", () => {
  const closes = loadCloseSeries(FIXTURE);
  const streamed = new StreamingWMA(10).updateMany(closes);
  const batch = wma(closes, 10);
  for (let i = 0; i < closes.length; i += 1) {
    if (streamed[i] === null || batch[i] === null) assert.equal(streamed[i], batch[i]);
    else assert.ok(Math.abs((streamed[i] as number) - (batch[i] as number)) < 1e-12);
  }
});

test("warm-up length equals window minus one", () => {
  const window = 8;
  const out = wmaOverYahoo(FIXTURE, window);
  for (let i = 0; i < window - 1; i += 1) assert.equal(out[i], null);
  assert.notEqual(out[window - 1], null);
});
