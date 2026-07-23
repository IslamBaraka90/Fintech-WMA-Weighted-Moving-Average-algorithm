/**
 * Canonical linearly weighted moving average kernels.
 *
 * A faithful, cross-language twin of the Python `fintech_wma.core` module and of
 * the reference algorithm published at The Fintech Builder (topic `D07-F01-A03`):
 *
 *  - `wma` — the canonical linear WMA (weights 1..window, newest-heavy), O(1) per step.
 *  - `weightedMovingAverage` — generalization to an arbitrary custom weight vector.
 *  - `linearWeights` — the `[1, 2, …, window]` weight vector.
 *
 * Inputs are never mutated; missing / non-finite values are rejected.
 */

export class WMAValidationError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "WMAValidationError";
  }
}

function requireFiniteState(...values: number[]): void {
  if (!values.every(Number.isFinite)) {
    throw new WMAValidationError("calculation exceeded the finite floating-point range.");
  }
}

function validatedValues(values: readonly number[], name = "values"): number[] {
  if (!Array.isArray(values)) {
    throw new WMAValidationError(`${name} must be an array.`);
  }
  return values.map((value, index) => {
    if (typeof value !== "number" || !Number.isFinite(value)) {
      throw new WMAValidationError(`${name}[${index}] must be a finite number.`);
    }
    return value;
  });
}

/** The canonical linear weight vector `[1, 2, …, window]`. */
export function linearWeights(window: number): number[] {
  if (!Number.isSafeInteger(window) || window < 1) {
    throw new WMAValidationError("window must be a positive integer.");
  }
  return Array.from({ length: window }, (_, index) => index + 1);
}

/** Trailing full-window linear WMA with `null` warm-up values. */
export function wma(values: readonly number[], window: number): Array<number | null> {
  if (!Number.isSafeInteger(window) || window < 1) {
    throw new WMAValidationError("window must be a positive integer.");
  }
  const numbers = validatedValues(values);

  const output: Array<number | null> = Array(Math.min(window - 1, numbers.length)).fill(null);
  if (numbers.length < window) return output;

  const denominator = (window * (window + 1)) / 2;
  let windowSum = 0;
  let weightedSum = 0;
  for (let index = 0; index < window; index += 1) {
    windowSum += numbers[index];
    weightedSum += (index + 1) * numbers[index];
  }
  requireFiniteState(windowSum, weightedSum);
  output.push(weightedSum / denominator);

  for (let index = window; index < numbers.length; index += 1) {
    const incoming = numbers[index];
    const outgoing = numbers[index - window];
    weightedSum = weightedSum - windowSum + window * incoming;
    windowSum = windowSum + incoming - outgoing;
    requireFiniteState(windowSum, weightedSum);
    output.push(weightedSum / denominator);
  }
  return output;
}

/**
 * Trailing WMA using an arbitrary custom weight vector.
 *
 * Weights are applied oldest-to-newest within each trailing window of length
 * `weights.length` and normalized by their sum. Generalizes both the equal-weight
 * SMA (`weights = [1, …]`) and the canonical linear WMA (`weights = linearWeights(n)`).
 */
export function weightedMovingAverage(
  values: readonly number[],
  weights: readonly number[],
): Array<number | null> {
  const weightList = validatedValues(weights, "weights");
  if (weightList.length === 0) {
    throw new WMAValidationError("weights must be a non-empty array.");
  }
  const weightTotal = weightList.reduce((total, weight) => total + weight, 0);
  if (weightTotal === 0) {
    throw new WMAValidationError("weights must not sum to zero.");
  }
  const numbers = validatedValues(values);

  const window = weightList.length;
  const output: Array<number | null> = Array(Math.min(window - 1, numbers.length)).fill(null);
  for (let end = window; end <= numbers.length; end += 1) {
    let weighted = 0;
    for (let offset = 0; offset < window; offset += 1) {
      weighted += weightList[offset] * numbers[end - window + offset];
    }
    requireFiniteState(weighted);
    output.push(weighted / weightTotal);
  }
  return output;
}
