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
  <canvas id="c"></canvas>

  <div id="hud">
    <span id="nm">1. F-22 Raptor</span>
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
      <button id="btn-prev">◀ Jet</button>
      <button id="btn-liv">Livery</button>
      <button id="btn-cam">Cam: Front</button>
      <button id="btn-next">Jet ▶</button>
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
renderer.toneMappingExposure = 1.15;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, 1, 0.05, 200);
camera.position.set(0, 0.75, 6.2);

scene.add(new THREE.HemisphereLight(0xdbeafe, 0x1e293b, 1.05));

const keyLight = new THREE.DirectionalLight(0xffffff, 2.4);
keyLight.position.set(4, 8, 6);
keyLight.castShadow = false;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x93c5fd, 0.8);
fillLight.position.set(-6, 3, 4);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0x38bdf8, 1.2);
rimLight.position.set(-5, -2, -6);
scene.add(rimLight);

function makeSkinTexture(baseColor, lineColor) {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 1024;

  const ctx = c.getContext('2d');
  ctx.fillStyle = baseColor;
  ctx.fillRect(0, 0, 1024, 1024);

  ctx.strokeStyle = lineColor;
  ctx.lineWidth = 2;
  ctx.globalAlpha = 0.35;

  for (let x = 40; x < 1024; x += 72) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 1024);
    ctx.stroke();
  }

  for (let y = 40; y < 1024; y += 96) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(1024, y);
    ctx.stroke();
  }

  ctx.globalAlpha = 0.16;
  ctx.fillStyle = lineColor;

  for (let x = 20; x < 1024; x += 36) {
    for (let y = 20; y < 1024; y += 48) {
      ctx.beginPath();
      ctx.arc(x, y, 1.6, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  const texture = new THREE.CanvasTexture(c);
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(3, 3);
  texture.anisotropy = 4;
  return texture;
}

const LIVERIES = [
  {
    name: 'Stealth Gray',
    hull: '#4b5563',
    accent: '#374151',
    glow: 0x38bdf8,
    skin: '#525d69',
    line: '#1f2937'
  },
  {
    name: 'Arctic Gray',
    hull: '#94a3b8',
    accent: '#64748b',
    glow: 0xf97316,
    skin: '#a8b3bf',
    line: '#475569'
  },
  {
    name: 'Night Raven',
    hull: '#18181b',
    accent: '#27272a',
    glow: 0xef4444,
    skin: '#232326',
    line: '#000000'
  },
  {
    name: 'Desert Camo',
    hull: '#a89f91',
    accent: '#78716c',
    glow: 0xf59e0b,
    skin: '#b3a996',
    line: '#57534e'
  },
  {
    name: 'Arctic White',
    hull: '#e2e8f0',
    accent: '#64748b',
    glow: 0x06b6d4,
    skin: '#eef2f7',
    line: '#94a3b8'
  }
];

let currentLivery = LIVERIES[0];

const hullMaterial = new THREE.MeshStandardMaterial({
  color: new THREE.Color(currentLivery.hull),
  metalness: 0.68,
  roughness: 0.33,
  map: makeSkinTexture(currentLivery.skin, currentLivery.line),
  bumpMap: makeSkinTexture(currentLivery.skin, currentLivery.line),
  bumpScale: 0.012
});

const accentMaterial = new THREE.MeshStandardMaterial({
  color: new THREE.Color(currentLivery.accent),
  metalness: 0.78,
  roughness: 0.26,
  map: makeSkinTexture(currentLivery.accent, '#111827'),
  bumpMap: makeSkinTexture(currentLivery.accent, '#111827'),
  bumpScale: 0.008
});

const darkMaterial = new THREE.MeshStandardMaterial({
  color: 0x111827,
  metalness: 0.85,
  roughness: 0.22
});

const glassMaterial = new THREE.MeshPhysicalMaterial({
  color: 0x0b1220,
  metalness: 0.92,
  roughness: 0.055,
  clearcoat: 1,
  clearcoatRoughness: 0.03,
  transparent: true,
  opacity: 0.82,
  envMapIntensity: 1.4
});

const exhaustMaterial = new THREE.MeshBasicMaterial({
  color: currentLivery.glow,
  transparent: true,
  opacity: 0.9
});

const lightMaterial = new THREE.MeshBasicMaterial({
  color: 0xff3b30
});

const wingLightMaterial = new THREE.MeshBasicMaterial({
  color: 0x22d3ee
});

function fuselageProfile(length, radius, noseSharpness) {
  const points = [];
  const steps = 28;

  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const z = -length * 0.5 + length * t;

    let r;

    if (t < 0.22) {
      const nt = t / 0.22;
      r = radius * Math.pow(nt, noseSharpness);
    } else if (t > 0.72) {
      const tt = (t - 0.72) / 0.28;
      r = radius * (1 - 0.68 * Math.pow(tt, 1.7));
    } else {
      r = radius;
    }

    points.push(new THREE.Vector2(Math.max(r, 0.008), z));
  }

  return points;
}

function makeFuselage(cfg) {
  const profile = fuselageProfile(
    cfg.length,
    cfg.radius,
    cfg.noseSharpness || 0.65
  );

  const geometry = new THREE.LatheGeometry(profile, 48);
  geometry.rotateX(Math.PI / 2);

  const mesh = new THREE.Mesh(geometry, hullMaterial);
  return mesh;
}

function makeCanopy(cfg) {
  const canopy = new THREE.Mesh(
    new THREE.SphereGeometry(cfg.radius * 0.72, 32, 24),
    glassMaterial
  );

  canopy.scale.set(0.85, 0.58, 2.35 * cfg.length);
  canopy.position.set(0, cfg.radius * 0.72, -cfg.length * 0.58);

  const frame = new THREE.Mesh(
    new THREE.TorusGeometry(cfg.radius * 0.62, cfg.radius * 0.055, 10, 36),
    darkMaterial
  );

  frame.rotation.x = Math.PI / 2;
  frame.scale.set(0.9, 2.2 * cfg.length, 0.62);
  frame.position.set(0, cfg.radius * 0.68, -cfg.length * 0.58);

  return [canopy, frame];
}

function makeWing(cfg, side) {
  const shape = new THREE.Shape();

  const root = cfg.wingRoot;
  const tip = cfg.wingTip;
  const span = cfg.span * side;
  const sweep = cfg.sweep;
  const thickness = cfg.wingThickness;

  shape.moveTo(0, -root * 0.5);
  shape.lineTo(span, -tip * 0.5 + sweep);
  shape.lineTo(span, tip * 0.5 + sweep);
  shape.lineTo(0, root * 0.5);
  shape.closePath();

  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: thickness * 0.42,
    bevelSize: 0.022,
    bevelSegments: 3,
    curveSegments: 8
  });

  geometry.rotateX(Math.PI / 2);
  geometry.rotateZ(side * (cfg.dihedral || 0.035));

  const wing = new THREE.Mesh(geometry, hullMaterial);

  const leadingEdge = new THREE.Mesh(
    new THREE.BoxGeometry(
      Math.abs(span) * 0.98,
      thickness * 0.28,
      0.035
    ),
    accentMaterial
  );

  leadingEdge.position.set(
    span * 0.5,
    cfg.radius * 0.02 + side * 0.01,
    sweep + cfg.wingRoot * 0.08
  );

  const aileron = new THREE.Mesh(
    new THREE.BoxGeometry(
      Math.abs(span) * 0.36,
      thickness * 0.55,
      cfg.wingRoot * 0.17
    ),
    accentMaterial
  );

  aileron.position.set(
    span * 0.68,
    cfg.radius * 0.02,
    sweep + cfg.wingRoot * 0.38
  );

  const wingtip = new THREE.Mesh(
    new THREE.SphereGeometry(0.022, 10, 8),
    wingLightMaterial
  );

  wingtip.position.set(
    span * 0.96,
    cfg.radius * 0.03,
    sweep + cfg.wingTip * 0.1
  );

  return [wing, leadingEdge, aileron, wingtip];
}

