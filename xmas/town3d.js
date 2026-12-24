// Elf Town in real 3D: walk around as Santa. Uses three.js (MIT) with the Blender models exported as glTF.
import * as THREE from 'three';
import { GLTFLoader } from './lib/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from './lib/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from './lib/jsm/environments/RoomEnvironment.js';

const CT = Math.cos(48 * Math.PI / 180);
const W2 = (gx, gy) => new THREE.Vector3((gx - 480) / 10, 0, (gy - 300) / 10 / CT);
// buildings (node names come from the Blender scene) and what they open
const SPOTS = [
  { node: 'workshop', act: 'play', label: 'Play', b: "Santa's Workshop", ic: 'play' },
  { node: 'cards', act: 'deck', label: 'Deck', b: 'The Card House', ic: 'cards' },
  { node: 'shop', act: 'shop', label: 'Shop', b: 'Toy Shop', ic: 'bag' },
  { node: 'trophy', act: 'trophies', label: 'Trophies', b: 'Trophy Hall', ic: 'trophy' },
  { node: 'library', act: 'help', label: 'How to play', b: 'Library', ic: 'book' },
  { node: 'radio', act: 'mp', label: 'Multiplayer', b: 'Radio Post Office', ic: 'team' },
  { node: 'clock', act: 'settings', label: 'Settings', b: 'Clock Tower', ic: 'gear' },
  { node: 'tree', act: 'towntree', label: 'Daily gift', b: 'The Town Tree', ic: 'gift', round: 1 },
];
const ELVES = [
  { k: 'toss', at: [70, 160], name: 'Pip' }, { k: 'catch', at: [892, 165], name: 'Holly' },
  { k: 'sled', at: [200, 575], name: 'Jingle' }, { k: 'lights', at: [770, 580], name: 'Twinkle' },
];

let R, scene, cam, clock, santa, legs = [], elves = [], colliders = [], spots = [], snow, running = false, ready = false, failed = false;
let host, labels, prompt, joy, sun;
const keys = {}, vel = new THREE.Vector3(), target = { p: null, spot: null };
let facing = 0, phase = 0, near = null, lastNear = null, joyVec = null;

function loadGLB(url) {
  const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder);
  return new Promise((ok, bad) => l.load(url, g => ok(g.scene), undefined, bad));
}
function prep(root, shadows) {
  root.traverse(o => {
    if (o.isMesh) {
      o.castShadow = shadows; o.receiveShadow = true;
      const ms = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of ms) { if (m.transparent && m.opacity > .9) m.transparent = false; m.needsUpdate = true }
    }
  });
}
function character(src, scale) {
  const wrap = new THREE.Group(), inner = src;
  inner.scale.setScalar(scale);
  wrap.add(inner);
  const lg = []; inner.traverse(o => { if (/^leg[LR]/.test(o.name)) lg.push(o) });
  return { wrap, inner, legs: lg };
}

