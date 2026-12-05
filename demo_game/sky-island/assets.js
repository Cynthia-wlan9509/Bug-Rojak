const loaded = new Map();

export const assets = {
  async load(name) {
    const response = await fetch(`/scenes/${name}.json`);
    if (!response.ok) throw new Error(`Could not load ${name}`);
    const scene = await response.json();
    loaded.set(name, scene);
    return scene;
  },
};

export function showScene(name) {
  const screen = document.querySelector("#scene");
  screen.textContent = loaded.get(name)?.title ?? "";
}
