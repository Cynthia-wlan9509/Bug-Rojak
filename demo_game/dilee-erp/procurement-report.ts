// Procurement report: one Excel row per purchase arrival, grouped by arrival date.
import { db } from "./db";

export async function arrivalRows(month: string) {
  const arrivals = await db.purchaseArrival.findMany({ where: { month } });
  return arrivals.map((arrival) => ({
    date: arrival.arrivedAt.toISOString().slice(0, 10),
    supplier: arrival.supplierName,
    material: arrival.materialName,
    quantity: arrival.quantity,
  }));
}
