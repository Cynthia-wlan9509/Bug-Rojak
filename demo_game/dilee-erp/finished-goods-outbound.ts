// Finished goods outbound: ship products to the customer against a delivery note.
import { db } from "./db";
import { inventory } from "./inventory";

export async function shipOutbound(noteNo: string, productId: string, quantity: number) {
  inventory.deduct(productId, quantity);
  await inventory.assertAvailable(productId, quantity);
  return db.outboundNote.update({ where: { noteNo }, data: { status: "shipped", quantity } });
}
