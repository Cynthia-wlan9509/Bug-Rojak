import { assets, showScene } from "./assets.js";

export function afterLogo() {
  showScene("home");
  assets.load("home");
}

export function bindAfterLogo(target) {
  target.addEventListener("logo:finished", afterLogo);

  function unbind() {
    target.removeEventListener("logo:finished", afterLogo);
  }

  return unbind;
}
