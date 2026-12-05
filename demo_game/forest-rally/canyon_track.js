const track = {
  name: "canyon",
  terrain: "rock",
  laps: 3,
};

export function loadCanyon(addBridge) {
  addBridge("canyon", { mesh: "wood_bridge" });
  return {
    ...track,
    start: startPosition(),
  };
}

function startPosition() {
  return { x: 0, y: 0, z: 0 };
}
