import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(layout="wide")

st.markdown(
    """
    <style>
        html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main, .block-container {
            padding: 0 !important;
            margin: 0 !important;
            width: 100vw !important;
            height: 100dvh !important;
            max-width: 100% !important;
            overflow: hidden !important;
        }
        header, footer, #MainMenu, [data-testid="stToolbar"], [data-testid="stDecoration"] {
            display: none !important;
        }
        iframe {
            position: fixed !important;
            inset: 0 !important;
            width: 100vw !important;
            height: 100dvh !important;
            border: none !important;
            margin: 0 !important;
            padding: 0 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

HTML = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; user-select: none; -webkit-user-select: none; }
  html, body {
    width: 100%;
    height: 100%;
    background: #050a10;
    overflow: hidden;
    font-family: -apple-system, sans-serif;
  }
  #app {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    width: 100%;
    height: 100%;
    padding: 12px;
    position: relative;
  }
  video, canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    z-index: 1;
  }
  #hud {
    position: relative;
    z-index: 10;
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #e2e8f0;
    font-weight: 700;
    font-size: 14px;
    text-shadow: 0 2px 6px rgba(0,0,0,0.85);
    pointer-events: none;
  }
  #info {
    padding: 4px 10px;
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.3);
    background: rgba(15, 23, 42, 0.65);
    font-size: 12px;
    backdrop-filter: blur(6px);
  }
  #pad {
    position: relative;
    z-index: 10;
    display: flex;
    flex-direction: column;
    gap: 6px;
    width: 100%;
  }
  .row { display: flex; gap: 6px; }
  button {
    flex: 1;
    padding: 10px 2px;
    border: 1px solid rgba(255,255,255,0.35);
    background: rgba(15, 23, 42, 0.78);
    color: #f8fafc;
    font-weight: 600;
    border-radius: 10px;
    font-size: 12px;
    backdrop-filter: blur(6px);
  }
  button:active { transform: scale(0.95); background: rgba(255,255,255,0.25); }
</style>
<script src="https://unpkg.com"></script>
</head>
<body>
<div id="app">
  <video id="v" autoplay playsinline muted></video>
  <canvas id="c"></canvas>

  <div id="hud">
    <span id="nm">1. F-22 Raptor</span>
    <span id="info">Scale: 1.0x</span>
  </div>

  <div id="pad">
    <div class="row">
      <button onclick="setScale(sc - 0.18)">Size −</button>
      <button onclick="setScale(sc + 0.18)">Size +</button>
      <button onclick="auto = !auto; upd()" id="ab">Spin: ON</button>
      <button onclick="resetView()">Reset</button>
    </div>
    <div class="row">
      <button onclick="auto = false; ay -= 0.35">◀ Yaw</button>
      <button onclick="auto = false; ay += 0.35">Yaw ▶</button>
      <button onclick="ax = Math.max(-1.4, ax - 0.25)">Tilt ▲</button>
      <button onclick="ax = Math.min(1.4, ax + 0.25)">Tilt ▼</button>
    </div>
    <div class="row">
      <button onclick="changeJet(-1)">◀ Jet</button>
      <button onclick="changeLivery()">Livery</button>
      <button onclick="cam = !cam; startCam(); upd()">Cam: <span id="cm">Front</span></button>
      <button onclick="changeJet(1)">Jet ▶</button>
    </div>
  </div>
</div>

<script>
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
camera.position.set(0, 0.55, 5.4);

scene.add(new THREE.HemisphereLight(0xdbeafe, 0x334155, 1.1));
const sunLight = new THREE.DirectionalLight(0xffffff, 2.2);
sunLight.position.set(4, 7, 5);
scene.add(sunLight);
const rimLight = new THREE.DirectionalLight(0x38bdf8, 0.9);
rimLight.position.set(-5, -2, -4);
scene.add(rimLight);

const LIVERIES = [
  { hull: 0x4b5563, accent: 0x374151, glow: 0x38bdf8 },
  { hull: 0x94a3b8, accent: 0x64748b, glow: 0xf97316 },
  { hull: 0x18181b, accent: 0x27272a, glow: 0xef4444 },
  { hull: 0xa89f91, accent: 0x78716c, glow: 0xf59e0b },
  { hull: 0xe2e8f0, accent: 0x64748b, glow: 0x06b6d4 }
];

const firstLiv = LIVERIES.at(0);
const hullMat = new THREE.MeshStandardMaterial({ color: firstLiv.hull, metalness: 0.65, roughness: 0.35 });
const accentMat = new THREE.MeshStandardMaterial({ color: firstLiv.accent, metalness: 0.75, roughness: 0.28 });
const canopyMat = new THREE.MeshPhysicalMaterial({
  color: 0x0f172a, emissive: 0x1e293b, metalness: 0.9, roughness: 0.08,
  clearcoat: 1.0, transparent: true, opacity: 0.88
});
const exhaustMat = new THREE.MeshBasicMaterial({ color: firstLiv.glow });

function createWingGeometry(span, rootChord, tipChord, sweepBack, thickness) {
  const shape = new THREE.Shape();
  shape.moveTo(0, -rootChord * 0.5);
  shape.lineTo(span, -tipChord * 0.5 + sweepBack);
  shape.lineTo(span, tipChord * 0.5 + sweepBack);
  shape.lineTo(0, rootChord * 0.5);
  shape.closePath();
  const geom = new THREE.ExtrudeGeometry(shape, {
    depth: thickness, bevelEnabled: true,
    bevelThickness: thickness * 0.4, bevelSize: 0.03, bevelSegments: 2
  });
  geom.rotateX(Math.PI / 2);
  return geom;
}

function buildAircraft(cfg) {
  const group = new THREE.Group();
  if (cfg.type === 'stealth_bomber') {
    const wingGeom = createWingGeometry(cfg.span, 1.35, 0.25, 0.85, 0.06);
    const rightWing = new THREE.Mesh(wingGeom, hullMat);
    const leftWing = new THREE.Mesh(wingGeom, hullMat);
    leftWing.scale.x = -1;
    group.add(rightWing, leftWing);

    const pod = new THREE.Mesh(new THREE.SphereGeometry(0.45, 24, 16), hullMat);
    pod.scale.set(1.1, 0.35, 2.2);
    pod.position.set(0, 0.04, -0.15);
    group.add(pod);

    const glass = new THREE.Mesh(new THREE.SphereGeometry(0.28, 16, 12), canopyMat);
    glass.scale.set(1.15, 0.32, 1.3);
    glass.position.set(0, 0.11, -0.52);
    group.add(glass);
  } else {
    const nose = new THREE.Mesh(new THREE.ConeGeometry(0.24 * cfg.w, 1.2 * cfg.l, 24), accentMat);
    nose.rotation.x = -Math.PI / 2;
    nose.scale.set(1.15, 1, 0.72);
    nose.position.set(0, 0, -1.35 * cfg.l);
    group.add(nose);

    const body = new THREE.Mesh(new THREE.CylinderGeometry(0.24 * cfg.w, 0.26 * cfg.w, 1.8 * cfg.l, 24), hullMat);
    body.rotation.x = Math.PI / 2;
    body.scale.set(1.25, 1, 0.72);
    body.position.set(0, 0, 0.1 * cfg.l);
    group.add(body);

    const canopy = new THREE.Mesh(new THREE.SphereGeometry(0.18 * cfg.w, 20, 16), canopyMat);
    canopy.scale.set(0.95, 0.75, 2.6 * cfg.l);
    canopy.position.set(0, 0.16, -0.65 * cfg.l);
    group.add(canopy);

    const wingGeom = createWingGeometry(cfg.span, 1.15 * cfg.l, 0.28 * cfg.l, cfg.sweep, 0.03);
    const rWing = new THREE.Mesh(wingGeom, hullMat);
    rWing.position.set(0.18 * cfg.w, 0.02, 0.15 * cfg.l);
    const lWing = new THREE.Mesh(wingGeom, hullMat);
    lWing.scale.x = -1;
    lWing.position.set(-0.18 * cfg.w, 0.02, 0.15 * cfg.l);
    group.add(rWing, lWing);

    const stabGeom = createWingGeometry(cfg.span * 0.42, 0.55 * cfg.l, 0.18 * cfg.l, 0.25, 0.02);
    const rStab = new THREE.Mesh(stabGeom, accentMat);
    rStab.position.set(0.16 * cfg.w, 0, 0.92 * cfg.l);
    const lStab = new THREE.Mesh(stabGeom, accentMat);
    lStab.scale.x = -1;
    lStab.position.set(-0.16 * cfg.w, 0, 0.92 * cfg.l);
    group.add(rStab, lStab);

    const finGeom = createWingGeometry(0.55, 0.55 * cfg.l, 0.2 * cfg.l, 0.25, 0.02);
    if (cfg.twinTail) {
      [-1, 1].forEach(side => {
        const fin = new THREE.Mesh(finGeom, accentMat);
        fin.rotation.z = side * (Math.PI / 2 - cfg.cant);
        fin.position.set(side * 0.2 * cfg.w, 0.1, 0.78 * cfg.l);
        group.add(fin);
      });
    } else {
      const fin = new THREE.Mesh(finGeom, accentMat);
      fin.rotation.z = Math.PI / 2;
      fin.position.set(0, 0.12, 0.78 * cfg.l);
      group.add(fin);
    }

    const offsets = cfg.singleEngine ? Array.of(0) : Array.of(-0.14 * cfg.w, 0.14 * cfg.w);
    offsets.forEach(ox => {
      const nozzle = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.09, 0.28, 16), accentMat);
      nozzle.rotation.x = Math.PI / 2;
      nozzle.position.set(ox, -0.01, 1.05 * cfg.l);

      const flame = new THREE.Mesh(new THREE.ConeGeometry(0.085, 0.45, 16), exhaustMat);
      flame.rotation.x = Math.PI / 2;
      flame.position.set(ox, -0.01, 1.32 * cfg.l);
      group.add(nozzle, flame);
    });
  }
  group.position.y = 0.28;
  return group;
}

const FLEET = [
  { name: "1. F-22 Raptor",       w: 1.05, l: 1.0,  span: 1.45, sweep: 0.48, twinTail: true,  cant: 0.38 },
  { name: "2. F-35 Lightning II", w: 1.0,  l: 0.92, span: 1.25, sweep: 0.42, twinTail: true,  cant: 0.42, singleEngine: true },
  { name: "3. B-2 Spirit",        type: "stealth_bomber", span: 2.15 },
  { name: "4. B-21 Raider",       type: "stealth_bomber", span: 1.85 },
  { name: "5. F-15 Eagle",        w: 1.02, l: 1.02, span: 1.48, sweep: 0.45, twinTail: true,  cant: 0.04 },
  { name: "6. F-16 Falcon",       w: 0.85, l: 0.92, span: 1.18, sweep: 0.40, twinTail: false, singleEngine: true },
  { name: "7. F/A-18 Hornet",     w: 0.95, l: 0.96, span: 1.35, sweep: 0.32, twinTail: true,  cant: 0.32 },
  { name: "8. B-1B Lancer",       w: 1.1,  l: 1.25, span: 1.85, sweep: 0.75, twinTail: false },
{ name: "9. Su-57 Felon",        w: 1.12, l: 1.05, span: 1.55, sweep: 0.52, twinTail: true,  cant: 0.45 },
{ name: "10. A-10 Thunderbolt", w: 1.05, l: 0.95, span: 1.75, sweep: 0.05, twinTail: true,  cant: 0.0 }
];
let cam = true, stream = null, si = 0, li = 0;
let sc = 1.0, ax = 0.35, ay = 0.4, auto = true;
let activeMesh = buildAircraft(FLEET.at(0));
scene.add(activeMesh);
function upd() {
document.getElementById('nm').textContent = FLEET.at(si).name;
document.getElementById('info').textContent = Scale: ${sc.toFixed(1)}x;
document.getElementById('ab').textContent = auto ? 'Spin: ON' : 'Spin: OFF';
document.getElementById('cm').textContent = cam ? 'Front' : 'Rear';
}
function setScale(val) { sc = Math.max(0.35, Math.min(2.4, val)); upd(); }
function resetView() { ax = 0.35; ay = 0.4; sc = 1.0; auto = true; upd(); }
function changeJet(dir) {
scene.remove(activeMesh);
si = (si + dir + FLEET.length) % FLEET.length;
activeMesh = buildAircraft(FLEET.at(si));
scene.add(activeMesh);
upd();
}
function changeLivery() {
li = (li + 1) % LIVERIES.length;
const liv = LIVERIES.at(li);
hullMat.color.setHex(liv.hull);
accentMat.color.setHex(liv.accent);
exhaustMat.color.setHex(liv.glow);
}
const v = document.getElementById('v');
function startCam() {
if (stream) stream.getTracks().forEach(t => t.stop());
navigator.mediaDevices?.getUserMedia({
video: { facingMode: cam ? 'user' : 'environment' },
audio: false
}).then(s => {
stream = s;
v.srcObject = s;
v.style.transform = cam ? 'scaleX(-1)' : 'none';
}).catch(() => {});
}
let pd = 0, lx = 0, ly = 0, dr = false;
canvas.addEventListener('touchstart', e => {
if (e.touches.length === 2) {
const t0 = e.touches.item(0), t1 = e.touches.item(1);
pd = Math.hypot(t0.clientX - t1.clientX, t0.clientY - t1.clientY);
} else {
const t0 = e.touches.item(0);
dr = true; lx = t0.clientX; ly = t0.clientY;
}
}, { passive: true });
canvas.addEventListener('touchmove', e => {
e.preventDefault();
if (e.touches.length === 2) {
const t0 = e.touches.item(0), t1 = e.touches.item(1);
const d = Math.hypot(t0.clientX - t1.clientX, t0.clientY - t1.clientY);
if (pd > 0) setScale(sc * (d / pd));
pd = d;
} else if (dr) {
const t0 = e.touches.item(0);
auto = false;
ay += (t0.clientX - lx) * 0.012;
ax = Math.max(-1.4, Math.min(1.4, ax + (t0.clientY - ly) * 0.012));
lx = t0.clientX; ly = t0.clientY;
upd();
}
}, { passive: false });
canvas.addEventListener('touchend', () => { dr = false; pd = 0; });
canvas.addEventListener('mousedown', e => { dr = true; lx = e.clientX; ly = e.clientY; });
window.addEventListener('mousemove', e => {
if (!dr) return;
auto = false;
ay += (e.clientX - lx) * 0.01;
ax = Math.max(-1.4, Math.min(1.4, ax + (e.clientY - ly) * 0.01));
lx = e.clientX; ly = e.clientY;
upd();
});
window.addEventListener('mouseup', () => dr = false);
function animate() {
requestAnimationFrame(animate);
const W = document.body.clientWidth;
const H = document.body.clientHeight;
if (W > 0 && H > 0 && (canvas.width !== W || canvas.height !== H)) {
renderer.setSize(W, H, false);
camera.aspect = W / H;
camera.updateProjectionMatrix();
}
if (auto && !dr) ay += 0.012;
activeMesh.rotation.set(ax, ay, 0);
activeMesh.scale.setScalar(sc);
exhaustMat.color.setHex(LIVERIES.at(li).glow).multiplyScalar(0.85 + Math.sin(Date.now() * 0.02) * 0.25);
renderer.render(scene, camera);
}
upd();
startCam();
animate();


"""
components.html(HTML, height=800, scrolling=False){ name: "8. B-1B Lancer",       w: 1.1,  l: 1.25, span: 1.85, sweep: 0.75, twinTail: false },
{ name: "9. Su-57 Felon",       w: 1.12, l: 1.05, span: 1.55, sweep: 0.52, twinTail: true,  cant: 0.45 },
{ name: "10. A-10 Thunderbolt", w: 1.05, l: 0.95, span: 1.75, sweep: 0.05, twinTail: true,  cant: 0.0 }
];
let cam = true, stream = null, si = 0, li = 0;
let sc = 1.0, ax = 0.35, ay = 0.4, auto = true;
let activeMesh = buildAircraft(FLEET.at(0));
scene.add(activeMesh);
function upd() {
document.getElementById('nm').textContent = FLEET.at(si).name;
document.getElementById('info').textContent = Scale: ${sc.toFixed(1)}x;
document.getElementById('btn-spin').textContent = auto ? 'Spin: ON' : 'Spin: OFF';
document.getElementById('btn-cam').textContent = cam ? 'Cam: Front' : 'Cam: Rear';
}
function setScale(val) { sc = Math.max(0.35, Math.min(2.4, val)); upd(); }
function resetView() { ax = 0.35; ay = 0.4; sc = 1.0; auto = true; upd(); }
function changeJet(dir) {
scene.remove(activeMesh);
si = (si + dir + FLEET.length) % FLEET.length;
activeMesh = buildAircraft(FLEET.at(si));
scene.add(activeMesh);
upd();
}
function changeLivery() {
li = (li + 1) % LIVERIES.length;
const liv = LIVERIES.at(li);
hullMat.color.setHex(liv.hull);
accentMat.color.setHex(liv.accent);
exhaustMat.color.setHex(liv.glow);
}
const v = document.getElementById('v');
function startCam() {
if (stream) stream.getTracks().forEach(t => t.stop());
navigator.mediaDevices?.getUserMedia({
video: { facingMode: cam ? 'user' : 'environment' },
audio: false
}).then(s => {
stream = s;
v.srcObject = s;
v.style.transform = cam ? 'scaleX(-1)' : 'none';
}).catch(() => {});
}
// Wire all buttons directly
document.getElementById('btn-dec').addEventListener('click', () => setScale(sc - 0.18));
document.getElementById('btn-inc').addEventListener('click', () => setScale(sc + 0.18));
document.getElementById('btn-spin').addEventListener('click', () => { auto = !auto; upd(); });
document.getElementById('btn-rst').addEventListener('click', resetView);
document.getElementById('btn-yl').addEventListener('click', () => { auto = false; ay -= 0.35; });
document.getElementById('btn-yr').addEventListener('click', () => { auto = false; ay += 0.35; });
document.getElementById('btn-tu').addEventListener('click', () => { ax = Math.max(-1.4, ax - 0.25); });
document.getElementById('btn-td').addEventListener('click', () => { ax = Math.min(1.4, ax + 0.25); });
document.getElementById('btn-prev').addEventListener('click', () => changeJet(-1));
document.getElementById('btn-next').addEventListener('click', () => changeJet(1));
document.getElementById('btn-liv').addEventListener('click', changeLivery);
document.getElementById('btn-cam').addEventListener('click', () => { cam = !cam; startCam(); upd(); });
// Touch and mouse drag controls
let pd = 0, lx = 0, ly = 0, dr = false;
canvas.addEventListener('touchstart', e => {
if (e.touches.length === 2) {
const t0 = e.touches.item(0), t1 = e.touches.item(1);
pd = Math.hypot(t0.clientX - t1.clientX, t0.clientY - t1.clientY);
} else {
const t0 = e.touches.item(0);
dr = true; lx = t0.clientX; ly = t0.clientY;
}
}, { passive: true });
canvas.addEventListener('touchmove', e => {
e.preventDefault();
if (e.touches.length === 2) {
const t0 = e.touches.item(0), t1 = e.touches.item(1);
const d = Math.hypot(t0.clientX - t1.clientX, t0.clientY - t1.clientY);
if (pd > 0) setScale(sc * (d / pd));
pd = d;
} else if (dr) {
const t0 = e.touches.item(0);
auto = false;
ay += (t0.clientX - lx) * 0.012;
ax = Math.max(-1.4, Math.min(1.4, ax + (t0.clientY - ly) * 0.012));
lx = t0.clientX; ly = t0.clientY;
upd();
}
}, { passive: false });
canvas.addEventListener('touchend', () => { dr = false; pd = 0; });
canvas.addEventListener('mousedown', e => { dr = true; lx = e.clientX; ly = e.clientY; });
window.addEventListener('mousemove', e => {
if (!dr) return;
auto = false;
ay += (e.clientX - lx) * 0.01;
ax = Math.max(-1.4, Math.min(1.4, ax + (e.clientY - ly) * 0.01));
lx = e.clientX; ly = e.clientY;
upd();
});
window.addEventListener('mouseup', () => dr = false);
function animate() {
requestAnimationFrame(animate);
const W = document.body.clientWidth;
const H = document.body.clientHeight;
if (W > 0 && H > 0 && (canvas.width !== W || canvas.height !== H)) {
renderer.setSize(W, H, false);
camera.aspect = W / H;
camera.updateProjectionMatrix();
}
if (auto && !dr) ay += 0.012;
activeMesh.rotation.set(ax, ay, 0);
activeMesh.scale.setScalar(sc);
exhaustMat.color.setHex(LIVERIES.at(li).glow).multiplyScalar(0.85 + Math.sin(Date.now() * 0.02) * 0.25);
renderer.render(scene, camera);
}
upd();
startCam();
animate();
});



"""
components.html(HTML, height=800, scrolling=False)
