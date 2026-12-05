import { assets, showScene } from "./assets.js";

export async function openMailbox() {
  await assets.load("mailbox");
  showScene("mailbox");
}

export function bindOpenMailbox(target) {
  target.addEventListener("mailbox:open", openMailbox);

  function unbind() {
    target.removeEventListener("mailbox:open", openMailbox);
  }

  return unbind;
}
