/* Texture painting and seeded star field, adapted from SOUL PR #3
 * 331706e36fd85998fa8840afa0a76fd9bd699680. No external texture assets. */
import * as THREE from 'three';
import {randgen,clamp} from './space-model.mjs';
export function maakCanvas(w, h, teken) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  teken(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
export const gloedTexture = maakCanvas(256, 256, (g) => {
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  r.addColorStop(0, 'rgba(255,255,255,1)');
  r.addColorStop(0.25, 'rgba(255,240,200,0.55)');
  r.addColorStop(0.6, 'rgba(255,210,130,0.14)');
  r.addColorStop(1, 'rgba(255,200,110,0)');
  g.fillStyle = r; g.fillRect(0, 0, 256, 256);
});
export function planeetTexture(p, seed) {
  return maakCanvas(512, 256, (g) => {
    const rand = randgen(seed);
    const c1 = `rgb(${p.kleur.map(v => Math.round(v * 255)).join(',')})`;
    const c2 = `rgb(${p.kleur2.map(v => Math.round(v * 255)).join(',')})`;
    g.fillStyle = c1; g.fillRect(0, 0, 512, 256);
    if (p.type === 5) { /* gasreus: zachte banden */
      for (let y = 0; y < 256; y += 4) {
        const band = 0.5 + 0.5 * Math.sin(y * 0.11 + Math.sin(y * 0.021) * 2.4);
        g.fillStyle = band > 0.5 ? c2 : c1; g.globalAlpha = 0.35 + band * 0.4;
        g.fillRect(0, y, 512, 4);
      }
      g.globalAlpha = 1;
      if (p.naam === 'Jupiter') {
        const vlek = g.createRadialGradient(350, 158, 4, 350, 158, 44);
        vlek.addColorStop(0, 'rgba(214,84,44,0.95)'); vlek.addColorStop(1, 'rgba(214,84,44,0)');
        g.fillStyle = vlek; g.beginPath(); g.ellipse(350, 158, 52, 30, 0, 0, 7); g.fill();
      }
    } else if (p.type === 3) { /* aarde: zee, land, wolken, poolkappen */
      g.fillStyle = '#1d5fb8'; g.fillRect(0, 0, 512, 256);
      for (let i = 0; i < 46; i++) {
        const x = rand() * 512, y = 38 + rand() * 180, r = 14 + rand() * 46;
        g.fillStyle = rand() < 0.72 ? '#3f9e4d' : '#c9b06a';
        for (let j = 0; j < 7; j++) {
          g.beginPath();
          g.arc(x + (rand() - 0.5) * r * 1.5, y + (rand() - 0.5) * r * 0.8, r * (0.3 + rand() * 0.5), 0, 7);
          g.fill();
        }
      }
      g.fillStyle = 'rgba(255,255,255,0.92)';
      g.fillRect(0, 0, 512, 17); g.fillRect(0, 239, 512, 17);
      for (let i = 0; i < 90; i++) {
        g.fillStyle = `rgba(255,255,255,${0.25 + rand() * 0.5})`;
        g.beginPath(); g.ellipse(rand() * 512, rand() * 256, 18 + rand() * 42, 4 + rand() * 8, 0, 0, 7); g.fill();
      }
    } else { /* rots/ijs: zachte vlekken en kraters */
      for (let i = 0; i < 420; i++) {
        g.fillStyle = rand() < 0.5 ? c2 : c1; g.globalAlpha = 0.10 + rand() * 0.28;
        g.beginPath(); g.arc(rand() * 512, rand() * 256, 3 + rand() * 26, 0, 7); g.fill();
      }
      g.globalAlpha = 1;
      if (p.type === 1 || p.type === 4) for (let i = 0; i < 60; i++) {
        const x = rand() * 512, y = rand() * 256, r = 2 + rand() * 7;
        g.strokeStyle = 'rgba(0,0,0,0.28)'; g.lineWidth = 2;
        g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke();
      }
      if (p.type === 4) { g.fillStyle = 'rgba(255,244,230,0.95)'; g.fillRect(0, 0, 512, 13); g.fillRect(0, 243, 512, 13); }
    }
  });
}
export const ringTexture=maakCanvas(512,64,(g)=>{
  const rnd=randgen(99);for(let x=0;x<512;x++){
    const u=x/511, broad=.54+.22*Math.sin(u*48)+.04*Math.sin(u*76), edge=Math.sin(u*Math.PI)**.45;
    const gap=1-.86*Math.exp(-(((u-.61)/.017)**2))-.38*Math.exp(-(((u-.28)/.014)**2));
    const a=clamp(broad*edge*gap*(.92+.08*rnd()),0,.8);
    g.fillStyle=`rgba(235,211,172,${a.toFixed(3)})`;g.fillRect(x,0,1,64);
  }
});
ringTexture.wrapS=THREE.ClampToEdgeWrapping;

export function sterrenVeld(aantal, straal, seed, grootte = 2.4) {
  const rand = randgen(seed), pos = new Float32Array(aantal * 3), kleur = new Float32Array(aantal * 3);
  const c = new THREE.Color();
  for (let i = 0; i < aantal; i++) {
    const th = rand() * Math.PI * 2, ph = Math.acos(2 * rand() - 1), r = straal * (0.8 + rand() * 0.2);
    pos.set([r * Math.sin(ph) * Math.cos(th),
             r * Math.cos(ph),
             r * Math.sin(ph) * Math.sin(th)], i * 3);
    c.setHSL(rand() < 0.35 ? 0.1 : 0.62, 0.55, 0.72 + rand() * 0.26);
    kleur.set([c.r, c.g, c.b], i * 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(kleur, 3));
  return new THREE.Points(geo, new THREE.PointsMaterial({
    size: grootte, map: gloedTexture, vertexColors: true, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: false, opacity:.72,
  }));
}
