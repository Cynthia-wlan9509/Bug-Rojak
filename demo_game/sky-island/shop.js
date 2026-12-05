import { assets, showScene } from "./assets.js";

export async function openShop() {
  await assets.load("shop");
  showScene("shop");
}

export function bindOpenShop(target) {
  target.addEventListener("shop:open", openShop);

  function unbind() {
    target.removeEventListener("shop:open", openShop);
  }

  return unbind;
}

export async function grantGems(order) {
  const response = await fetch("/wallet/grants", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(order),
  });
  if (!response.ok) throw new Error("Gem grant failed");
}
