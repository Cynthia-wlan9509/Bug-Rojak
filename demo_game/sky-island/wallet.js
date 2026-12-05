import { grantGems } from "./shop.js";

export async function onPaid(order) {
  try {
    await grantGems(order);
    return true;
  } catch {
    // no retry or refund
    console.error("PAY-302");
    return false;
  }
}

export function bindWallet(target) {
  target.addEventListener("order:paid", (event) => onPaid(event.detail));
}
