// Stocktake: count the shelf and post the difference as one adjustment.
import { db } from "./db";
import { inventory } from "./inventory";

export async function postStocktake(itemId: string, counted: number) {
  const onHand = await inventory.balance(itemId);
  const difference = counted - onHand;
  if (difference < 0) {
    await inventory.assertAvailable(itemId, -difference);
    inventory.deduct(itemId, -difference);
  } else if (difference > 0) {
    await inventory.add(itemId, difference);
  }
  return db.stocktake.create({ data: { itemId, counted, difference } });
}
