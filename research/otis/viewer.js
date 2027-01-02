import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
const canvas = document.querySelector("canvas"),
  select = document.querySelector("select");
const r = new T.WebGLRenderer({
  canvas,
  alpha: true,
  antialias: true,
  preserveDrawingBuffer: true,
});
const { camera: config } = await (await fetch("baseline.json")).json();
r.setSize(config.size, config.size, false);
const scene = new T.Scene(),
  camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 2);
scene.add(new T.HemisphereLight(0xfffaff, 0xffdfcd, 1.66));
function key(color, intensity, ...position) {
  const light = new T.DirectionalLight(color, intensity);
  light.position.set(...position);
  scene.add(light);
}
key(0xfff4ea, 1.94, 4, 5, 5);
key(0xffdfc6, 3.4, -2, 4, -4);
key(0xeaf4ff, 0.67, -4, 1, 2);
let yaw = 0,
  model,
  focus = false;
function draw(angle) {
  yaw = angle;
  const t = (angle * Math.PI) / 180;
  const target = new T.Vector3(
    ...(focus ? [-10, 150, 12] : config.target),
  ).multiplyScalar(0.001);
  const span = (focus ? 136 : config.orthoSpan) / 2000;
  Object.assign(camera, { left: -span, right: span, top: span, bottom: -span });
  camera.position.set(Math.sin(t), 0, Math.cos(t)).add(target);
  camera.lookAt(target);
  camera.updateProjectionMatrix();
  r.render(scene, camera);
}
async function load(name) {
  const gltf = await new GLTFLoader().loadAsync(name + ".glb");
  if (model) {
    scene.remove(model);
    model.traverse((o) => {
      if (o.isMesh) {
        o.geometry.dispose();
        o.material.map?.dispose();
        o.material.dispose();
      }
    });
  }
  model = gltf.scene;
  if (name === "trellis") {
    model.scale.setScalar(0.64);
    model.position.set(-0.026, 0, 0.02);
  }
  scene.add(model);
  draw(yaw);
  document.querySelector("#upright").checked = false;
  canvas.dataset.model = name;
  canvas.dataset.stats = JSON.stringify({
    calls: r.info.render.calls,
    triangles: r.info.render.triangles,
    textures: r.info.memory.textures,
  });
}
select.onchange = () => load(select.value);
for (const b of document.querySelectorAll("[data-turn]"))
  b.onclick = () => {
    focus = false;
    draw(+b.dataset.turn);
  };
document.querySelector("#face").onclick = () => {
  focus = true;
  draw(0);
};
canvas.onpointerdown = (e) => canvas.setPointerCapture(e.pointerId);
canvas.onpointermove = (e) => {
  if (canvas.hasPointerCapture(e.pointerId)) draw(yaw - e.movementX * 0.5);
};
await load(location.search === "?trellis" ? "trellis" : select.value);

// A second pose, independent of the camera. Undo only the measured head tilt
// and offset with a smooth neck transition, leaving paws and tail stationary.
function straighten(active) {
  if (!model || canvas.dataset.model === "trellis") return;
  const local = new T.Vector3(),
    original = new T.Vector3();
  const undo = new T.Quaternion()
    .setFromEuler(
      new T.Euler(0, (-9 * Math.PI) / 180, (15 * Math.PI) / 180, "YZX"),
    )
    .invert();
  const origin = new T.Vector3(-0.0077, 0.150, 0.003),
    neutral = new T.Vector3(0, 0.150, 0.003);
  model.traverse((o) => {
    if (!o.isMesh) return;
    const g = o.geometry,
      p = g.attributes.position,
      n = g.attributes.normal;
    if (!g.userData.rest) g.userData.rest = [p.clone(), n.clone()];
    const [rest, normals] = g.userData.rest;
    for (let i = 0; i < p.count; i++) {
      original.fromBufferAttribute(rest, i);
      const w = active ? T.MathUtils.smoothstep(original.y, 0.08, 0.127) : 0;
      local.copy(original).sub(origin).applyQuaternion(undo).add(neutral);
      original.lerp(local, w);
      p.setXYZ(i, original.x, original.y, original.z);
      original.fromBufferAttribute(normals, i);
      original.lerp(local.copy(original).applyQuaternion(undo), w).normalize();
      n.setXYZ(i, original.x, original.y, original.z);
    }
    p.needsUpdate = n.needsUpdate = true;
    g.computeBoundingSphere();
  });
  draw(yaw);
}
document.querySelector("#upright").onchange = (e) =>
  straighten(e.target.checked);
