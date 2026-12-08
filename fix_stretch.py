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

HTML = r"""<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">

<style>
  * {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    user-select: none;
    -webkit-user-select: none;
  }

  html, body {
    width: 100%;
    height: 100%;
    background: #050a10;
    overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, sans-serif;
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

  .row {
    display: flex;
    gap: 6px;
  }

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

  button:active {
    transform: scale(0.95);
    background: rgba(255,255,255,0.25);
  }
</style>

<script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
</head>
<body>
<div id="app">
  <video id="v" autoplay playsinline muted></video>
  anvas id="c"></canvas>

  <div id="hud">
    <span id="nm">F-15 Eagle</span>
    <span id="info">Scale: 1.0x</span>
  </div>

  <div id="pad">
    <div class="row">
      <button id="btn-dec">Size −</button>
      <button id="btn-inc">Size +</button>
      <button id="btn-spin">Spin: ON</button>
      <button id="btn-rst">Reset</button>
    </div>

    <div class="row">
      <button id="btn-yl">◀ Yaw</button>
      <button id="btn-yr">Yaw ▶</button>
      <button id="btn-tu">Tilt ▲</button>
      <button id="btn-td">Tilt ▼</button>
    </div>

    <div class="row">
      <button id="btn-burn">Afterburner: OFF</button>
      <button id="btn-canopy">Open Cockpit</button>
      <button id="btn-cam">Cam: Front</button>
    </div>
  </div>
</div>

<script>
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({
  canvas,
  alpha: true,
  antialias: true
});

renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 200);
camera.position.set(0, 0.75, 6.0);

scene.add(new THREE.HemisphereLight(0xdbeafe, 0x1e293b, 1.05));

const keyLight = new THREE.DirectionalLight(0xffffff, 2.3);
keyLight.position.set(4, 8, 6);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x93c5fd, 0.75);
fillLight.position.set(-6, 3, 4);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0x7dd3fc, 1.15);
rimLight.position.set(-5, -1, -6);
scene.add(rimLight);

const hullMaterial = new THREE.MeshStandardMaterial({
  color: 0x6b7280,
  metalness: 0.62,
  roughness: 0.36
});

const lightGrayMaterial = new THREE.MeshStandardMaterial({
  color: 0x9ca3af,
  metalness: 0.55,
  roughness: 0.42
});

const darkMaterial = new THREE.MeshStandardMaterial({
  color: 0x1f2937,
  metalness: 0.82,
  roughness: 0.24
});

const blackMaterial = new THREE.MeshStandardMaterial({
  color: 0x0b0f19,
  metalness: 0.9,
  roughness: 0.18
});

const glassMaterial = new THREE.MeshPhysicalMaterial({
  color: 0x0b1220,
  metalness: 0.92,
  roughness: 0.05,
  clearcoat: 1,
  clearcoatRoughness: 0.03,
  transparent: true,
  opacity: 0.8
});

const nozzleMaterial = new THREE.MeshStandardMaterial({
  color: 0x374151,
  metalness: 0.95,
  roughness: 0.35
});

const burnerMaterial = new THREE.MeshBasicMaterial({
  color: 0xff7a18,
  transparent: true,
  opacity: 0.0
});

const cockpitInteriorMaterial = new THREE.MeshStandardMaterial({
  color: 0x111827,
  metalness: 0.35,
  roughness: 0.75
});

function makeFuselage() {
  const points = [];
  const length = 4.1;
  const steps = 44;

  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const z = -length * 0.5 + length * t;
    let radius;

    if (t < 0.16) {
      const nt = t / 0.16;
      radius = 0.03 + 0.29 * Math.pow(nt, 0.62);
    } else if (t < 0.38) {
      radius = 0.32;
    } else if (t < 0.72) {
      const nt = (t - 0.38) / 0.34;
      radius = 0.32 - 0.05 * nt;
    } else {
      const nt = (t - 0.72) / 0.28;
      radius = 0.27 - 0.16 * Math.pow(nt, 1.5);
    }

    points.push(new THREE.Vector2(Math.max(radius, 0.012), z));
  }

  const geometry = new THREE.LatheGeometry(points, 56);
  geometry.rotateX(Math.PI / 2);

  const fuselage = new THREE.Mesh(geometry, hullMaterial);
  fuselage.scale.set(1.08, 0.82, 1);
  return fuselage;
}

function makeNose() {
  const nose = new THREE.Mesh(
    new THREE.ConeGeometry(0.24, 0.85, 36),
    hullMaterial
  );

  nose.rotation.x = -Math.PI / 2;
  nose.scale.set(1.08, 0.82, 1);
  nose.position.set(0, 0.02, -2.42);
  return nose;
}

function makeRadome() {
  const radome = new THREE.Mesh(
    new THREE.SphereGeometry(0.155, 28, 20),
    darkMaterial
  );

  radome.scale.set(1.05, 0.8, 1.55);
  radome.position.set(0, 0.02, -2.72);
  return radome;
}

function makeCanopy() {
  const canopyGroup = new THREE.Group();

  const glass = new THREE.Mesh(
    new THREE.SphereGeometry(0.235, 36, 26),
    glassMaterial
  );

  glass.scale.set(0.92, 0.62, 2.15);
  glass.position.set(0, 0.235, -1.42);

  const frame = new THREE.Mesh(
    new THREE.TorusGeometry(0.205, 0.028, 12, 42),
    darkMaterial
  );

  frame.rotation.x = Math.PI / 2;
  frame.scale.set(0.95, 2.05, 0.64);
  frame.position.set(0, 0.225, -1.42);

  const interior = new THREE.Mesh(
    new THREE.BoxGeometry(0.27, 0.16, 0.72),
    cockpitInteriorMaterial
  );

  interior.position.set(0, 0.12, -1.38);

  const seat = new THREE.Mesh(
    new THREE.BoxGeometry(0.16, 0.24, 0.13),
    blackMaterial
  );

  seat.position.set(0, 0.19, -1.24);
  seat.rotation.x = -0.16;

  canopyGroup.add(glass, frame, interior, seat);
  canopyGroup.position.set(0, 0, 0);

  return canopyGroup;
}

function makeWing(side) {
  const shape = new THREE.Shape();

  shape.moveTo(0, -0.62);
  shape.lineTo(1.72 * side, -0.17 + 0.52);
  shape.lineTo(1.72 * side, 0.17 + 0.52);
  shape.lineTo(0, 0.62);
  shape.closePath();

  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: 0.055,
    bevelEnabled: true,
    bevelThickness: 0.02,
    bevelSize: 0.025,
    bevelSegments: 3
  });

  geometry.rotateX(Math.PI / 2);

  const wing = new THREE.Mesh(geometry, hullMaterial);
  wing.position.set(0, -0.03, 0.32);
  wing.rotation.z = side * 0.018;

  const leadingEdge = new THREE.Mesh(
    new THREE.BoxGeometry(1.68, 0.022, 0.05),
    lightGrayMaterial
  );

  leadingEdge.position.set(
    side * 0.86,
    -0.02,
    0.82
  );

  const flap = new THREE.Mesh(
    new THREE.BoxGeometry(0.62, 0.035, 0.2),
    lightGrayMaterial
  );

  flap.position.set(
    side * 1.08,
    -0.025,
    0.72
  );

  const tipLight = new THREE.Mesh(
    new THREE.SphereGeometry(0.022, 12, 10),
    new THREE.MeshBasicMaterial({
      color: side === 1 ? 0x34d399 : 0xff3b30
    })
  );

  tipLight.position.set(
    side * 1.68,
    -0.02,
    0.86
  );

  return [wing, leadingEdge, flap, tipLight];
}

function makeTail(side) {
  const shape = new THREE.Shape();

  shape.moveTo(0, 0);
  shape.lineTo(0.24, 0.78);
  shape.lineTo(0.42, 0.78);
  shape.lineTo(0.56, 0);
  shape.closePath();

  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: 0.028,
    bevelEnabled: true,
    bevelThickness: 0.008,
    bevelSize: 0.012,
    bevelSegments: 2
  });

  geometry.rotateY(Math.PI / 2);

  const fin = new THREE.Mesh(geometry, hullMaterial);
  fin.position.set(
    side * 0.235,
    0.18,
    1.52
  );

  fin.rotation.z = side * 0.035;

  const rudder = new THREE.Mesh(
    new THREE.BoxGeometry(0.02, 0.58, 0.13),
    lightGrayMaterial
  );

  rudder.position.set(
    side * 0.255,
    0.48,
    1.78
  );

  rudder.rotation.z = side * 0.035;

  return [fin, rudder];
}

function makeHorizontalStabilizer(side) {
  const shape = new THREE.Shape();

  shape.moveTo(0, -0.24);
  shape.lineTo(0.72 * side, -0.08 + 0.22);
  shape.lineTo(0.72 * side, 0.08 + 0.22);
  shape.lineTo(0, 0.24);
  shape.closePath();

  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: 0.03,
    bevelEnabled: true,
    bevelThickness: 0.008,
    bevelSize: 0.012,
    bevelSegments: 2
  });

  geometry.rotateX(Math.PI / 2);

  const stabilizer = new THREE.Mesh(geometry, hullMaterial);
  stabilizer.position.set(0, 0.02, 1.48);
  return stabilizer;
}

function makeIntake(side) {
  const group = new THREE.Group();

  const intake = new THREE.Mesh(
    new THREE.BoxGeometry(0.25, 0.31, 0.75),
    blackMaterial
  );

  intake.position.set(
    side * 0.37,
    -0.05,
    -0.72
  );

  intake.rotation.y = side * 0.09;

  const lip = new THREE.Mesh(
    new THREE.BoxGeometry(0.28, 0.34, 0.035),
    lightGrayMaterial
  );

  lip.position.set(
    side * 0.37,
    -0.05,
    -1.09
  );

  lip.rotation.y = side * 0.09;

  const duct = new THREE.Mesh(
    new THREE.BoxGeometry(0.2, 0.24, 0.75),
    hullMaterial
  );

  duct.position.set(
    side * 0.3,
    -0.03,
    -0.25
  );

  group.add(intake, lip, duct);
  return group;
}

function makeEngine(side) {
  const group = new THREE.Group();

  const nacelle = new THREE.Mesh(
    new THREE.CylinderGeometry(0.185, 0.165, 1.35, 32),
    hullMaterial
  );

  nacelle.rotation.x = Math.PI / 2;
  nacelle.position.set(side * 0.31, -0.03, 0.75);

  const nozzleOuter = new THREE.Mesh(
    new THREE.CylinderGeometry(0.165, 0.135, 0.36, 32, 1, true),
    nozzleMaterial
  );

  nozzleOuter.rotation.x = Math.PI / 2;
  nozzleOuter.position.set(side * 0.31, -0.03, 1.56);

  const nozzleInner = new THREE.Mesh(
    new THREE.CylinderGeometry(0.12, 0.09, 0.3, 28, 1, true),
    blackMaterial
  );

  nozzleInner.rotation.x = Math.PI / 2;
  nozzleInner.position.set(side * 0.31, -0.03, 1.6);

  const flame = new THREE.Mesh(
    new THREE.ConeGeometry(0.105, 0.95, 26, 1, true),
    burnerMaterial
  );

  flame.rotation.x = -Math.PI / 2;
  flame.position.set(side * 0.31, -0.03, 2.18);

  const shockDiamond = new THREE.Mesh(
    new THREE.ConeGeometry(0.055, 0.35, 18),
    burnerMaterial
  );

  shockDiamond.rotation.x = -Math.PI / 2;
  shockDiamond.position.set(side * 0.31, -0.03, 2.55);

  group.add(nacelle, nozzleOuter, nozzleInner, flame, shockDiamond);
  return group;
}

function makePitotAndAntennas() {
  const group = new THREE.Group();

  const pitot = new THREE.Mesh(
    new THREE.CylinderGeometry(0.008, 0.008, 0.24, 10),
    blackMaterial
  );

  pitot.rotation.x = Math.PI / 2;
  pitot.position.set(0, 0.04, -2.92);

  const upperAntenna = new THREE.Mesh(
    new THREE.BoxGeometry(0.014, 0.1, 0.06),
    blackMaterial
  );

  upperAntenna.position.set(0, 0.29, 0.55);

  const lowerAntenna = new THREE.Mesh(
    new THREE.BoxGeometry(0.014, 0.08, 0.05),
    blackMaterial
  );

  lowerAntenna.position.set(0, -0.22, 0.75);

  group.add(pitot, upperAntenna, lowerAntenna);
  return group;
}

function buildF15() {
  const jet = new THREE.Group();

  jet.add(makeFuselage());
  jet.add(makeNose());
  jet.add(makeRadome());

  const canopy = makeCanopy();
  jet.add(canopy);

  jet.add(...makeWing(1));
  jet.add(...makeWing(-1));

  jet.add(...makeTail(1));
  jet.add(...makeTail(-1));

  jet.add(makeHorizontalStabilizer(1));
  jet.add(makeHorizontalStabilizer(-1));

  jet.add(makeIntake(1));
  jet.add(makeIntake(-1));

  jet.add(makeEngine(1));
  jet.add(makeEngine(-1));

  jet.add(makePitotAndAntennas());

  jet.userData.canopy = canopy;
  jet.userData.burnerMaterial = burnerMaterial;

  jet.position.y = 0.3;
  return jet;
}

const f15 = buildF15();
scene.add(f15);

let afterburnerOn = false;
let canopyOpen = false;
let modelScale = 1;
let tiltX = 0.28;
let yawY = 0.35;
let autoSpin = true;
let cam = true;
let stream = null;

function updateHUD() {
  document.getElementById('info').textContent = `Scale: ${modelScale.toFixed(1)}x`;
  document.getElementById('btn-spin').textContent = autoSpin ? 'Spin: ON' : 'Spin: OFF';
  document.getElementById('btn-cam').textContent = cam ? 'Cam: Front' : 'Cam: Rear';
}

function setScale(value) {
  modelScale = Math.max(0.35, Math.min(2.4, value));
  updateHUD();
}

function resetView() {
  tiltX = 0.28;
  yawY = 0.35;
  modelScale = 1;
  autoSpin = true;
  updateHUD();
}

function toggleAfterburner() {
  afterburnerOn = !afterburnerOn;

  burnerMaterial.opacity = afterburnerOn ? 0.88 : 0.0;
  document.getElementById('btn-burn').textContent = afterburnerOn
    ? 'Afterburner: ON'
    : 'Afterburner: OFF';
}

function toggleCanopy() {
  canopyOpen = !canopyOpen;

  const canopy = f15.userData.canopy;

  canopy.rotation.x = canopyOpen ? -0.82 : 0;
  canopy.position.z = canopyOpen ? 0.22 : 0;

  document.getElementById('btn-canopy').textContent = canopyOpen
    ? 'Close Cockpit'
    : 'Open Cockpit';
}

const video = document.getElementById('v');

function startCamera() {
  if (stream) {
    stream.getTracks().forEach(track => track.stop());
  }

  navigator.mediaDevices?.getUserMedia({
    video: {
      facingMode: cam ? 'user' : 'environment'
    },
    audio: false
  }).then(newStream => {
    stream = newStream;
    video.srcObject = newStream;
    video.style.transform = cam ? 'scaleX(-1)' : 'none';
  }).catch(error => {
    console.error(error);
  });
}

document.getElementById('btn-dec').addEventListener('click', () => setScale(modelScale - 0.18));
document.getElementById('btn-inc').addEventListener('click', () => setScale(modelScale + 0.18));

document.getElementById('btn-spin').addEventListener('click', () => {
  autoSpin = !autoSpin;
  updateHUD();
});

document.getElementById('btn-rst').addEventListener('click', resetView);

document.getElementById('btn-yl').addEventListener('click', () => {
  autoSpin = false;
  yawY -= 0.35;
});

document.getElementById('btn-yr').addEventListener('click', () => {
  autoSpin = false;
  yawY += 0.35;
});

document.getElementById('btn-tu').addEventListener('click', () => {
  tiltX = Math.max(-1.4, tiltX - 0.25);
});

document.getElementById('btn-td').addEventListener('click', () => {
  tiltX = Math.min(1.4, tiltX + 0.25);
});

document.getElementById('btn-burn').addEventListener('click', toggleAfterburner);
document.getElementById('btn-canopy').addEventListener('click', toggleCanopy);

document.getElementById('btn-cam').addEventListener('click', () => {
  cam = !cam;
  startCamera();
  updateHUD();
});

let pinchDistance = 0;
let lastX = 0;
let lastY = 0;
let dragging = false;

canvas.addEventListener('touchstart', event => {
  if (event.touches.length === 2) {
    const t0 = event.touches[0];
    const t1 = event.touches[1];

    pinchDistance = Math.hypot(
      t0.clientX - t1.clientX,
      t0.clientY - t1.clientY
    );
  } else {
    const t0 = event.touches[0];
    dragging = true;
    lastX = t0.clientX;
    lastY = t0.clientY;
  }
}, { passive: true });

canvas.addEventListener('touchmove', event => {
  event.preventDefault();

  if (event.touches.length === 2) {
    const t0 = event.touches[0];
    const t1 = event.touches[1];

    const distance = Math.hypot(
      t0.clientX - t1.clientX,
      t0.clientY - t1.clientY
    );

    if (pinchDistance > 0) {
      setScale(modelScale * (distance / pinchDistance));
    }

    pinchDistance = distance;

  } else if (dragging) {
    const t0 = event.touches[0];
    autoSpin = false;

    yawY += (t0.clientX - lastX) * 0.012;
    tiltX = Math.max(
      -1.4,
      Math.min(1.4, tiltX + (t0.clientY - lastY) * 0.012)
    );

    lastX = t0.clientX;
    lastY = t0.clientY;
    updateHUD();
  }
}, { passive: false });

canvas.addEventListener('touchend', () => {
  dragging = false;
  pinchDistance = 0;
});

canvas.addEventListener('mousedown', event => {
  dragging = true;
  lastX = event.clientX;
  lastY = event.clientY;
});

window.addEventListener('mousemove', event => {
  if (!dragging) return;

  autoSpin = false;

  yawY += (event.clientX - lastX) * 0.01;
  tiltX = Math.max(
    -1.4,
    Math.min(1.4, tiltX + (event.clientY - lastY) * 0.01)
  );

  lastX = event.clientX;
  lastY = event.clientY;
  updateHUD();
});

window.addEventListener('mouseup', () => {
  dragging = false;
});

function animate() {
  requestAnimationFrame(animate);

  const width = document.body.clientWidth;
  const height = document.body.clientHeight;

  if (width > 0 && height > 0) {
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  }

  if (autoSpin && !dragging) {
    yawY += 0.008;
  }

  f15.rotation.set(tiltX, yawY, 0);
  f15.scale.setScalar(modelScale);

  if (afterburnerOn) {
    const pulse = 0.8 + Math.sin(Date.now() * 0.025) * 0.2;
    burnerMaterial.opacity = 0.72 + pulse * 0.16;
  }

  renderer.render(scene, camera);
}

updateHUD();
startCamera();
animate();
</script>
</body>
</html>
"""

components.html(HTML, height=800, scrolling=False)
