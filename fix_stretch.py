import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(layout="wide")

st.title("3D TEST — VERSION 4")

st.write(
    "If you see a rotating blue cube and the buttons change its color, "
    "Three.js and button events work. Then we can restore the F-15."
)

components.html(
    r"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta name="viewport" content="width=device-width,initial-scale=1">

    <style>
      body {
        margin: 0;
        background: #050a10;
        color: white;
        font-family: sans-serif;
      }

      #box {
        width: 100%;
        height: 70vh;
      }

      #buttons {
        display: flex;
        gap: 10px;
        padding: 10px;
      }

      button {
        flex: 1;
        padding: 12px;
        font-size: 14px;
        border-radius: 8px;
        border: none;
      }
    </style>

    <script type="importmap">
    {
      "imports": {
        "three": "https://unpkg.com/three@0.160.0/build/three.module.js"
      }
    }
    </script>
    </head>

    <body>
    <div id="box"></div>

    <div id="buttons">
      <button id="red">Make Red</button>
      <button id="blue">Make Blue</button>
    </div>

    <script type="module">
    import * as THREE from 'three';

    const container = document.getElementById('box');

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 100);
    camera.position.z = 4;

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(renderer.domElement);

    const geometry = new THREE.BoxGeometry(1.5, 1.5, 1.5);
    const material = new THREE.MeshStandardMaterial({
      color: 0x3b82f6,
      metalness: 0.4,
      roughness: 0.3
    });

    const cube = new THREE.Mesh(geometry, material);
    scene.add(cube);

    scene.add(new THREE.AmbientLight(0xffffff, 0.7));

    const light = new THREE.DirectionalLight(0xffffff, 2);
    light.position.set(3, 4, 5);
    scene.add(light);

    function resize() {
      const width = container.clientWidth;
      const height = container.clientHeight;

      renderer.setSize(width, height);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    }

    window.addEventListener('resize', resize);
    resize();

    document.getElementById('red').addEventListener('click', () => {
      material.color.setHex(0xef4444);
    });

    document.getElementById('blue').addEventListener('click', () => {
      material.color.setHex(0x3b82f6);
    });

    function animate() {
      requestAnimationFrame(animate);

      cube.rotation.x += 0.01;
      cube.rotation.y += 0.012;

      renderer.render(scene, camera);
    }

    animate();
    </script>
    </body>
    </html>
    """,
    height=650,
    scrolling=False
)
