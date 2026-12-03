"use strict";
const $ = id => document.getElementById(id);
const api = async (url, opts) => {
  const r = await fetch(url, opts);
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j;
};
const RUN_COLORS = ["#4fc3f7", "#ffb74d", "#ba68c8", "#81c784", "#f06292", "#fff176"];
const GT_COLOR = "#7CFC00", OUTCOME = {true: "#4caf50", false: "#f44336", duplicate: "#ff9800", missed: "#e91e63"};
const SEL = "#ffffff";

const S = {session: null, sum: null, frame: 0, data: null, cache: new Map(), img: new Image(),
           show: {gt: true, det: true, runs: {}}, labels: {image: false, world: false, robot: false},
           tab: "world", sel: null, timer: null};

// ---- columns --------------------------------------------------------------
const f2 = v => v == null ? "" : (typeof v === "number" ? v.toFixed(2) : String(v));
const COLS = [
  ["identity", [["gt_id", "GT id"], ["class", "class"], ["run", "run"], ["object_id", "object_id"]]],
  ["outcome", [["outcome", "outcome"], ["group", "group"]]],
  ["position", [["gt_world_x", "GT wx"], ["gt_world_y", "GT wy"], ["pred_world_x", "pred wx"], ["pred_world_y", "pred wy"],
                ["gt_robot_x", "GT rx"], ["gt_robot_y", "GT ry"], ["pred_robot_x", "pred rx"], ["pred_robot_y", "pred ry"],
                ["image_u", "u"], ["image_v", "v"]]],
  ["errors", [["error_m", "dist m"], ["dx_m", "dx"], ["dy_m", "dy"], ["range_m", "range"], ["yaw_error_rad", "yaw err"]]],
  ["state", [["status", "status"], ["expected_status", "expected"], ["since_seen_s", "since seen s"], ["id_switch", "ID switch"],
             ["uncertainty_m", "uncert m"], ["uncertainty_contains", "contains"]]],
];
const DET_COLS = [["index", "#"], ["class", "class"], ["bbox", "bbox"], ["confidence", "conf"], ["gt_id", "GT id"], ["outcome", "outcome"]];
const DEFAULT_COLS = ["gt_id", "class", "run", "object_id", "outcome", "group", "error_m", "range_m", "yaw_error_rad", "status", "since_seen_s"];
let chosen = new Set(JSON.parse(localStorage.getItem("cols") || "null") || DEFAULT_COLS);
function buildColBox() {
  const box = $("colbox"); box.innerHTML = "";
  for (const [g, cols] of COLS) {
    box.insertAdjacentHTML("beforeend", `<b>${g}</b>`);
    for (const [k, l] of cols) {
      const lab = document.createElement("label");
      lab.innerHTML = `<input type="checkbox" ${chosen.has(k) ? "checked" : ""}> ${l}`;
      lab.firstChild.onchange = e => { e.target.checked ? chosen.add(k) : chosen.delete(k);
        localStorage.setItem("cols", JSON.stringify([...chosen])); renderTable(); };
      box.appendChild(lab);
    }
  }
}

