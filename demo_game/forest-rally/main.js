import { loadCanyon } from "./canyon_track.js";
import { loadDesert } from "./desert_track.js";

const tracks = {
  canyon: loadCanyon,
  desert: loadDesert,
};

export function loadTrack(name, addBridge) {
  const load = tracks[name];
  if (!Object.hasOwn(tracks, name)) {
    throw new Error(`Unknown track: ${name}`);
  }
  return load(addBridge);
}
