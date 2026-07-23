/**
 * Yahoo Finance use-cases (network-optional).
 *
 * `parseYahooCsv` / `loadCloseSeries` read a Yahoo-schema OHLCV table and return
 * adjusted-close numbers — no network, so tests stay deterministic.
 * `fetchCloseSeries` performs a live download via the optional `yahoo-finance2`
 * package, imported dynamically so this module works without it installed.
 *
 * The committed fixtures are synthetic and merely mimic the Yahoo column schema.
 */

import { readFileSync } from "node:fs";

import { StreamingWMA } from "./streaming.ts";
import { wma } from "./wma.ts";

const ADJ_CLOSE = "Adj Close";
const CLOSE = "Close";

export interface OhlcvRow {
  [column: string]: string;
}

/** Parse Yahoo-schema CSV text into an array of row objects. */
export function parseYahooCsv(text: string): OhlcvRow[] {
  const lines = text.trim().split(/\r?\n/);
  if (lines.length < 2) return [];
  const header = lines[0].split(",");
  return lines.slice(1).map((line) => {
    const cells = line.split(",");
    const row: OhlcvRow = {};
    header.forEach((name, index) => {
      row[name] = cells[index];
    });
    return row;
  });
}

/** Return closing prices from a Yahoo-schema CSV file path (offline). */
export function loadCloseSeries(csvPath: string, column?: string): number[] {
  const rows = parseYahooCsv(readFileSync(csvPath, "utf8"));
  if (rows.length === 0) return [];
  const chosen = column ?? (ADJ_CLOSE in rows[0] ? ADJ_CLOSE : CLOSE);
  return rows.map((row) => Number(row[chosen]));
}

/** Load a close series and return its window-`window` linear WMA (optionally streaming). */
export function wmaOverYahoo(
  csvPath: string,
  window: number,
  options: { column?: string; streaming?: boolean } = {},
): Array<number | null> {
  const closes = loadCloseSeries(csvPath, options.column);
  if (options.streaming) return new StreamingWMA(window).updateMany(closes);
  return wma(closes, window);
}

/**
 * Download a live close series from Yahoo Finance.
 *
 * Uses a dynamic import of the optional `yahoo-finance2` dependency so the
 * package installs and its unit tests run without it. Prefer `loadCloseSeries`
 * in tests; reserve this for live demos.
 */
export async function fetchCloseSeries(
  symbol: string,
  options: { period1?: string; interval?: "1d" | "1wk" | "1mo" } = {},
): Promise<number[]> {
  const specifier = "yahoo-finance2";
  let yahooFinance: {
    historical: (
      symbol: string,
      query: { period1: string; interval: string },
    ) => Promise<Array<{ adjClose?: number | null; close: number }>>;
  };
  try {
    const mod = (await import(specifier)) as { default: typeof yahooFinance };
    yahooFinance = mod.default;
  } catch {
    throw new Error(
      "fetchCloseSeries requires the optional 'yahoo-finance2' dependency. " +
        "Install it with: npm install yahoo-finance2",
    );
  }
  const result = await yahooFinance.historical(symbol, {
    period1: options.period1 ?? "2024-01-01",
    interval: options.interval ?? "1d",
  });
  return result
    .map((bar) => bar.adjClose ?? bar.close)
    .filter((value): value is number => Number.isFinite(value));
}