// ---- loading --------------------------------------------------------------
async function load() {
  $("loaderr").textContent = "";
  try {
    const r = await api("/api/load", {method: "POST", body: JSON.stringify({inputs: $("inputs").value, outputs: $("outputs").value})});
    renderSessions(r);
  } catch (e) { $("loaderr").textContent = e.message; }
}
function renderSessions(r) {
  $("inputs").value = r.inputs || $("inputs").value; $("outputs").value = r.outputs || $("outputs").value;
  const ul = $("sessions"); ul.innerHTML = "";
  for (const s of r.sessions) {
    const li = document.createElement("li");
    const runs = Object.entries(s.runs).map(([n, e]) => e ? `<span class="bad">${n}: ${e.split("\n")[0]}</span>` : n).join(", ");
    li.innerHTML = `${s.name}<small>${s.frames} frames${s.has_gt ? "" : ", no GT"}${runs ? "<br>runs: " + runs : ", no runs"}</small>`;
    li.onclick = () => openSession(s.name, li);
    ul.appendChild(li);
  }
  $("loaderr").textContent = r.errors.join("\n");
  if (r.sessions.length) ul.firstChild.click();
}
async function openSession(name, li) {
  for (const x of $("sessions").children) x.classList.remove("sel");
  li.classList.add("sel");
  S.sum = await api(`/api/session/${name}`); S.session = name; S.cache.clear(); S.sel = null;
  S.show.runs = {}; Object.keys(S.sum.runs).forEach(r => S.show.runs[r] = !S.sum.runs[r].error || S.sum.runs[r].totals);
  $("slider").max = S.sum.frames.length - 1;
  buildToggles(); drawTicks();
  $("note").textContent = S.sum.has_gt ? "" : "No ground_truth/: GT overlays, columns and metrics are disabled.";
  await goto(0);
}
function runColor(name) { return RUN_COLORS[Object.keys(S.sum.runs).indexOf(name) % RUN_COLORS.length]; }
function buildToggles() {
  const t = $("toggles"); t.innerHTML = "";
  const add = (label, color, get, set, disabled) => {
    const l = document.createElement("label");
    l.innerHTML = `<input type="checkbox" ${get() ? "checked" : ""} ${disabled ? "disabled" : ""}><span class="sw" style="background:${color}"></span>${label}`;
    l.firstChild.onchange = e => { set(e.target.checked); render(); };
    t.appendChild(l);
  };
  add("Ground truth", GT_COLOR, () => S.show.gt, v => S.show.gt = v, !S.sum.has_gt);
  add("Input detections", "#f44336", () => S.show.det, v => S.show.det = v);
  for (const [n, r] of Object.entries(S.sum.runs))
    add(n + (r.error && !r.totals ? " (error)" : ""), runColor(n), () => S.show.runs[n], v => { S.show.runs[n] = v; renderTable(); renderTotals(); }, r.error && !r.totals);
  const lt = $("labeltoggles"); lt.innerHTML = "";
  for (const [k, l] of [["image", "image (u,v)"], ["world", "world (x,y)"], ["robot", "robot (x,y)"]]) {
    const lab = document.createElement("label");
    lab.innerHTML = `<input type="checkbox" ${S.labels[k] ? "checked" : ""}> ${l}`;
    lab.firstChild.onchange = e => { S.labels[k] = e.target.checked; render(); };
    lt.appendChild(lab);
  }
}

// ---- frames ---------------------------------------------------------------
async function fetchFrame(i) {
  if (!S.cache.has(i)) {
    const p = api(`/api/session/${S.session}/frame/${i}`);
    S.cache.set(i, p);
    if (S.cache.size > 60) S.cache.delete(S.cache.keys().next().value);
  }
  return S.cache.get(i);
}
async function goto(i) {
  i = Math.max(0, Math.min(S.sum.frames.length - 1, i));
  S.frame = i; $("slider").value = i;
  const [data] = await Promise.all([fetchFrame(i), new Promise(res => {
    S.img = new Image(); S.img.onload = res; S.img.onerror = res; S.img.src = `/api/session/${S.session}/image/${i}`;
  })]);
  if (S.frame !== i) return;
  S.data = data; render(); renderTable(); renderTotals();
  if (i + 1 < S.sum.frames.length) fetchFrame(i + 1);
}
function snapFrames() { return S.sum.snapshot_frames.filter(x => x != null); }
function stepSnap(dir) {
  const f = snapFrames();
  const t = dir > 0 ? f.find(x => x > S.frame) : [...f].reverse().find(x => x < S.frame);
  if (t != null) goto(t);
}
function togglePlay() {
  if (S.timer) { clearInterval(S.timer); S.timer = null; $("play").textContent = "▶"; return; }
  $("play").textContent = "⏸";
  S.timer = setInterval(() => { if (S.frame >= S.sum.frames.length - 1) return togglePlay(); goto(S.frame + 1); }, 100);
}
function drawTicks() {
  const c = $("ticks"); c.width = c.clientWidth || 400; const g = c.getContext("2d");
  g.clearRect(0, 0, c.width, 8); g.fillStyle = "#fc4";
  const n = S.sum.frames.length - 1 || 1;
  for (const f of snapFrames()) g.fillRect(8 + (c.width - 16) * f / n - 1, 0, 2, 8);
}

