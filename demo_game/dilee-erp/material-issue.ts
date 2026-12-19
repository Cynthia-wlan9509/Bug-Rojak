// Raw material issue: the warehouse hands materials to a production order.
import { db } from "./db";
import { inventory } from "./inventory";

export async function issueMaterial(orderNo: string, materialId: string, quantity: number) {
  inventory.deduct(materialId, quantity);
  await inventory.assertAvailable(materialId, quantity);
  return db.materialIssue.create({ data: { orderNo, materialId, quantity } });
}

export async function returnMaterial(orderNo: string, materialId: string, quantity: number) {
  await inventory.add(materialId, quantity);
  return db.materialReturn.create({ data: { orderNo, materialId, quantity } });
}
