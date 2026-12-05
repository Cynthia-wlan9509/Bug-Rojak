const track = {
  name: "desert",
  terrain: "sand",
  laps: 3,
};

export function loadDesert(addBridge) {
  addBridge("desert", { mesh: "stone_bridge", collider: "box" });
  return {
    ...track,
    start: startPosition(),
  };
}

function startPosition() {
  return { x: 0, y: 0, z: 0 };
}
