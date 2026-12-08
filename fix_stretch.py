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

  #loader {
    position: absolute;
    inset: 0;
    z-index: 20;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
    color: #e2e8f0;
    font-size: 14px;
    text-align: center;
    background: rgba(2, 6, 12, 0.78);
    backdrop-filter: blur(8px);
    white-space: pre-wrap;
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

  button, label {
    flex: 1;
    padding: 10px 2px;
    border: 1px solid rgba(255,255,255,0.35);
    background: rgba(15, 23, 42, 0.78);
    color: #f8fafc;
    font-weight: 600;
    border-radius: 10px;
    font-size: 12px;
    text-align: center;
    backdrop-filter: blur(6px);
    cursor: pointer;
  }

  button:active {
    transform: scale(0.95);
    background: rgba(255,255,255,0.25);
  }

  #fileInput {
    display: none;
  }
</style>

<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>

</head>
<body>
<div id="app">
  <video id="v" autoplay playsinline muted></video>
  <canvas id="c"></canvas>

  <div id="loader">Upload a fighter-jet .glb model to begin.</div>

  <div id="hud">
    <span id="nm">No aircraft loaded</span>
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

    <div class="row">
      <label for="fileInput">Upload Fighter Jet .glb</label>
      <input id="fileInput" type="file" accept=".glb,.gltf">
    </div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const canvas = document.getElementById('c');
const loaderOverlay = document.getElementById('loader');
const nameElement = document.getElementById('nm');
const infoElement = document.getElementById('info');
const spinButton = document.getElementById('btn-spin');
const cameraButton = document.getElementById('btn-cam');
const burnerButton = document.getElementById('btn-burn');
const canopyButton = document.getElementById('btn-canopy');
const fileInput = document.getElementById('fileInput');

const renderer = new THREE.WebGLRenderer({
  canvas,
  alpha: true,
  antialias: true
});

renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 200);
camera.position.set(0, 0.55, 5.5);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const keyLight = new THREE.DirectionalLight(0xffffff, 2.1);
keyLight.position.set(4, 7, 5);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x93c5fd, 0.7);
fillLight.position.set(-6, 2, 4);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0x7dd3fc, 1.1);
rimLight.position.set(-4, -1, -6);
scene.add(rimLight);

let currentModel = null;
let currentMixer = null;
let currentAnimations = [];
let canopyAction = null;
let canopyOpen = false;
let afterburnerOn = false;

let modelScale = 1;
let tiltX = 0.28;
let yawY = 0.35;
let autoSpin = true;
let cam = true;
let stream = null;

const gltfLoader = new GLTFLoader();

function showMessage(message) {
  loaderOverlay.style.display = 'flex';
  loaderOverlay.textContent = message;
}

function hideLoader() {
  loaderOverlay.style.display = 'none';
}

function clearModel() {
  if (currentMixer) {
    currentMixer.stopAllAction();
    currentMixer.uncacheRoot(currentModel);
    currentMixer = null;
  }

  if (!currentModel) return;

  scene.remove(currentModel);

  currentModel.traverse(child => {
    if (child.isMesh) {
      child.geometry?.dispose();

      const materials = Array.isArray(child.material)
        ? child.material
        : [child.material];

      materials.forEach(material => material?.dispose());
    }
  });

  currentModel = null;
  currentAnimations = [];
  canopyAction = null;
  canopyOpen = false;
  afterburnerOn = false;

  burnerButton.textContent = 'Afterburner: OFF';
  canopyButton.textContent = 'Open Cockpit';
}

function prepareModel(model, animations) {
  const box = new THREE.Box3().setFromObject(model);
  const size = new THREE.Vector3();
  const center = new THREE.Vector3();

  box.getSize(size);
  box.getCenter(center);

  const largestDimension = Math.max(size.x, size.y, size.z);

  if (largestDimension <= 0) {
    throw new Error('The uploaded model has no visible geometry.');
  }

  const normalizedScale = 3.4 / largestDimension;

  model.scale.setScalar(normalizedScale);
  model.position.sub(center.clone().multiplyScalar(normalizedScale));
  model.position.y += 0.25;

  model.traverse(child => {
    if (!child.isMesh) return;

    const materials = Array.isArray(child.material)
      ? child.material
      : [child.material];

    materials.forEach(material => {
      if (!material) return;

      material.envMapIntensity = 1.3;

      if ('emissive' in material) {
        material.userData.originalEmissive =
          material.emissive.clone();
        material.userData.originalEmissiveIntensity =
          material.emissiveIntensity ?? 1;
      }

      if ('metalness' in material) {
        material.metalness = Math.min(material.metalness, 0.85);
      }

      if ('roughness' in material) {
        material.roughness = Math.max(material.roughness, 0.28);
      }

      material.needsUpdate = true;
    });
  });

  return model;
}

function isEnginePart(object) {
  const name = (object.name || '').toLowerCase();
  const materialNames = [];

  if (object.isMesh) {
    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material];

    materials.forEach(material => {
      if (material?.name) {
        materialNames.push(material.name.toLowerCase());
      }
    });
  }

  const keywords = [
    'afterburner',
    'after burner',
    'exhaust',
    'nozzle',
    'engine',
    'flame',
    'thruster',
    'jet'
  ];

  return keywords.some(keyword =>
    name.includes(keyword) ||
    materialNames.some(materialName => materialName.includes(keyword))
  );
}