// ---- drawing --------------------------------------------------------------
function segs(g, list, color, width, alpha) {
  g.strokeStyle = color; g.lineWidth = width; g.globalAlpha = alpha; g.beginPath();
  for (const s of list) { g.moveTo(s[0], s[1]); g.lineTo(s[2], s[3]); }
  g.stroke(); g.globalAlpha = 1;
}
function labelText(o) {
  const parts = [];
  if (S.labels.image && o.image) parts.push(`uv ${o.image.map(v => v.toFixed(0)).join(",")}`);
  if (S.labels.world) parts.push(`w ${o.world.map(f2).join(",")}`);
  if (S.labels.robot) parts.push(`r ${o.robot.map(f2).join(",")}`);
  return parts.join(" ");
}
function drawLabel(g, o, color, name) {
  if (!o.image) return;
  const extra = labelText(o);
  g.fillStyle = color; g.font = "11px monospace";
  g.fillText(name + (extra ? " " + extra : ""), o.image[0] + 4, o.image[1] - 4);
}
function isSel(kind, id, run) { return S.sel && S.sel.id === id && (kind === "gt" || S.sel.run === run); }
function render() {
  const d = S.data; if (!d) return;
  const c = $("video"), g = c.getContext("2d");
  c.width = S.sum.image.width; c.height = S.sum.image.height;
  g.drawImage(S.img, 0, 0);
  const alpha = d.age_s > 0 ? 0.5 : 1;
  if (S.show.det) for (const det of d.detections) {
    const [x0, y0, x1, y1] = det.bbox, col = OUTCOME[det.outcome] || "#ccc";
    g.strokeStyle = col; g.lineWidth = 1; g.strokeRect(x0, y0, x1 - x0 + 1, y1 - y0 + 1);
    g.fillStyle = col; g.font = "10px monospace"; g.fillText(`${det.class} ${det.confidence.toFixed(2)}`, x0, y0 - 2);
  }
  if (S.show.gt) for (const o of d.gt) {
    const s = isSel("gt", o.id);
    segs(g, o.segments, s ? SEL : GT_COLOR, s ? 3 : 1.5, alpha * (o.in_view ? 1 : 0.6));
    if (o.image) { g.fillStyle = GT_COLOR; g.globalAlpha = alpha; g.fillRect(o.image[0] - 2, o.image[1] - 2, 4, 4); g.globalAlpha = 1; }
    g.globalAlpha = alpha; drawLabel(g, o, GT_COLOR, o.id); g.globalAlpha = 1;
  }
  for (const [name, run] of Object.entries(d.runs)) if (S.show.runs[name]) for (const o of run.objects) {
    const col = runColor(name), s = isSel("run", o.id, name);
    segs(g, o.segments, s ? SEL : col, s ? 3 : 2, alpha);
    if (o.image) { g.fillStyle = col; g.globalAlpha = alpha; g.beginPath(); g.arc(o.image[0], o.image[1], 4, 0, 7); g.fill(); g.globalAlpha = 1; }
    g.globalAlpha = alpha; drawLabel(g, o, col, o.id); g.globalAlpha = 1;
  }
  const missing = Object.entries(d.runs).filter(([n, r]) => S.show.runs[n] && r.missing_snapshot).map(([n]) => n);
  $("header").textContent = `frame ${d.index}  t=${(d.timestamp_ns / 1e9).toFixed(3)}s  ` +
    (d.snapshot == null ? "before the first snapshot" :
     d.is_snapshot ? `SNAPSHOT ${d.snapshot}` : `snapshot ${d.snapshot} held, age ${d.age_s.toFixed(2)}s (dimmed)`) +
    (missing.length ? `  MISSING SNAPSHOT: ${missing.join(", ")}` : "");
  renderMap(d);
}
function renderMap(d) {
  const c = $("map"), g = c.getContext("2d"), m = d.map;
  g.clearRect(0, 0, c.width, c.height); g.fillStyle = "#111"; g.fillRect(0, 0, c.width, c.height);
  const all = [...m.path, ...m.gt.map(o => [o.x, o.y]), ...Object.values(m.runs).flat().map(o => [o.x, o.y])];
  if (S.sum.mapBounds === undefined || S.sum.mapSession !== S.session) {
    // bounds from the whole recording's GT would need all frames; use the current frame and keep a union
    S.sum.mapSession = S.session; S.sum.mapBounds = null;
  }
  const b = S.sum.mapBounds = unionBounds(S.sum.mapBounds, all.concat([[m.robot[0], m.robot[1]]]));
  const pad = 2, w = b[2] - b[0] + 2 * pad, h = b[3] - b[1] + 2 * pad, sc = Math.min(c.width / w, c.height / h);
  const X = x => (x - b[0] + pad) * sc, Y = y => c.height - (y - b[1] + pad) * sc;
  g.fillStyle = "#ffff0022"; g.beginPath(); m.fov.forEach((p, i) => i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.fill();
  g.strokeStyle = "#888"; g.beginPath(); m.path.forEach((p, i) => i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1]))); g.stroke();
  if (S.show.gt) for (const o of m.gt) {
    g.fillStyle = isSel("gt", o.id) ? SEL : GT_COLOR; g.globalAlpha = o.in_view ? 1 : 0.5;
    g.fillRect(X(o.x) - 3, Y(o.y) - 3, 6, 6); g.globalAlpha = 1;
    g.font = "9px monospace"; g.fillText(o.id, X(o.x) + 4, Y(o.y) - 4);
  }
  for (const [name, objs] of Object.entries(m.runs)) if (S.show.runs[name]) {
    const col = runColor(name);
    for (const l of m.links) if (l.run === name && S.show.gt) {
      g.strokeStyle = col; g.globalAlpha = 0.6; g.beginPath(); g.moveTo(X(l.from[0]), Y(l.from[1])); g.lineTo(X(l.to[0]), Y(l.to[1])); g.stroke(); g.globalAlpha = 1;
    }
    for (const o of objs) { g.fillStyle = isSel("run", o.id, name) ? SEL : col; g.beginPath(); g.arc(X(o.x), Y(o.y), 4, 0, 7); g.fill(); }
  }
  const rx = X(m.robot[0]), ry = Y(m.robot[1]);
  g.fillStyle = "#fff"; g.beginPath(); g.arc(rx, ry, 5, 0, 7); g.fill();
  g.strokeStyle = "#fff"; g.beginPath(); g.moveTo(rx, ry); g.lineTo(rx + 14 * Math.cos(m.robot[2]), ry - 14 * Math.sin(m.robot[2])); g.stroke();
  g.fillStyle = "#aaa"; g.font = "10px monospace";
  g.fillText(`robot w(${m.robot[0].toFixed(1)}, ${m.robot[1].toFixed(1)}) yaw ${m.robot[2].toFixed(2)}`, 4, 12);
  c._xf = {X, Y, sc, b, pad};
}
function unionBounds(a, pts) {
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const n = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  return a ? [Math.min(a[0], n[0]), Math.min(a[1], n[1]), Math.max(a[2], n[2]), Math.max(a[3], n[3])] : n;
}

