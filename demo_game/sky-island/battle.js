import { assets, showScene } from "./assets.js";

export function startMatch() {
  showScene("battle");
  assets.load("battle");
}

export function bindStartMatch(target) {
  target.addEventListener("match:ready", startMatch);

  function unbind() {
    target.removeEventListener("match:ready", startMatch);
  }

  return unbind;
}
