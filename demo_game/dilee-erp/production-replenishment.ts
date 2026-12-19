// Production replenishment: top up materials when a production order runs short.
import { db } from "./db";
import { inventory } from "./inventory";

export async function replenish(orderNo: string, materialId: string, shortage: number) {
  inventory.deduct(materialId, shortage);
  await inventory.assertAvailable(materialId, shortage);
  return db.replenishment.create({ data: { orderNo, materialId, quantity: shortage } });
}