function makeTail(cfg, side) {
  const shape = new THREE.Shape();

  const height = cfg.tailHeight;
  const root = cfg.tailRoot;
  const tip = cfg.tailTip;

  shape.moveTo(0, 0);
  shape.lineTo(cfg.tailSweep, height);
  shape.lineTo(cfg.tailSweep + tip, height);
  shape.lineTo(root, 0);
  shape.closePath();

  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: 0.022,
    bevelEnabled: true,
    bevelThickness: 0.008,
    bevelSize: 0.012,
    bevelSegments: 2
  });

  geometry.rotateY(Math.PI / 2);

  const fin = new THREE.Mesh(geometry, accentMaterial);
  fin.position.set(
    side * cfg.tailOffset,
    cfg.radius * 0.55,
    cfg.length * 0.36
  );

  fin.rotation.z = side * cfg.tailCant;

  const rudder = new THREE.Mesh(
    new THREE.BoxGeometry(0.018, height * 0.72, root * 0.2),
    darkMaterial
  );

  rudder.position.set(
    side * (cfg.tailOffset + 0.015),
    cfg.radius * 0.55 + height * 0.38,
    cfg.length * 0.36 + cfg.tailSweep + root * 0.08
  );

  rudder.rotation.z = side * cfg.tailCant;

  return [fin, rudder];
}

