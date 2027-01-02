import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from '../node_modules/meshoptimizer/meshopt_decoder_reference.js';
import * as M from './materials';
import './wereld';
const wacht = (gl: THREE.WebGLRenderer) => { const c = gl.getContext(); c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, new Uint8Array(4)); }; // pas klaar als de tekening echt klaar is
/** laadt een GLB, zet hem in het kamp en meet decoderen en de eerste textuur-upload apart */
async function zet(W: any, url: string, at: number[], yaw: number, scale: number) {
  const t0 = performance.now(), buf = await fetch(url).then(r => r.arrayBuffer()), t1 = performance.now();
  const g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder as never).parseAsync(buf, ''), t2 = performance.now(), group = new THREE.Group(), tex = new Set<THREE.Texture>(); let tri = 0;
  g.scene.updateMatrixWorld(true);
  g.scene.traverse(o => { const q = o as THREE.Mesh; if (!q.isMesh) return; const m = q.material as THREE.MeshStandardMaterial; for (const t of [m.map!, m.normalMap!, m.roughnessMap!]) { t.colorSpace = THREE.NoColorSpace; t.anisotropy = W.low ? 2 : 4; tex.add(t); }
    const s = new THREE.Mesh(q.geometry, M.friendMaterial(W.sh, { color: m.map!, normal: m.normalMap!, orm: m.roughnessMap! }, { sun: { value: W.tex.get('land-zon.webp') }, b: W.uB }, /oog|ogen/i.test(m.name + q.name) ? 1.6 : 1)); s.matrixAutoUpdate = false; s.matrix.copy(q.matrixWorld); s.layers.enable(1); group.add(s); tri += q.geometry.index!.count / 3; });
  const r = new THREE.Mesh(new THREE.PlaneGeometry(3.9, 6.6).rotateX(-Math.PI / 2), M.restMaterial(W.sh)); r.position.y = .03; r.renderOrder = 2; group.add(r);
  group.position.set(at[0], at[1], at[2]); group.rotation.y = yaw; group.scale.setScalar(scale); W.scene.add(group); wacht(W.gl);
  const t3 = performance.now(); let px = 0; const per: number[] = []; for (const t of tex) { const a = performance.now(); W.gl.initTexture(t); wacht(W.gl); per.push(performance.now() - a); const i = t.image as { width: number; height: number }; px += i.width * i.height; }
  const t4 = performance.now(); W.render(0); wacht(W.gl); const t5 = performance.now(); W.render(0); wacht(W.gl); const t6 = performance.now();
  return { group, info: { bytes: buf.byteLength, driehoeken: tri, texturen: tex.size, gpuMB: +(px * 4 * 4 / 3 / 1048576).toFixed(1), ophalen: t1 - t0, uitpakken: t2 - t1, upload: t4 - t3, grootsteTextuur: Math.max(...per), eersteBeeld: t5 - t4, tweedeBeeld: t6 - t5 } };
}
(window as any).Proef = { zet, wacht };
