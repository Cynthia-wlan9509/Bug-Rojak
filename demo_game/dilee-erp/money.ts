// Money as integer units of 1e-4 (DECIMAL(18,4)), never as floating point (finance/money.ts in Dilee ERP).
const DECIMAL = /^(-?)(\d+)(?:\.(\d{1,4}))?$/;

export function toUnits(text: string): bigint {
  const match = DECIMAL.exec((text ?? "").trim());
  if (!match) throw new Error(`INVALID_AMOUNT:${text}`);
  const [, sign, whole, fraction = ""] = match;
  const units = BigInt(`${whole}${fraction.padEnd(4, "0")}`);
  return sign === "-" ? -units : units;
}

export function formatUnits(units: bigint): string {
  const sign = units < 0n ? "-" : "";
  const absolute = units < 0n ? -units : units;
  const fraction = (absolute % 10000n).toString().padStart(4, "0").replace(/0+$/, "");
  return fraction ? `${sign}${absolute / 10000n}.${fraction}` : `${sign}${absolute / 10000n}`;
}

export function convertUnits(amount: string, rate: string): string {
  const product = toUnits(amount) * toUnits(rate);
  return formatUnits((product + 5000n) / 10000n);
}
