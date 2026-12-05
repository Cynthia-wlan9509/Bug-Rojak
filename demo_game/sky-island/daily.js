const DAY = 24 * 60 * 60 * 1000;

const timer = {
  endsAt: 0,

  start(duration) {
    this.endsAt = Date.now() + duration;
  },
};

export function onLaunch() {
  timer.start(DAY);
}

export function remainingTime() {
  return Math.max(0, timer.endsAt - Date.now());
}
