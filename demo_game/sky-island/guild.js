import { assets, showScene } from "./assets.js";

export function openGuildHall() {
  showScene("guild");
  assets.load("guild");
}

export function bindOpenGuildHall(target) {
  target.addEventListener("guild:open", openGuildHall);

  function unbind() {
    target.removeEventListener("guild:open", openGuildHall);
  }

  return unbind;
}