function makeEngine(cfg, offsetX) {
  const group = new THREE.Group();

  const nozzleOuter = new THREE.Mesh(
    new THREE.CylinderGeometry(
      cfg.nozzleRadius,
      cfg.nozzleRadius * 0.82,
      cfg.nozzleLength,
      28,
      1,
      true
    ),
    darkMaterial
  );

  nozzleOuter.rotation.x = Math.PI / 2;
  nozzleOuter.position.set(offsetX, 0, cfg.length * 0.46);

  const nozzleInner = new THREE.Mesh(
    new THREE.CylinderGeometry(
      cfg.nozzleRadius * 0.68,
      cfg.nozzleRadius * 0.5,
      cfg.nozzleLength * 0.8,
      24,
      1,
      true
    ),
    new THREE.MeshStandardMaterial({
      color: 0x1c1917,
      metalness: 0.95,
      roughness: 0.42,
      side: THREE.DoubleSide
    })
  );

  nozzleInner.rotation.x = Math.PI / 2;
  nozzleInner.position.set(
    offsetX,
    0,
    cfg.length * 0.46 + cfg.nozzleLength * 0.08
  );

  const flame = new THREE.Mesh(
    new THREE.ConeGeometry(
      cfg.nozzleRadius * 0.55,
      cfg.flameLength,
      22,
      1,
      true
    ),
    exhaustMaterial
  );

  flame.rotation.x = -Math.PI / 2;
  flame.position.set(
    offsetX,
    0,
    cfg.length * 0.46 + cfg.nozzleLength * 0.45 + cfg.flameLength * 0.45
  );

  const afterburnerRing = new THREE.Mesh(
    new THREE.TorusGeometry(
      cfg.nozzleRadius * 0.72,
      cfg.nozzleRadius * 0.09,
      10,
      28
    ),
    exhaustMaterial
  );

  afterburnerRing.rotation.y = Math.PI / 2;
  afterburnerRing.position.set(
    offsetX,
    0,
    cfg.length * 0.46 + cfg.nozzleLength * 0.42
  );

  group.add(nozzleOuter, nozzleInner, flame, afterburnerRing);
  return group;
}