export async function start(el, api) {
  host = el; host.innerHTML = '';
  try {
    R = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  } catch (e) { failed = true; throw e }
  R.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.6));
  R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05;
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  host.appendChild(R.domElement); R.domElement.className = 't3canvas';
  labels = document.createElement('div'); labels.className = 't3labels'; host.appendChild(labels);
  prompt = document.createElement('button'); prompt.className = 't3prompt btn red'; prompt.hidden = true; host.appendChild(prompt);
  const hint = document.createElement('div'); hint.className = 't3hint';
  hint.innerHTML = 'Walk with <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> or the arrow keys, or tap where you want to go. Press <kbd>E</kbd> to go inside.';
  host.appendChild(hint);
  joy = document.createElement('div'); joy.className = 't3joy'; joy.innerHTML = '<i></i>'; joy.hidden = true; host.appendChild(joy);
  const load = document.createElement('div'); load.className = 't3load'; load.textContent = 'Building Elf Town…'; host.appendChild(load);

  scene = new THREE.Scene();
  scene.background = new THREE.Color('#e8eef4'); scene.fog = new THREE.Fog('#e8eef4', 75, 150);
  cam = new THREE.PerspectiveCamera(30, 1, 1, 400);
  { const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .55 }
  scene.add(new THREE.HemisphereLight('#eaf3ff', '#9aa6b5', 1.35));
  sun = new THREE.DirectionalLight('#fff1dc', 2.6); sun.position.set(-25, 45, 30); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = -38; sc.right = 38; sc.top = 38; sc.bottom = -38; sc.far = 140; sun.shadow.bias = -.0006; sun.shadow.normalBias = .04;
  scene.add(sun); scene.add(sun.target);
  clock = new THREE.Clock();

  const base = 'art/town3d/';
  const metaP = fetch(base + 'town_meta.json?v=1').then(r => r.json());
  const [meta, town, sGLB, ...eGLB] = await Promise.all([metaP, loadGLB(base + 'town.glb?v=1'), loadGLB(base + 'santa.glb?v=1'), ...ELVES.map(e => loadGLB(base + 'elf_' + e.k + '.glb?v=1'))]);
  prep(town, true); scene.add(town);
  town.updateMatrixWorld(true);
  // building spots, doors and colliders (sizes come from the Blender scene)
  const M = {}; for (const m of meta) M[m.n] = m;
  for (const s of SPOTS) {
    const m = M[s.node]; if (!m) continue;
    const bb = new THREE.Box3(new THREE.Vector3(...m.min), new THREE.Vector3(...m.max)), c = bb.getCenter(new THREE.Vector3()), sz = bb.getSize(new THREE.Vector3());
    const door = new THREE.Vector3(c.x, 0, bb.max.z + (s.round ? 1.2 : 1.6));
    spots.push({ ...s, door, top: new THREE.Vector3(c.x, Math.min(bb.max.y, 10) + 1.5, c.z), c });
    if (s.round) colliders.push({ c: new THREE.Vector2(c.x - .6, c.z + .6), r: 3.6 });
    else colliders.push({ box: [bb.min.x + .4, bb.min.z + .4, bb.max.x - .4, bb.max.z - .3] });
  }
  for (const nm of ['toss', 'catch', 'sled', 'lights']) {
    const m = M[nm]; if (!m) continue;
    colliders.push({ c: new THREE.Vector2((m.min[0] + m.max[0]) / 2, (m.min[2] + m.max[2]) / 2), r: Math.min(3, Math.max(1.2, Math.min(m.max[0] - m.min[0], m.max[2] - m.min[2]) * .35)) });
  }
  for (const m of meta) {
    if (!/^I_(fir|lamp|rock)/.test(m.n)) continue;
    const w = Math.min(m.max[0] - m.min[0], m.max[2] - m.min[2]);
    colliders.push({ c: new THREE.Vector2((m.min[0] + m.max[0]) / 2, (m.min[2] + m.max[2]) / 2), r: /lamp/.test(m.n) ? .5 : Math.max(.8, w * .3) });
  }
  town.traverse(o => { if (o.isMesh) { const ms = Array.isArray(o.material) ? o.material : [o.material]; for (const m of ms) if (m.emissiveIntensity > 1.6) m.emissiveIntensity = 1.6 } });

  // Santa
  const S = character(sGLB, 2.0); prep(S.inner, true); santa = S.wrap; legs = S.legs; scene.add(santa);
  // gold see-through outline, only drawn where a building hides Santa
  const xray = new THREE.MeshBasicMaterial({ color: '#ffd34d', transparent: true, opacity: .55, depthWrite: false, depthFunc: THREE.GreaterDepth });
  const ms = []; S.inner.traverse(o => { if (o.isMesh) ms.push(o) }); for (const o of ms) { const g = new THREE.Mesh(o.geometry, xray); g.renderOrder = 10; o.add(g) }
  santa.position.copy(W2(480, 445)); facing = Math.PI; santa.rotation.y = facing;
  // elves
  ELVES.forEach((e, i) => {
    const E = character(eGLB[i], 1.75); prep(E.inner, true); const p = W2(...e.at); E.wrap.position.copy(p); scene.add(E.wrap);
    elves.push({ ...e, obj: E.wrap, legs: E.legs, pos: p, ph: i * 1.3, act: 'mg:' + e.k });
    colliders.push({ c: new THREE.Vector2(p.x, p.z), r: 1.3 });
  });
  // falling snow
  const N = 900, g = new THREE.BufferGeometry(), arr = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { arr[i * 3] = (Math.random() - .5) * 110; arr[i * 3 + 1] = Math.random() * 40; arr[i * 3 + 2] = (Math.random() - .5) * 100 }
  g.setAttribute('position', new THREE.BufferAttribute(arr, 3));
  snow = new THREE.Points(g, new THREE.PointsMaterial({ color: '#ffffff', size: .28, transparent: true, opacity: .85, depthWrite: false }));
  scene.add(snow);

  // labels
  labels.innerHTML = spots.map((s, i) => `<button class="t3sign" data-i="${i}" data-act="${s.act}"><svg class="ic"><use href="#${s.ic}"/></svg><span>${s.label}</span></button>`).join('')
    + elves.map((e, i) => `<button class="t3bubble" data-e="${i}" data-act="${e.act}"><b></b><small></small></button>`).join('');
  api.refreshLabels = refreshLabels; refreshLabels(api);

  // input
  addEventListener('keydown', e => { if (!running || e.target.closest('input,textarea')) return; keys[e.key.toLowerCase()] = 1; if (['arrowup', 'arrowdown', 'arrowleft', 'arrowright', ' '].includes(e.key.toLowerCase())) e.preventDefault(); if ((e.key == 'e' || e.key == 'E' || e.key == 'Enter') && near && !e.target.closest('button')) { e.preventDefault(); api.act(near.act) } });
  addEventListener('keyup', e => { keys[e.key.toLowerCase()] = 0 });
  addEventListener('blur', () => { for (const k in keys) keys[k] = 0 });
  prompt.onclick = () => { if (near) api.act(near.act) };
  const cv = R.domElement; let down = null;
  cv.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, t: performance.now(), id: e.pointerId }; if (e.pointerType != 'mouse') { cv.setPointerCapture(e.pointerId); joy.hidden = false; const r = host.getBoundingClientRect(); joy.style.left = (e.clientX - r.left) + 'px'; joy.style.top = (e.clientY - r.top) + 'px'; joy.firstChild.style.transform = 'translate(-50%,-50%)' } });
  cv.addEventListener('pointermove', e => { if (!down || e.pointerType == 'mouse') return; const dx = e.clientX - down.x, dy = e.clientY - down.y, L = Math.hypot(dx, dy); if (L > 12) { joyVec = [dx / Math.max(L, 50), dy / Math.max(L, 50)]; target.p = null; const k = Math.min(1, 50 / L); joy.firstChild.style.transform = `translate(calc(-50% + ${dx * k}px),calc(-50% + ${dy * k}px))` } });
  const up = e => { if (!down) return; const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y); if (moved < 12 && performance.now() - down.t < 500) tapAt(e, api); down = null; joyVec = null; joy.hidden = true };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  new ResizeObserver(resize).observe(host); resize();
  load.remove(); ready = true;
}
function refreshLabels(api) {
  if (!labels) return;
  const info = api.info();
  labels.querySelectorAll('.t3sign').forEach(b => { const s = spots[+b.dataset.i]; if (s.act == 'towntree') { b.classList.toggle('glow', info.daily); b.querySelector('span').textContent = info.daily ? 'Daily gift!' : 'Town Tree' } });
  labels.querySelectorAll('.t3bubble').forEach(b => { const e = elves[+b.dataset.e], m = info.mini[e.k]; b.querySelector('b').textContent = m.n; b.querySelector('small').textContent = m.left ? `${m.left} prize round${m.left > 1 ? 's' : ''} left` : `Best: ${m.best}` });
}
const ray = new THREE.Raycaster(), ground = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
function tapAt(e, api) {
  const r = R.domElement.getBoundingClientRect(), m = new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
  ray.setFromCamera(m, cam);
  // tapped an elf or a building? walk to it and go in
  const hits = ray.intersectObjects([...elves.map(e => e.obj), scene.children.find(o => o.type == 'Group' && o !== santa && !elves.some(e => e.obj === o))].filter(Boolean), true);
  for (const h of hits) {
    let o = h.object; while (o && o.parent && o.parent.type != 'Scene' && !(o.parent.parent && o.parent.parent.type == 'Scene' && SPOTS.some(s => s.node == o.name))) { if (SPOTS.some(s => s.node == o.name)) break; o = o.parent }
    const el = elves.find(e => e.obj === o || e.obj.getObjectById(h.object.id));
    if (el) { target.p = el.pos.clone().add(new THREE.Vector3(0, 0, 1.8)); target.spot = el; return }
    let p = h.object; while (p && !SPOTS.some(s => s.node == p.name)) p = p.parent;
    if (p) { const s = spots.find(s => s.node == p.name); if (s) { target.p = s.door.clone(); target.spot = s; return } }
    break;
  }
  const pt = new THREE.Vector3(); if (ray.ray.intersectPlane(ground, pt)) { target.p = pt; target.spot = null }
}
function resize() {
  if (!R) return; const w = host.clientWidth, h = host.clientHeight; R.setSize(w, h, false); cam.aspect = w / h;
  cam.fov = w / h < 1 ? 42 : 30; cam.updateProjectionMatrix();
}
function blocked(x, z) {
  if (Math.abs(x) > 46 || Math.abs(z) > 42) return true;
  for (const c of colliders) {
    if (c.box) { if (x > c.box[0] && x < c.box[2] && z > c.box[1] && z < c.box[3]) return true }
    else if ((x - c.c.x) ** 2 + (z - c.c.y) ** 2 < c.r * c.r) return true;
  }
  return false;
}
let apiRef = null;
function frame() {
  if (!running) return;
  requestAnimationFrame(frame);
  const dt = Math.min(.05, clock.getDelta()), t = clock.elapsedTime;
  // input direction (screen-up = -z)
  let ix = (keys['d'] || keys['arrowright'] ? 1 : 0) - (keys['a'] || keys['arrowleft'] ? 1 : 0), iz = (keys['s'] || keys['arrowdown'] ? 1 : 0) - (keys['w'] || keys['arrowup'] ? 1 : 0);
  if (joyVec) { ix = joyVec[0]; iz = joyVec[1] }
  if (ix || iz) { target.p = null; target.spot = null }
  else if (target.p) { const dx = target.p.x - santa.position.x, dz = target.p.z - santa.position.z, L = Math.hypot(dx, dz); if (L < .5) { const s = target.spot; target.p = null; target.spot = null; if (s && apiRef) { apiRef.act(s.act); } } else { ix = dx / L; iz = dz / L } }
  const L = Math.hypot(ix, iz), spd = 13 * ((keys['shift']) ? 1.6 : 1);
  if (L > 0) {
    const mx = ix / Math.max(1, L) * spd * dt, mz = iz / Math.max(1, L) * spd * dt, p = santa.position;
    if (!blocked(p.x + mx, p.z + mz)) { p.x += mx; p.z += mz } else if (!blocked(p.x + mx, p.z)) p.x += mx; else if (!blocked(p.x, p.z + mz)) p.z += mz; else if (target.p) { target.p = null; target.spot = null }
    const want = Math.atan2(ix, iz); let d = want - facing; d = Math.atan2(Math.sin(d), Math.cos(d)); facing += d * Math.min(1, dt * 12);
    phase += dt * 11 * Math.min(1, L);
  } else phase = phase % (Math.PI * 2) * .9;
  santa.rotation.y = facing;
  const sw = L > 0 ? Math.sin(phase) : 0;
  legs.forEach(l => l.rotation.x = (l.name.startsWith('legL') ? 1 : -1) * sw * .55);
  santa.children[0].position.y = L > 0 ? Math.abs(Math.sin(phase)) * .22 : Math.sin(t * 2) * .03;
  santa.children[0].rotation.z = L > 0 ? Math.sin(phase) * .06 : 0;
  // elves: idle bob, turn toward Santa when close
  near = null; let best = 4.2;
  for (const e of elves) {
    const d = e.obj.position.distanceTo(santa.position);
    e.obj.children[0].position.y = Math.abs(Math.sin(t * 2.6 + e.ph)) * (d < 6 ? .5 : .18);
    const want = d < 10 ? Math.atan2(santa.position.x - e.obj.position.x, santa.position.z - e.obj.position.z) : 0;
    let dd = want - e.obj.rotation.y; dd = Math.atan2(Math.sin(dd), Math.cos(dd)); e.obj.rotation.y += dd * Math.min(1, dt * 4);
    e.legs.forEach(l => l.rotation.x = (l.name.startsWith('legL') ? 1 : -1) * Math.sin(t * 5.2 + e.ph) * (d < 6 ? .35 : 0));
    if (d < best) { best = d; near = { act: e.act, text: `Play ${apiRef.info().mini[e.k].n} with ${e.name}` } }
  }
  for (const s of spots) { const d = Math.hypot(s.door.x - santa.position.x, s.door.z - santa.position.z); if (d < best + .6) { best = d; near = { act: s.act, text: s.act == 'towntree' ? (apiRef.info().daily ? 'Open your daily gift' : 'Look at the Town Tree') : `Go into ${s.b}` } } }
  if (near?.act !== lastNear) { lastNear = near?.act; prompt.hidden = !near; if (near) prompt.innerHTML = `${near.text} <kbd>E</kbd>` }
  // snow
  const a = snow.geometry.attributes.position.array;
  for (let i = 1; i < a.length; i += 3) { a[i] -= dt * 2.2; if (a[i] < 0) a[i] = 40; a[i - 1] += Math.sin(t + i) * dt * .3 }
  snow.geometry.attributes.position.needsUpdate = true;
  snow.position.set(santa.position.x * .5, 0, santa.position.z * .5);
  // camera follows from above and behind
  const fx = THREE.MathUtils.clamp(santa.position.x, -30, 30), fz = THREE.MathUtils.clamp(santa.position.z, -32, 28);
  const want = new THREE.Vector3(fx, 50, fz + 44);
  cam.position.lerp(want, Math.min(1, dt * 4)); cam.lookAt(cam.position.x, 1.5, cam.position.z - 46);
  sun.position.set(santa.position.x - 25, 45, santa.position.z + 30); sun.target.position.copy(santa.position);
  R.render(scene, cam);
  // project the floating signs
  const w = host.clientWidth, h = host.clientHeight, v = new THREE.Vector3();
  labels.querySelectorAll('.t3sign').forEach(b => { const s = spots[+b.dataset.i]; v.copy(s.top).project(cam); place(b, v, w, h) });
  labels.querySelectorAll('.t3bubble').forEach(b => { const e = elves[+b.dataset.e]; v.set(e.obj.position.x, 9.2, e.obj.position.z).project(cam); place(b, v, w, h) });
}
function place(b, v, w, h) {
  const vis = v.z < 1 && v.x > -1.2 && v.x < 1.2 && v.y > -1.2 && v.y < 1.2;
  b.style.display = vis ? '' : 'none'; if (vis) b.style.transform = `translate(${(v.x * .5 + .5) * w}px,${(-v.y * .5 + .5) * h}px) translate(-50%,-100%)`;
}
export function play(api) { apiRef = api; if (!ready || running) return; running = true; clock.getDelta(); for (const k in keys) keys[k] = 0; requestAnimationFrame(frame) }
export function pause() { running = false; for (const k in keys) keys[k] = 0; joyVec = null }
export function isReady() { return ready }
export const _dbg = () => ({ santa, spots, elves, near: () => near });