// ---- table & totals -------------------------------------------------------
function visibleRows() {
  const d = S.data; if (!d) return [];
  if (S.tab === "detections") return d.tables.detections;
  return d.tables.world.filter(r => r.run == null || S.show.runs[r.run]);
}
function rowKey(r) { return S.tab === "detections" ? {id: r.gt_id, run: null} : {id: r.gt_id || r.object_id, run: r.object_id && !r.gt_id ? r.run : r.run, obj: r.object_id}; }
function renderTable() {
  const t = $("table"), rows = visibleRows();
  const cols = S.tab === "detections" ? DET_COLS : COLS.flatMap(x => x[1]).filter(c => chosen.has(c[0]));
  const age = S.data && S.data.age_s > 0 ? ` (rows from snapshot ${S.data.snapshot}, ${S.data.age_s.toFixed(2)}s old)` : "";
  $("note").textContent = (S.sum.has_gt ? "" : "No ground_truth/: GT overlays, columns and metrics are disabled.") + age;
  t.innerHTML = "<tr>" + cols.map(c => `<th>${c[1]}</th>`).join("") + "</tr>";
  rows.forEach(r => {
    const tr = document.createElement("tr"), k = rowKey(r);
    if (S.sel && S.sel.id === k.id && (S.sel.run == null || S.sel.run === k.run)) tr.className = "sel";
    tr.innerHTML = cols.map(c => `<td>${Array.isArray(r[c[0]]) ? r[c[0]].join(",") : f2(r[c[0]])}</td>`).join("");
    tr.onclick = () => { S.sel = {id: k.id, run: k.run}; render(); renderTable(); };
    t.appendChild(tr);
  });
}
const pct = v => v == null ? "n/a" : (100 * v).toFixed(0) + "%";
const fmtTotals = (t) => `recall ${pct(t.recall)} (${t.found}/${t.ground_truth}) prec ${pct(t.precision)} FP ${t.false_positives} dup ${t.duplicates} ` +
  `err mean/med/p95 ${f2(t.error_m.mean)}/${f2(t.error_m.median)}/${f2(t.error_m.p95)} m ` +
  `≤10/25/50cm ${Object.values(t.recall_within_m).map(pct).join("/")} yaw ${f2(t.yaw_error_rad_mean)} retention ${pct(t.retention)} ID sw ${t.id_switches}`;