function makeIntake(cfg, side) {
  const intake = new THREE.Mesh(
    new THREE.BoxGeometry(
      cfg.intakeWidth,
      cfg.intakeHeight,
      cfg.intakeDepth
    ),
    darkMaterial
  );

  intake.position.set(
    side * cfg.intakeOffset,
    -cfg.radius * 0.18,
    -cfg.length * 0.18
  );

  intake.rotation.y = side * 0.13;

  const lip = new THREE.Mesh(
    new THREE.BoxGeometry(
      cfg.intakeWidth * 1.08,
      cfg.intakeHeight * 1.08,
      0.022
    ),
    accentMaterial
  );

  lip.position.set(
    side * cfg.intakeOffset,
    -cfg.radius * 0.18,
    -cfg.length * 0.18 - cfg.intakeDepth * 0.52
  );

  return [intake, lip];
}

function makeCanards(cfg, side) {
  const shape = new THREE.Shape();

  shape.moveTo(0, -cfg.canardRoot * 0.5);
  shape.lineTo(cfg.canardSpan * side, -cfg.canardTip * 0.5 + cfg.canardSweep);
  shape.lineTo(cfg.canardSpan * side, cfg.canardTip * 0.5 + cfg.canardSweep);
  shape.lineTo(0, cfg.canardRoot * 0.5);
  shape.closePath();

  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth: 0.018,
    bevelEnabled: true,
    bevelThickness: 0.006,
    bevelSize: 0.008,
    bevelSegments: 2
  });

  geometry.rotateX(Math.PI / 2);

  const canard = new THREE.Mesh(geometry, accentMaterial);
  canard.position.set(
    0,
    cfg.radius * 0.16,
    -cfg.length * 0.28
  );

  return canard;
}

function makePitotTube(cfg) {
  const tube = new THREE.Mesh(
    new THREE.CylinderGeometry(0.008, 0.008, 0.16, 8),
    darkMaterial
  );

  tube.rotation.x = Math.PI / 2;
  tube.position.set(0, cfg.radius * 0.12, -cfg.length * 0.56);
  return tube;
}

function makeAntenna(cfg) {
  const antenna = new THREE.Mesh(
    new THREE.BoxGeometry(0.012, 0.09, 0.05),
    darkMaterial
  );

  antenna.position.set(0, cfg.radius * 0.78, cfg.length * 0.22);
  return antenna;
}

function makeNavigationLights(cfg) {
  const left = new THREE.Mesh(
    new THREE.SphereGeometry(0.018, 10, 8),
    new THREE.MeshBasicMaterial({ color: 0xff3b30 })
  );

  left.position.set(
    -cfg.span * 0.94,
    cfg.radius * 0.03,
    cfg.sweep + cfg.wingTip * 0.1
  );

  const right = new THREE.Mesh(
    new THREE.SphereGeometry(0.018, 10, 8),
    new THREE.MeshBasicMaterial({ color: 0x34d399 })
  );

  right.position.set(
    cfg.span * 0.94,
    cfg.radius * 0.03,
    cfg.sweep + cfg.wingTip * 0.1
  );

  return [left, right];
}

