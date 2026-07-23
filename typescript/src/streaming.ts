/**
 * Stateful, streaming linearly weighted moving average.
 *
 * `./wma`'s `wma` recomputes a whole series at once. Live systems need an object
 * holding a bounded window that accepts one observation at a time and yields the
 * identical numbers as the batch kernel. `StreamingWMA` keeps an O(window) ring
 * buffer plus the two running sums the canonical rolling update needs, with
 * checkpoint/restore.
 */

import { WMAValidationError } from "./wma.ts";

export interface WMACheckpoint {
  window: number;
  buffer: number[];
  count: number;
}

export class StreamingWMA {
  readonly window: number;
  private readonly _denominator: number;
  private _buffer: number[] = [];
  private _windowSum = 0;
  private _weightedSum = 0;
  private _count = 0;

  constructor(window: number) {
    if (!Number.isSafeInteger(window) || window < 1) {
      throw new WMAValidationError("window must be a positive integer.");
    }
    this.window = window;
    this._denominator = (window * (window + 1)) / 2;
  }

  /** Total accepted observations since construction or reset. */
  get count(): number {
    return this._count;
  }

  /** `true` once `window` observations have been accepted. */
  get ready(): boolean {
    return this._buffer.length === this.window;
  }

  /** Current WMA, or `null` until the window is full. */
  get value(): number | null {
    return this.ready ? this._weightedSum / this._denominator : null;
  }

  /** Accept one observation and return the trailing WMA (or `null`). */
  update(value: number): number | null {
    if (typeof value !== "number" || !Number.isFinite(value)) {
      throw new WMAValidationError(`value[${this._count}] must be a finite number.`);
    }
    this._count += 1;

    if (this._buffer.length < this.window) {
      // Warm-up: append and grow the two sums directly.
      this._buffer.push(value);
      this._windowSum += value;
      this._weightedSum += this._buffer.length * value;
    } else {
      // Full window: apply the canonical O(1) rolling update, then evict.
      const outgoing = this._buffer[0];
      this._weightedSum = this._weightedSum - this._windowSum + this.window * value;
      this._windowSum = this._windowSum + value - outgoing;
      this._buffer.shift();
      this._buffer.push(value);
    }
    if (!Number.isFinite(this._windowSum) || !Number.isFinite(this._weightedSum)) {
      throw new WMAValidationError("calculation exceeded the finite floating-point range.");
    }
    return this.value;
  }

  /** Feed an array of observations, returning the per-step outputs. */
  updateMany(values: readonly number[]): Array<number | null> {
    if (!Array.isArray(values)) {
      throw new WMAValidationError("values must be an array.");
    }
    return values.map((value) => this.update(value));
  }

  /** Clear all state back to a fresh warm-up. */
  reset(): void {
    this._buffer = [];
    this._windowSum = 0;
    this._weightedSum = 0;
    this._count = 0;
  }

  /** Return a JSON-serializable checkpoint of full-precision state. */
  stateDict(): WMACheckpoint {
    return { window: this.window, buffer: [...this._buffer], count: this._count };
  }

  /** Rebuild a stream from a `stateDict()` checkpoint. */
  static fromStateDict(checkpoint: WMACheckpoint): StreamingWMA {
    const instance = new StreamingWMA(checkpoint.window);
    instance._buffer = [...checkpoint.buffer];
    instance._windowSum = instance._buffer.reduce((total, value) => total + value, 0);
    instance._weightedSum = instance._buffer.reduce(
      (total, value, index) => total + (index + 1) * value,
      0,
    );
    instance._count = checkpoint.count;
    return instance;
  }
}