function setAfterburner(enabled) {
  if (!currentModel) {
    showMessage('Upload an aircraft model first.');
    return;
  }

  let changed = 0;

  currentModel.traverse(object => {
    if (!object.isMesh || !isEnginePart(object)) return;

    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material];

    materials.forEach(material => {
      if (!material || !('emissive' in material)) return;

      if (enabled) {
        material.emissive.setHex(0xff6a00);
        material.emissiveIntensity = 3.2;
      } else {
        material.emissive.copy(
          material.userData.originalEmissive || new THREE.Color(0x000000)
        );

        material.emissiveIntensity =
          material.userData.originalEmissiveIntensity ?? 1;
      }

      material.needsUpdate = true;
      changed++;
    });
  });

  if (changed === 0) {
    showMessage(
      'Afterburner is not available for this model.\n\n' +
      'The .glb needs engine, nozzle, exhaust, flame, or afterburner parts with emissive materials.'
    );

    afterburnerOn = false;
    burnerButton.textContent = 'Afterburner: OFF';
    return;
  }

  afterburnerOn = enabled;
  burnerButton.textContent = enabled
    ? 'Afterburner: ON'
    : 'Afterburner: OFF';

  hideLoader();
}

function findCanopyAnimation(animations) {
  const keywords = [
    'canopy',
    'cockpit',
    'open',
    'close',
    'hatch',
    'door'
  ];

  return animations.find(clip => {
    const name = (clip.name || '').toLowerCase();
    return keywords.some(keyword => name.includes(keyword));
  });
}

function findCanopyMorphTarget(model) {
  let target = null;

  model.traverse(object => {
    if (target || !object.isMesh) return;

    const dictionary = object.morphTargetDictionary;

    if (!dictionary) return;

    const match = Object.entries(dictionary).find(([name]) => {
      const lower = name.toLowerCase();

      return (
        lower.includes('canopy') ||
        lower.includes('cockpit') ||
        lower.includes('open')
      );
    });

    if (match) {
      target = {
        mesh: object,
        index: match[1],
        name: match[0]
      };
    }
  });

  return target;
}

function toggleCanopy() {
  if (!currentModel) {
    showMessage('Upload an aircraft model first.');
    return;
  }

  if (canopyAction) {
    if (canopyOpen) {
      canopyAction.timeScale = -1;
      canopyAction.play();
      canopyOpen = false;
      canopyButton.textContent = 'Open Cockpit';
    } else {
      canopyAction.timeScale = 1;
      canopyAction.play();
      canopyOpen = true;
      canopyButton.textContent = 'Close Cockpit';
    }

    hideLoader();
    return;
  }

  const morph = findCanopyMorphTarget(currentModel);

  if (morph) {
    const influences = morph.mesh.morphTargetInfluences;

    if (influences) {
      influences[morph.index] = canopyOpen ? 0 : 1;
      canopyOpen = !canopyOpen;

      canopyButton.textContent = canopyOpen
        ? 'Close Cockpit'
        : 'Open Cockpit';

      hideLoader();
      return;
    }
  }

  showMessage(
    'Cockpit opening is not available for this model.\n\n' +
    'The .glb needs either:\n' +
    '• An animation named canopy, cockpit, open, close, hatch, or door\n' +
    '• A morph target named canopy, cockpit, or open'
  );
}

async function loadModel(url, label) {
  showMessage(`Loading ${label}…`);

  clearModel();

  try {
    const gltf = await gltfLoader.loadAsync(url);
    const model = prepareModel(gltf.scene, gltf.animations);

    currentModel = model;
    currentAnimations = gltf.animations || [];

    if (currentAnimations.length > 0) {
      currentMixer = new THREE.AnimationMixer(model);

      const foundCanopyAnimation = findCanopyAnimation(currentAnimations);

      if (foundCanopyAnimation) {
        canopyAction = currentMixer.clipAction(foundCanopyAnimation);
        canopyAction.clampWhenFinished = true;
        canopyAction.loop = THREE.LoopOnce;
      }
    }

    scene.add(model);
    nameElement.textContent = label;
    hideLoader();

  } catch (error) {
    console.error(error);

    showMessage(
      `Could not load ${label}.\n\n` +
      `Error: ${error?.message || String(error)}\n\n` +
      'Use a valid .glb file with embedded textures.'
    );
  }
}

function updateHUD() {
  infoElement.textContent = `Scale: ${modelScale.toFixed(1)}x`;
  spinButton.textContent = autoSpin ? 'Spin: ON' : 'Spin: OFF';
  cameraButton.textContent = cam ? 'Cam: Front' : 'Cam: Rear';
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

fileInput.addEventListener('change', event => {
  const file = event.target.files?.[0];

  if (!file) return;

  const url = URL.createObjectURL(file);
  const name = file.name.replace(/\.(glb|gltf)$/i, '');

  loadModel(url, name);
});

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

spinButton.addEventListener('click', () => {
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

burnerButton.addEventListener('click', () => {
  setAfterburner(!afterburnerOn);
});

canopyButton.addEventListener('click', toggleCanopy);

cameraButton.addEventListener('click', () => {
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

  if (currentMixer) {
    currentMixer.update(0.016);
  }

  if (autoSpin && !dragging) {
    yawY += 0.008;
  }

  if (currentModel) {
    currentModel.rotation.set(tiltX, yawY, 0);
    currentModel.scale.setScalar(modelScale);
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
