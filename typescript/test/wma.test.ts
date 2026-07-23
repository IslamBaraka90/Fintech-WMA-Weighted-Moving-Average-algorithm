import assert from "node:assert/strict";
import { test } from "node:test";

import { WMAValidationError, linearWeights, weightedMovingAverage, wma } from "../src/wma.ts";

const WORKED = [10, 13, 12, 15, 14, 18];
// Same acceptance values as the source article and the Python suite.
const EXPECTED = [null, null, 12, 41 / 3, 14, 97 / 6];

test("worked example is exact", () => {
  const out = wma(WORKED, 3);
  assert.equal(out[0], null);
  assert.equal(out[1], null);
  for (let i = 2; i < out.length; i += 1) {
    assert.ok(Math.abs((out[i] as number) - (EXPECTED[i] as number)) < 1e-12);
  }
});

test("linearWeights", () => {
  assert.deepEqual(linearWeights(4), [1, 2, 3, 4]);
});

test("window one is the identity", () => {
  assert.deepEqual(wma([5, 7, 9], 1), [5, 7, 9]);
});

test("rejects bad window", () => {
  for (const bad of [0, -1, 2.5, Number.NaN]) {
    assert.throws(() => wma([1, 2, 3], bad), WMAValidationError);
  }
});

test("rejects non-finite values", () => {
  assert.throws(() => wma([1, 2, Number.NaN, 4], 2), WMAValidationError);
});

test("short series is all null", () => {
  assert.deepEqual(wma([1, 2], 3), [null, null]);
});

test("does not mutate input", () => {
  const values = [1, 2, 3, 4];
  const snapshot = [...values];
  wma(values, 2);
  assert.deepEqual(values, snapshot);
});

test("newest-heavy bias vs equal-weight center", () => {
  const values = [10, 20, 30];
  const out = wma(values, 3);
  assert.ok(Math.abs((out[2] as number) - (10 + 40 + 90) / 6) < 1e-12); // 23.333…
  assert.ok((out[2] as number) > (10 + 20 + 30) / 3);
});

test("generalization recovers the linear WMA", () => {
  assert.deepEqual(weightedMovingAverage(WORKED, linearWeights(3)), wma(WORKED, 3));
});

test("generalization with custom weights", () => {
  const out = weightedMovingAverage([2, 4, 6], [1, 0, 3]);
  assert.equal(out[2], (2 * 1 + 4 * 0 + 6 * 3) / 4);
});

test("generalization rejects empty and zero-sum weights", () => {
  assert.throws(() => weightedMovingAverage([1, 2, 3], []), WMAValidationError);
  assert.throws(() => weightedMovingAverage([1, 2, 3], [1, -1]), WMAValidationError);
});