function buildAircraft(cfg) {
  const jet = new THREE.Group();

  if (cfg.type === 'flying_wing') {
    const shape = new THREE.Shape();

    const span = cfg.span;
    const centerChord = cfg.centerChord;
    const tipChord = cfg.tipChord;

    shape.moveTo(0, -centerChord * 0.5);
    shape.lineTo(span, -tipChord * 0.5 + cfg.sweep);
    shape.lineTo(span, tipChord * 0.5 + cfg.sweep);
    shape.lineTo(0, centerChord * 0.5);
    shape.closePath();

    const geometry = new THREE.ExtrudeGeometry(shape, {
      depth: cfg.thickness,
      bevelEnabled: true,
      bevelThickness: cfg.thickness * 0.45,
      bevelSize: 0.025,
      bevelSegments: 3
    });

    geometry.rotateX(Math.PI / 2);

    const wing = new THREE.Mesh(geometry, hullMaterial);
    jet.add(wing);

    const centerBody = new THREE.Mesh(
      new THREE.SphereGeometry(cfg.radius, 32, 24),
      hullMaterial
    );

    centerBody.scale.set(1.15, 0.36, 2.4);
    centerBody.position.set(0, 0.02, -0.1);
    jet.add(centerBody);

    const canopy = new THREE.Mesh(
      new THREE.SphereGeometry(cfg.radius * 0.62, 24, 18),
      glassMaterial
    );

    canopy.scale.set(1.1, 0.34, 1.45);
    canopy.position.set(0, cfg.radius * 0.24, -cfg.radius * 1.15);
    jet.add(canopy);

    [-1, 1].forEach(side => {
      const exhaust = makeEngine(
        {
          length: 0,
          nozzleRadius: 0.13,
          nozzleLength: 0.22,
          flameLength: 0.5
        },
        side * 0.28
      );

      exhaust.position.set(0, 0, 0.35);
      jet.add(exhaust);
    });

  } else {
    const fuselage = makeFuselage(cfg);
    jet.add(fuselage);

    jet.add(...makeCanopy(cfg));
    jet.add(...makeWing(cfg, 1));
    jet.add(...makeWing(cfg, -1));

    if (cfg.twinTail) {
      jet.add(...makeTail(cfg, 1));
      jet.add(...makeTail(cfg, -1));
    } else {
      const singleTail = makeTail(
        {
          ...cfg,
          tailOffset: 0,
          tailCant: 0
        },
        1
      );

      jet.add(...singleTail);
    }

    if (cfg.canards) {
      jet.add(makeCanards(cfg, 1));
      jet.add(makeCanards(cfg, -1));
    }

    const engineOffsets = cfg.singleEngine
      ? [0]
      : [-cfg.engineSpacing, cfg.engineSpacing];

    engineOffsets.forEach(offset => {
      jet.add(makeEngine(cfg, offset));
    });

    if (cfg.intakes) {
      jet.add(...makeIntake(cfg, 1));
      jet.add(...makeIntake(cfg, -1));
    }

    jet.add(makePitotTube(cfg));
    jet.add(makeAntenna(cfg));
    jet.add(...makeNavigationLights(cfg));
  }

  jet.position.y = 0.32;
  return jet;
}

