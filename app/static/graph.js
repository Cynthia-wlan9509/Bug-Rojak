// Feature map graph: files are dots, references are lines.
window.brGraph = (canvas, info, entries, hits, open, text) => {
  const colors = ["#3b82f6", "#22c55e", "#f59e0b", "#ec4899", "#8b5cf6", "#14b8a6", "#ef4444", "#0ea5e9"];
  const hitColors = {P0: "#e11d48", P1: "#f97316", P2: "#eab308", P3: "#64748b"};
  const LIMIT = 300;

  const degree = {};
  const incoming = {};
  entries.forEach(entry => entry.links.forEach(target => {
    degree[entry.file] = (degree[entry.file] || 0) + 1;
    degree[target] = (degree[target] || 0) + 1;
    incoming[target] = (incoming[target] || 0) + 1;
  }));
  const kept = entries.length <= LIMIT ? entries : [...entries]
    .sort((a, b) => (hits[b.file] ? 1e6 : 0) + (degree[b.file] || 0) - (hits[a.file] ? 1e6 : 0) - (degree[a.file] || 0))
    .slice(0, LIMIT);
  const folders = [...new Set(kept.map(entry => entry.file.includes("/") ? entry.file.split("/")[0] : ""))].sort();
  const nodes = kept.map((entry, index) => {
    const angle = index * 2.399963, radius = 14 * Math.sqrt(index + 1);
    const folder = entry.file.includes("/") ? entry.file.split("/")[0] : "";
    return {
      entry, name: entry.file.split("/").pop(), hit: (hits[entry.file] || [])[0],
      x: Math.cos(angle) * radius, y: Math.sin(angle) * radius, vx: 0, vy: 0,
      r: Math.min(22, 8 + 2.6 * Math.sqrt(degree[entry.file] || 0)),
      color: folder ? colors[folders.indexOf(folder) % colors.length] : "#6366f1",
      near: new Set(),
    };
  });
  const byFile = Object.fromEntries(nodes.map(node => [node.entry.file, node]));
  const links = [];
  nodes.forEach(node => node.entry.links.forEach(target => {
    const other = byFile[target];
    if (other && other !== node) {
      links.push([node, other]);
      node.near.add(other);
      other.near.add(node);
    }
  }));

  const settle = rounds => {
    for (let round = 0; round < rounds; round++) {
      const heat = Math.max(0.02, 1 - round / rounds);
      for (let i = 0; i < nodes.length; i++) {
        const a = nodes[i];
        for (let j = i + 1; j < nodes.length; j++) {
          const b = nodes[j];
          let dx = a.x - b.x, dy = a.y - b.y;
          const gap = dx * dx + dy * dy || 0.01, push = 3200 / gap;
          dx *= push; dy *= push;
          a.vx += dx; a.vy += dy; b.vx -= dx; b.vy -= dy;
        }
        const home = a.near.size ? 0.02 : 0.09;
        a.vx -= a.x * home;
        a.vy -= a.y * home;
      }
      links.forEach(([a, b]) => {
        const dx = b.x - a.x, dy = b.y - a.y, gap = Math.hypot(dx, dy) || 0.01;
        const pull = (gap - 105) * 0.014 / gap;
        a.vx += dx * pull; a.vy += dy * pull; b.vx -= dx * pull; b.vy -= dy * pull;
      });
      nodes.forEach(node => {
        if (node === held) { node.vx = node.vy = 0; return; }
        const speed = Math.hypot(node.vx, node.vy) || 0.01, cap = 30 * heat;
        node.x += node.vx * Math.min(1, cap / speed);
        node.y += node.vy * Math.min(1, cap / speed);
        node.vx *= 0.55; node.vy *= 0.55;
      });
    }
  };

  let held = null, hover = null, picked = null, pan = null, moved = false;
  let scale = 1, left = 0, top = 0, width = 0, height = 0, grow = 0.35, frame = 0, midX = 0, midY = 0;
  settle(Math.max(120, Math.min(320, 40000 / Math.max(1, nodes.length))));

  const fit = () => {
    if (!nodes.length || !width) return;
    const xs = nodes.map(node => node.x), ys = nodes.map(node => node.y);
    const minX = Math.min(...xs) - 60, maxX = Math.max(...xs) + 60;
    const minY = Math.min(...ys) - 40, maxY = Math.max(...ys) + 50;
    scale = Math.min(2.4, width / (maxX - minX), height / (maxY - minY));
    midX = (minX + maxX) / 2;
    midY = (minY + maxY) / 2;
    left = width / 2 - (minX + maxX) / 2 * scale;
    top = height / 2 - (minY + maxY) / 2 * scale;
  };

  const draw = () => {
    const ratio = window.devicePixelRatio || 1;
    const context = canvas.getContext("2d");
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    context.clearRect(0, 0, width, height);
    const focus = hover || picked;
    const at = node => [left + (midX + (node.x - midX) * grow) * scale, top + (midY + (node.y - midY) * grow) * scale];
    links.forEach(([a, b]) => {
      const lit = focus && (a === focus || b === focus);
      const [ax, ay] = at(a), [bx, by] = at(b);
      context.beginPath();
      context.moveTo(ax, ay);
      context.lineTo(bx, by);
      context.strokeStyle = lit ? "rgba(22,93,255,.75)" : focus ? "rgba(100,116,139,.10)" : "rgba(100,116,139,.32)";
      context.lineWidth = lit ? 1.6 : 1;
      context.stroke();
    });
    const labelAll = nodes.length <= 45 || scale > 1.5;
    nodes.forEach(node => {
      const [x, y] = at(node);
      const lit = !focus || node === focus || focus.near.has(node);
      const size = Math.max(3.5, node.r * Math.min(1.2, Math.max(0.6, scale)));
      context.globalAlpha = lit ? 1 : 0.22;
      if (node.hit) {
        context.beginPath();
        context.arc(x, y, size + 7, 0, Math.PI * 2);
        context.fillStyle = hitColors[node.hit.pri] || hitColors.P3;
        context.globalAlpha = lit ? 0.22 : 0.08;
        context.fill();
        context.globalAlpha = lit ? 1 : 0.22;
      }
      context.beginPath();
      context.arc(x, y, size, 0, Math.PI * 2);
      context.fillStyle = node.hit ? hitColors[node.hit.pri] || hitColors.P3 : node.color;
      context.fill();
      context.lineWidth = 1.5;
      context.strokeStyle = "#fff";
      context.stroke();
      if (node.hit || (lit && (labelAll || focus))) {
        const label = node.hit ? `${node.name} · ${node.hit.pri} ${node.hit.id}` : node.name;
        context.font = `${node.hit || node === focus ? 600 : 500} 12.5px Consolas, monospace`;
        context.textAlign = "center";
        context.lineWidth = 3;
        context.strokeStyle = "rgba(255,255,255,.9)";
        context.strokeText(label, x, y + size + 15);
        context.fillStyle = node.hit ? hitColors[node.hit.pri] || hitColors.P3 : "#334155";
        context.fillText(label, x, y + size + 15);
      }
    });
    context.globalAlpha = 1;
  };

  const describe = () => {
    const node = hover || picked;
    if (!node) {
      info.textContent = text.hint + (entries.length > kept.length ? " " + text.capped(kept.length, entries.length) : "");
      return;
    }
    info.textContent = [
      node.entry.file, text.lines(node.entry.lines),
      node.entry.symbols.slice(0, 5).join(", "),
      text.uses(node.entry.links.length, incoming[node.entry.file] || 0),
      node.hit ? `${node.hit.pri} ${node.hit.id}: ${node.hit.title}` : "",
    ].filter(Boolean).join("  ·  ");
  };

  const resize = () => {
    const ratio = window.devicePixelRatio || 1;
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    fit();
    draw();
  };

  const point = event => {
    const box = canvas.getBoundingClientRect();
    return [event.clientX - box.left, event.clientY - box.top];
  };
  const find = (x, y) => {
    let best = null, bestGap = 18;
    nodes.forEach(node => {
      const gap = Math.hypot(left + node.x * scale - x, top + node.y * scale - y) - node.r;
      if (gap < bestGap) { best = node; bestGap = gap; }
    });
    return best;
  };
  const down = event => {
    const [x, y] = point(event);
    held = find(x, y);
    pan = held ? null : [x - left, y - top];
    moved = false;
    canvas.setPointerCapture(event.pointerId);
  };
  const move = event => {
    const [x, y] = point(event);
    if (held) {
      held.x = (x - left) / scale;
      held.y = (y - top) / scale;
      moved = true;
      settle(2);
    } else if (pan) {
      left = x - pan[0];
      top = y - pan[1];
      moved = true;
    } else {
      const next = find(x, y);
      if (next === hover) return;
      hover = next;
      canvas.style.cursor = hover ? "pointer" : "grab";
      describe();
    }
    draw();
  };
  const up = () => {
    if (held && !moved) {
      if (held.hit) open(held.hit);
      else picked = picked === held ? null : held;
    } else if (!held && !moved) {
      picked = null;
    }
    held = pan = null;
    describe();
    draw();
  };
  const leave = () => { hover = null; describe(); draw(); };
  const wheel = event => {
    event.preventDefault();
    const [x, y] = point(event);
    const next = Math.min(5, Math.max(0.15, scale * (event.deltaY < 0 ? 1.15 : 1 / 1.15)));
    left = x - (x - left) * next / scale;
    top = y - (y - top) * next / scale;
    scale = next;
    draw();
  };

  canvas.addEventListener("pointerdown", down);
  canvas.addEventListener("pointermove", move);
  canvas.addEventListener("pointerup", up);
  canvas.addEventListener("pointerleave", leave);
  canvas.addEventListener("wheel", wheel, {passive: false});
  const watcher = new ResizeObserver(resize);
  watcher.observe(canvas);
  grow = 1;
  resize();
  describe();
  const started = performance.now();
  const open_up = now => {
    grow = Math.min(1, 0.35 + 0.65 * (1 - Math.pow(1 - Math.min(1, (now - started) / 600), 3)));
    draw();
    if (grow < 1) frame = requestAnimationFrame(open_up);
  };
  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    frame = requestAnimationFrame(now => { if (now - started < 400) open_up(now); });
  }

  return () => {
    cancelAnimationFrame(frame);
    watcher.disconnect();
    canvas.removeEventListener("pointerdown", down);
    canvas.removeEventListener("pointermove", move);
    canvas.removeEventListener("pointerup", up);
    canvas.removeEventListener("pointerleave", leave);
    canvas.removeEventListener("wheel", wheel);
  };
};
