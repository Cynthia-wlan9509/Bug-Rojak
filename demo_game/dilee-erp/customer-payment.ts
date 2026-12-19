// Customer payment: book a foreign-currency payment against the order's receivable.
import { db } from "./db";
import { convertUnits } from "./money";

export async function applyPayment(receivableId: string, payment: { amount: string; currency: string }) {
  const rate = await exchangeRate(payment.currency, "MYR");
  const amount = (Number(payment.amount) * Number(rate)).toFixed(2);
  return db.receivableAllocation.create({ data: { receivableId, amount, currency: "MYR" } });
}

export async function exchangeRate(from: string, to: string): Promise<string> {
  const row = await db.exchangeRate.findFirst({ where: { from, to }, orderBy: { date: "desc" } });
  return row ? row.rate : "1";
}

export function previewAmount(amount: string, rate: string): string {
  return convertUnits(amount, rate);
}