const FLEET = [
  {
    name: '1. F-22 Raptor',
    length: 3.15,
    radius: 0.27,
    span: 1.55,
    wingRoot: 1.15,
    wingTip: 0.26,
    sweep: 0.48,
    wingThickness: 0.045,
    dihedral: 0.025,
    tailHeight: 0.58,
    tailRoot: 0.52,
    tailTip: 0.2,
    tailSweep: 0.22,
    tailOffset: 0.17,
    tailCant: 0.38,
    engineSpacing: 0.15,
    nozzleRadius: 0.115,
    nozzleLength: 0.3,
    flameLength: 0.55,
    intakeWidth: 0.17,
    intakeHeight: 0.2,
    intakeDepth: 0.34,
    intakeOffset: 0.27,
    canards: false
  },
  {
    name: '2. F-35 Lightning II',
    length: 2.95,
    radius: 0.3,
    span: 1.32,
    wingRoot: 1.05,
    wingTip: 0.24,
    sweep: 0.42,
    wingThickness: 0.05,
    dihedral: 0.02,
    tailHeight: 0.52,
    tailRoot: 0.46,
    tailTip: 0.18,
    tailSweep: 0.2,
    tailOffset: 0.16,
    tailCant: 0.42,
    engineSpacing: 0,
    nozzleRadius: 0.135,
    nozzleLength: 0.28,
    flameLength: 0.48,
    intakeWidth: 0.22,
    intakeHeight: 0.18,
    intakeDepth: 0.36,
    intakeOffset: 0.28,
    canards: false,
    singleEngine: true
  },
  {
    name: '3. B-2 Spirit',
    type: 'flying_wing',
    span: 2.35,
    centerChord: 1.5,
    tipChord: 0.24,
    sweep: 0.92,
    thickness: 0.07,
    radius: 0.24
  },
  {
    name: '4. B-21 Raider',
    type: 'flying_wing',
    span: 2.0,
    centerChord: 1.32,
    tipChord: 0.22,
    sweep: 0.82,
    thickness: 0.075,
    radius: 0.23
  },
  {
    name: '5. F-15 Eagle',
    length: 3.25,
    radius: 0.26,
    span: 1.62,
    wingRoot: 1.18,
    wingTip: 0.27,
    sweep: 0.45,
    wingThickness: 0.05,
    dihedral: 0.015,
    tailHeight: 0.66,
    tailRoot: 0.58,
    tailTip: 0.22,
    tailSweep: 0.25,
    tailOffset: 0.18,
    tailCant: 0.04,
    engineSpacing: 0.17,
    nozzleRadius: 0.12,
    nozzleLength: 0.32,
    flameLength: 0.6,
    intakeWidth: 0.2,
    intakeHeight: 0.24,
    intakeDepth: 0.4,
    intakeOffset: 0.3,
    canards: false
  },
  {
    name: '6. F-16 Fighting Falcon',
    length: 2.85,
    radius: 0.25,
    span: 1.22,
    wingRoot: 0.98,
    wingTip: 0.2,
    sweep: 0.4,
    wingThickness: 0.042,
    dihedral: 0.03,
    tailHeight: 0.55,
    tailRoot: 0.44,
    tailTip: 0.17,
    tailSweep: 0.22,
    tailOffset: 0,
    tailCant: 0,
    engineSpacing: 0,
    nozzleRadius: 0.12,
    nozzleLength: 0.27,
    flameLength: 0.5,
    intakeWidth: 0.24,
    intakeHeight: 0.2,
    intakeDepth: 0.33,
    intakeOffset: 0.24,
    canards: false,
    singleEngine: true
  },
  {
    name: '7. F/A-18 Super Hornet',
    length: 3.05,
    radius: 0.28,
    span: 1.48,
    wingRoot: 1.08,
    wingTip: 0.28,
    sweep: 0.34,
    wingThickness: 0.048,
    dihedral: 0.02,
    tailHeight: 0.58,
    tailRoot: 0.5,
    tailTip: 0.2,
    tailSweep: 0.18,
    tailOffset: 0.17,
    tailCant: 0.3,
    engineSpacing: 0.16,
    nozzleRadius: 0.115,
    nozzleLength: 0.29,
    flameLength: 0.55,
    intakeWidth: 0.19,
    intakeHeight: 0.22,
    intakeDepth: 0.37,
    intakeOffset: 0.29,
    canards: false
  },
  {
    name: '8. B-1B Lancer',
    length: 3.7,
    radius: 0.3,
    span: 2.0,
    wingRoot: 1.3,
    wingTip: 0.24,
    sweep: 0.78,
    wingThickness: 0.055,
    dihedral: 0.015,
    tailHeight: 0.52,
    tailRoot: 0.48,
    tailTip: 0.2,
    tailSweep: 0.2,
    tailOffset: 0,
    tailCant: 0,
    engineSpacing: 0.2,
    nozzleRadius: 0.13,
    nozzleLength: 0.3,
    flameLength: 0.52,
    intakeWidth: 0.22,
    intakeHeight: 0.24,
    intakeDepth: 0.44,
    intakeOffset: 0.34,
    canards: false
  },
  {
    name: '9. Su-57 Felon',
    length: 3.25,
    radius: 0.28,
    span: 1.68,
    wingRoot: 1.22,
    wingTip: 0.27,
    sweep: 0.52,
    wingThickness: 0.05,
    dihedral: 0.025,
    tailHeight: 0.62,
    tailRoot: 0.56,
    tailTip: 0.22,
    tailSweep: 0.28,
    tailOffset: 0.19,
    tailCant: 0.45,
    engineSpacing: 0.19,
    nozzleRadius: 0.125,
    nozzleLength: 0.33,
    flameLength: 0.62,
    intakeWidth: 0.2,
    intakeHeight: 0.23,
    intakeDepth: 0.42,
    intakeOffset: 0.31,
    canards: false
  },
  {
    name: '10. A-10 Thunderbolt II',
    length: 3.0,
    radius: 0.27,
    span: 1.85,
    wingRoot: 1.25,
    wingTip: 0.34,
    sweep: 0.04,
    wingThickness: 0.06,
    dihedral: 0.01,
    tailHeight: 0.5,
    tailRoot: 0.45,
    tailTip: 0.2,
    tailSweep: 0.1,
    tailOffset: 0.2,
    tailCant: 0,
    engineSpacing: 0.32,
    nozzleRadius: 0.11,
    nozzleLength: 0.26,
    flameLength: 0.35,
    intakeWidth: 0.18,
    intakeHeight: 0.2,
    intakeDepth: 0.3,
    intakeOffset: 0.3,
    canards: false
  }
];

