import assert from "node:assert/strict";
import { test } from "node:test";

import { StreamingWMA } from "../src/streaming.ts";
import { wma } from "../src/wma.ts";

const SERIES = [10, 13, 12, 15, 14, 18, 11, 20, 9, 16];

function assertAligned(a: Array<number | null>, b: Array<number | null>): void {
  assert.equal(a.length, b.length);
  for (let i = 0; i < a.length; i += 1) {
    if (a[i] === null || b[i] === null) assert.equal(a[i], b[i]);
    else assert.ok(Math.abs((a[i] as number) - (b[i] as number)) < 1e-12);
  }
}

for (const window of [1, 2, 3, 4, 5]) {
  test(`streaming matches batch (window=${window})`, () => {
    assertAligned(new StreamingWMA(window).updateMany(SERIES), wma(SERIES, window));
  });
}

test("window slides", () => {
  const stream = new StreamingWMA(3);
  stream.updateMany([10, 13, 12]);
  assert.ok(Math.abs((stream.update(15) as number) - 41 / 3) < 1e-12); // 10 evicted
});

test("ready flag and value", () => {
  const stream = new StreamingWMA(3);
  stream.update(10);
  assert.equal(stream.ready, false);
  assert.equal(stream.value, null);
  stream.update(13);
  stream.update(12);
  assert.equal(stream.ready, true);
  assert.ok(Math.abs((stream.value as number) - 12) < 1e-12);
});

test("checkpoint round-trips", () => {
  const stream = new StreamingWMA(3);
  stream.updateMany([10, 13, 12, 15]);
  const restored = StreamingWMA.fromStateDict(stream.stateDict());
  assert.ok(Math.abs((restored.update(14) as number) - (stream.update(14) as number)) < 1e-12);
});

test("reset clears state", () => {
  const stream = new StreamingWMA(2);
  stream.updateMany([1, 2, 3]);
  stream.reset();
  assert.equal(stream.count, 0);
  assert.equal(stream.value, null);
});