function renderTotals() {
  const d = S.data; if (!d) return;
  const lines = [];
  for (const [n, t] of Object.entries(d.totals)) if (S.show.runs[n])
    lines.push(`${n}\n  snapshot  ${fmtTotals(t.snapshot)}\n  recording ${fmtTotals(t.recording)}`);
  const dt = d.detection_totals, dr = d.detection_totals_recording;
  if (S.tab === "detections" || !lines.length)
    lines.push(`detections: frame true ${dt.true} false ${dt.false} dup ${dt.duplicate}` + (dr ? `; recording true ${dr.true} false ${dr.false} dup ${dr.duplicate}` : ""));
  $("totals").textContent = lines.join("\n");
}

// ---- hover, export, wiring ------------------------------------------------
$("video").onmousemove = e => {
  const c = $("video"), r = c.getBoundingClientRect(), x = (e.clientX - r.left) * c.width / r.width, y = (e.clientY - r.top) * c.height / r.height;
  let best = null, bd = 20;
  const consider = (o, name) => { if (o.image) { const dd = Math.hypot(o.image[0] - x, o.image[1] - y); if (dd < bd) { bd = dd; best = [o, name]; } } };
  if (S.data) {
    if (S.show.gt) S.data.gt.forEach(o => consider(o, "GT " + o.id));
    for (const [n, run] of Object.entries(S.data.runs)) if (S.show.runs[n]) run.objects.forEach(o => consider(o, `${n} ${o.id}`));
  }
  const tip = $("tip");
  if (!best) { tip.hidden = true; return; }
  const [o, name] = best;
  tip.hidden = false; tip.style.left = (e.clientX - r.left + 12) + "px"; tip.style.top = (e.clientY - r.top + 12) + "px";
  tip.textContent = `${name} (${o.class})\nimage u,v ${o.image.map(v => v.toFixed(1))}\nworld x,y ${o.world.map(f2)}\nrobot x,y ${o.robot.map(f2)}`;
};
$("video").onmouseleave = () => $("tip").hidden = true;
$("video").onclick = e => {
  const c = $("video"), r = c.getBoundingClientRect(), x = (e.clientX - r.left) * c.width / r.width, y = (e.clientY - r.top) * c.height / r.height;
  let best = null, bd = 25;
  for (const o of S.data.gt) if (o.image && Math.hypot(o.image[0] - x, o.image[1] - y) < bd) { bd = Math.hypot(o.image[0] - x, o.image[1] - y); best = {id: o.id, run: null}; }
  for (const [n, run] of Object.entries(S.data.runs)) if (S.show.runs[n]) for (const o of run.objects)
    if (o.image && Math.hypot(o.image[0] - x, o.image[1] - y) < bd) { bd = Math.hypot(o.image[0] - x, o.image[1] - y); best = {id: o.id, run: n}; }
  S.sel = best; render(); renderTable();
};
$("map").onclick = e => {
  const c = $("map"), r = c.getBoundingClientRect(), x = (e.clientX - r.left) * c.width / r.width, y = (e.clientY - r.top) * c.height / r.height;
  if (!c._xf) return;
  let best = null, bd = 12;
  const test = (id, run, wx, wy) => { const dd = Math.hypot(c._xf.X(wx) - x, c._xf.Y(wy) - y); if (dd < bd) { bd = dd; best = {id, run}; } };
  for (const o of S.data.map.gt) test(o.id, null, o.x, o.y);
  for (const [n, objs] of Object.entries(S.data.map.runs)) if (S.show.runs[n]) objs.forEach(o => test(o.id, n, o.x, o.y));
  S.sel = best; render(); renderTable();
};
document.querySelectorAll(".tab").forEach(b => b.onclick = () => {
  document.querySelectorAll(".tab").forEach(x => x.classList.toggle("active", x === b));
  S.tab = b.dataset.tab; renderTable(); renderTotals();
});
$("load").onclick = load;
$("browse").onclick = async () => {
  const b = $("browser"); b.hidden = !b.hidden; if (!b.hidden) listDir($("inputs").value);
};
async function listDir(p) {
  try {
    const r = await api("/api/browse?path=" + encodeURIComponent(p));
    const b = $("browser"); b.innerHTML = `<b>${r.path}</b>`;
    const mk = (label, path) => { const d = document.createElement("div"); d.textContent = label; d.onclick = () => listDir(path); b.appendChild(d); };
    mk("..", r.parent); r.folders.forEach(f => mk(f + "/", r.path + "/" + f));
    const use = (id) => { const bt = document.createElement("button"); bt.textContent = "use as " + id; bt.onclick = () => $(id).value = r.path; b.appendChild(bt); };
    use("inputs"); use("outputs");
  } catch (e) { $("loaderr").textContent = e.message; }
}
$("prev").onclick = () => goto(S.frame - 1); $("next").onclick = () => goto(S.frame + 1);
$("prevSnap").onclick = () => stepSnap(-1); $("nextSnap").onclick = () => stepSnap(1);
$("play").onclick = togglePlay;
$("slider").oninput = e => goto(+e.target.value);
window.onresize = () => S.sum && drawTicks();
document.onkeydown = e => {
  if (!S.sum || /INPUT|TEXTAREA/.test(e.target.tagName) && e.target.type !== "range" && e.target.type !== "checkbox") return;
  if (e.key === "ArrowLeft") { e.shiftKey ? stepSnap(-1) : goto(S.frame - 1); e.preventDefault(); }
  else if (e.key === "ArrowRight") { e.shiftKey ? stepSnap(1) : goto(S.frame + 1); e.preventDefault(); }
  else if (e.key === " ") { togglePlay(); e.preventDefault(); }
};
$("export").onclick = async () => {
  if (S.timer) togglePlay();
  const keep = S.frame, out = document.createElement("canvas"), vc = $("video"), mc = $("map");
  out.width = vc.width + mc.width; out.height = Math.max(vc.height, mc.height);
  for (let i = 0; i < S.sum.frames.length; i++) {
    await goto(i);
    const g = out.getContext("2d"); g.fillStyle = "#000"; g.fillRect(0, 0, out.width, out.height);
    g.drawImage(vc, 0, 0); g.drawImage(mc, vc.width, 0);
    g.fillStyle = "#fff"; g.font = "12px monospace"; g.fillText($("header").textContent, 4, 14);
    const blob = await new Promise(res => out.toBlob(res, "image/png"));
    await api(`/api/export/${S.session}/${i}`, {method: "POST", body: blob});
    $("exportmsg").textContent = `${i + 1}/${S.sum.frames.length}`;
  }
  const r = await api(`/api/export/${S.session}/finish`, {method: "POST"});
  $("exportmsg").textContent = `${r.frames} PNGs in ${r.folder}` + (r.mp4 ? `, ${r.mp4}` : " (no ffmpeg: no MP4)");
  goto(keep);
};
buildColBox();
api("/api/state").then(r => { if (r.sessions.length || r.inputs) renderSessions(r); }).catch(() => {});