let cam = true;
let stream = null;
let selectedIndex = 0;
let liveryIndex = 0;
let scale = 1;
let tiltX = 0.35;
let yawY = 0.4;
let autoSpin = true;

let activeJet = buildAircraft(FLEET[0]);
scene.add(activeJet);

function updateHUD() {
  document.getElementById('nm').textContent = FLEET[selectedIndex].name;
  document.getElementById('info').textContent = `Scale: ${scale.toFixed(1)}x`;
  document.getElementById('btn-spin').textContent = autoSpin ? 'Spin: ON' : 'Spin: OFF';
  document.getElementById('btn-cam').textContent = cam ? 'Cam: Front' : 'Cam: Rear';
}

function setScale(value) {
  scale = Math.max(0.35, Math.min(2.4, value));
  updateHUD();
}

function resetView() {
  tiltX = 0.35;
  yawY = 0.4;
  scale = 1;
  autoSpin = true;
  updateHUD();
}

function changeJet(direction) {
  scene.remove(activeJet);

  selectedIndex = (selectedIndex + direction + FLEET.length) % FLEET.length;
  activeJet = buildAircraft(FLEET[selectedIndex]);
  scene.add(activeJet);

  updateHUD();
}

function changeLivery() {
  liveryIndex = (liveryIndex + 1) % LIVERIES.length;
  currentLivery = LIVERIES[liveryIndex];

  hullMaterial.color.set(currentLivery.hull);
  hullMaterial.map = makeSkinTexture(currentLivery.skin, currentLivery.line);
  hullMaterial.bumpMap = hullMaterial.map;
  hullMaterial.needsUpdate = true;

  accentMaterial.color.set(currentLivery.accent);
  accentMaterial.map = makeSkinTexture(currentLivery.accent, '#111827');
  accentMaterial.bumpMap = accentMaterial.map;
  accentMaterial.needsUpdate = true;

  exhaustMaterial.color.setHex(currentLivery.glow);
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
  }).catch(() => {});
}

document.getElementById('btn-dec').addEventListener('click', () => setScale(scale - 0.18));
document.getElementById('btn-inc').addEventListener('click', () => setScale(scale + 0.18));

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

document.getElementById('btn-prev').addEventListener('click', () => changeJet(-1));
document.getElementById('btn-next').addEventListener('click', () => changeJet(1));
document.getElementById('btn-liv').addEventListener('click', changeLivery);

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
      setScale(scale * (distance / pinchDistance));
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
    yawY += 0.011;
  }

  activeJet.rotation.set(tiltX, yawY, 0);
  activeJet.scale.setScalar(scale);

  const pulse = 0.82 + Math.sin(Date.now() * 0.02) * 0.22;
  exhaustMaterial.color.setHex(currentLivery.glow).multiplyScalar(pulse);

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
