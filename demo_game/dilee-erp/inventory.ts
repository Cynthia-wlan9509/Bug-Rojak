// Inventory facts: every stock movement is one signed quantity row (platform/inventory in Dilee ERP).
import { db } from "./db";

export async function balance(itemId: string): Promise<number> {
  const facts = await db.inventoryFact.findMany({ where: { itemId } });
  return facts.reduce((sum, fact) => sum + fact.quantityDelta, 0);
}

export async function assertAvailable(itemId: string, quantity: number): Promise<void> {
  const onHand = await balance(itemId);
  if (onHand < quantity) {
    throw new Error(`INSUFFICIENT_STOCK:${itemId}:${onHand}<${quantity}`);
  }
}

export function deduct(itemId: string, quantity: number) {
  return db.inventoryFact.create({ data: { itemId, quantityDelta: -quantity } });
}

export function add(itemId: string, quantity: number) {
  return db.inventoryFact.create({ data: { itemId, quantityDelta: quantity } });
}

export const inventory = { balance, assertAvailable, deduct, add };
