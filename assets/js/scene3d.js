/* Prime Edge — product scenes (three.js, local copy)
   Every <canvas data-model="..." data-mode="..."> on a page becomes a live 3D view.
   models: mnvr | dms | adas | bus
   modes : hero  (auto-rotate, follows the pointer, assembles on load)
           stage (inside .stage — parts separate as the visitor scrolls)
           spin  (rotates; drag to turn, hover to open slightly, click to explode)
           still (one frame, used to export product images)                       */

import * as THREE from "../vendor/three/three.module.min.js";
import { RoomEnvironment } from "../vendor/three/addons/RoomEnvironment.js";
import { RoundedBoxGeometry } from "../vendor/three/addons/RoundedBoxGeometry.js";

const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const easeInOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const PI = Math.PI;

/* ------------------------------------------------------------------ materials */
function makeMaterials() {
  const std = (o) => new THREE.MeshStandardMaterial(o);
  const phys = (o) => new THREE.MeshPhysicalMaterial(o);
  return {
    anod: std({ color: 0x272d36, metalness: 0.72, roughness: 0.36 }),
    anodDark: std({ color: 0x1a1f26, metalness: 0.65, roughness: 0.45 }),
    alu: std({ color: 0xaab3bd, metalness: 0.92, roughness: 0.28 }),
    aluSoft: std({ color: 0x8a939e, metalness: 0.8, roughness: 0.4 }),
    black: std({ color: 0x131519, metalness: 0.15, roughness: 0.48 }),
    matte: std({ color: 0x0a0b0e, metalness: 0, roughness: 0.92 }),
    grey: std({ color: 0x3b414a, metalness: 0.25, roughness: 0.45 }),
    slate: std({ color: 0x5f6670, metalness: 0.25, roughness: 0.42 }),
    light: std({ color: 0xd5dae1, metalness: 0.05, roughness: 0.5 }),
    glass: phys({ color: 0x040507, metalness: 0.2, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.03 }),
    lens: phys({ color: 0x0c2a4e, metalness: 0.5, roughness: 0.04, clearcoat: 1, emissive: 0x0a3d6e, emissiveIntensity: 0.6 }),
    ir: std({ color: 0x2a0509, metalness: 0.3, roughness: 0.2, emissive: 0x3a000c, emissiveIntensity: 0.8 }),
    pcb: std({ color: 0x0e6a40, metalness: 0.25, roughness: 0.42 }),
    chip: std({ color: 0x16171b, metalness: 0.35, roughness: 0.36 }),
    gold: std({ color: 0xd4ae55, metalness: 1, roughness: 0.28 }),
    pad: std({ color: 0xff7a1a, metalness: 0, roughness: 0.7 }),
    tape: phys({ color: 0x9aa6b2, metalness: 0, roughness: 0.6, transparent: true, opacity: 0.45 }),
    ledCyan: std({ color: 0x02202c, emissive: 0x2bd0ff, emissiveIntensity: 2.4 }),
    ledGreen: std({ color: 0x02160e, emissive: 0x3ee6a8, emissiveIntensity: 2.2 }),
    ledAmber: std({ color: 0x1c1203, emissive: 0xffb547, emissiveIntensity: 2.2 }),
    ledRed: std({ color: 0x1c0306, emissive: 0xff4d5e, emissiveIntensity: 2 }),
    ledWhite: std({ color: 0x222222, emissive: 0xeaf6ff, emissiveIntensity: 2.4 }),
    paint: phys({ color: 0xf1f4f8, metalness: 0.12, roughness: 0.32, clearcoat: 0.9, clearcoatRoughness: 0.15 }),
    livery: phys({ color: 0x0a63b6, metalness: 0.3, roughness: 0.35, clearcoat: 0.8 }),
    accent: std({ color: 0x05202e, emissive: 0x00adef, emissiveIntensity: 1.8 }),
    tint: phys({ color: 0x0b1622, metalness: 0.5, roughness: 0.06, clearcoat: 1 }),
    rubber: std({ color: 0x111215, metalness: 0, roughness: 0.85 })
  };
}

/* ------------------------------------------------------------------ geometry helpers */
const mesh = (g, m) => new THREE.Mesh(g, m);
const rbox = (w, h, d, r, m, seg = 3) => mesh(new RoundedBoxGeometry(w, h, d, seg, Math.max(0.002, Math.min(r, Math.min(w, h, d) / 2 - 0.002))), m);
const box = (w, h, d, m) => mesh(new THREE.BoxGeometry(w, h, d), m);
const cyl = (r1, r2, h, m, seg = 40) => mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m);
function at(o, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; }
function group(...kids) { const g = new THREE.Group(); kids.flat().forEach((k) => g.add(k)); return g; }
function chamfer(PathType, w, h, c) {
  const s = new PathType(); const x = w / 2, y = h / 2;
  s.moveTo(-x + c, -y); s.lineTo(x - c, -y); s.lineTo(x, -y + c); s.lineTo(x, y - c);
  s.lineTo(x - c, y); s.lineTo(-x + c, y); s.lineTo(-x, y - c); s.lineTo(-x, -y + c); s.closePath();
  return s;
}
function extrude(shape, depth, m, bevel = 0.012) {
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 2, curveSegments: 40 });
  g.translate(0, 0, -depth / 2);
  return mesh(g, m);
}
function radialTexture(stops, size = 256) {
  const c = document.createElement("canvas"); c.width = c.height = size;
  const x = c.getContext("2d"); const g = x.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  stops.forEach(([o, col]) => g.addColorStop(o, col));
  x.fillStyle = g; x.fillRect(0, 0, size, size);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

/* ------------------------------------------------------------------ model base */
class Model {
  constructor() {
    this.root = new THREE.Group();
    this.parts = []; this.labels = [];
    this.yaw = 0; this.pitch = 0.38; this.pad = 1; this.isScene = false; this.stageYaw = [-0.25, 1.15];
  }
  part(obj, off) { obj.userData.base = obj.position.clone(); obj.userData.off = new THREE.Vector3(...off); this.root.add(obj); this.parts.push(obj); return obj; }
  label(obj, text, anchor) { this.labels.push({ obj, text, anchor: new THREE.Vector3(...anchor) }); }
  explode(t) { for (const p of this.parts) p.position.copy(p.userData.base).addScaledVector(p.userData.off, t); }
  labelPos(l, t, out) { return out.copy(l.anchor).addScaledVector(l.obj.userData.off, t); }
  labelOn(l, te) { return te > 0.62; }
  update() {}
}

/* ------------------------------------------------------------------ MNVR — on-board unit */
function buildMNVR(M) {
  const m = new Model(); m.yaw = -0.62; m.pitch = 0.42;
  const W = 2.6, D = 2.0;

  const base = group(at(rbox(W, 0.5, D, 0.07, M.anod), 0, -0.11, 0), at(box(W - 0.3, 0.02, D - 0.3, M.anodDark), 0, -0.37, 0));
  m.part(base, [0, -1.0, 0]);

  for (const s of [-1, 1]) {
    const ear = group(at(rbox(0.44, 0.05, 1.5, 0.02, M.alu), s * 1.5, -0.335, 0));
    for (const z of [-0.48, 0.48]) ear.add(at(rbox(0.22, 0.056, 0.11, 0.05, M.matte), s * 1.54, -0.335, z));
    m.part(ear, [s * 0.7, -1.0, 0]);
  }

  const board = group(at(box(2.4, 0.035, 1.78, M.pcb), 0, 0.08, 0));
  board.add(at(box(0.38, 0.04, 0.38, M.chip), -0.35, 0.117, -0.15));
  board.add(at(box(0.44, 0.03, 0.44, M.alu), -0.35, 0.152, -0.15));
  for (let i = 0; i < 7; i++) board.add(at(box(0.025, 0.06, 0.44, M.alu), -0.53 + i * 0.06, 0.197, -0.15));
  for (const x of [0.15, 0.38]) for (const z of [-0.42, -0.22]) board.add(at(box(0.18, 0.025, 0.11, M.chip), x, 0.11, z));
  for (const [x, z] of [[-0.85, 0.45], [0.05, 0.5]]) board.add(at(box(0.5, 0.03, 0.32, M.aluSoft), x, 0.113, z));
  for (let i = 0; i < 5; i++) board.add(at(cyl(0.045, 0.045, 0.1, M.alu, 24), 0.82 + (i % 3) * 0.11, 0.148, -0.5 + Math.floor(i / 3) * 0.12));
  for (let i = 0; i < 3; i++) board.add(at(box(0.12, 0.07, 0.12, M.grey), 1.05, 0.13, -0.2 + i * 0.15));
  for (let i = 0; i < 5; i++) board.add(at(box(0.24, 0.09, 0.1, M.black), -0.95 + i * 0.3, 0.14, -0.82));
  board.add(at(box(0.3, 0.06, 0.1, M.black), 0.62, 0.125, 0.82));
  m.part(board, [0, 0.62, 0]);

  const lid = group(at(rbox(W, 0.12, D, 0.05, M.anod), 0, 0.2, 0));
  for (let i = 0; i < 9; i++) lid.add(at(rbox(0.055, 0.2, 1.62, 0.02, M.anod), -1.0 + i * 0.25, 0.36, -0.12));
  lid.add(at(box(0.62, 0.012, 0.16, M.alu), 0, 0.266, 0.84));
  lid.add(at(box(0.44, 0.008, 0.02, M.accent), 0, 0.274, 0.84));
  m.part(lid, [0, 1.35, 0]);

  const tray = group(at(rbox(0.98, 0.25, 1.3, 0.03, M.alu), 0.62, -0.2, 0.32));
  tray.add(at(box(1.0, 0.27, 0.04, M.black), 0.62, -0.2, 0.98));
  tray.add(at(rbox(0.46, 0.05, 0.05, 0.02, M.aluSoft), 0.5, -0.2, 1.02));
  tray.add(at(cyl(0.035, 0.035, 0.04, M.alu, 24), 0.98, -0.2, 1.01, PI / 2));
  m.part(tray, [0, -0.55, 1.5]);

  const front = group(at(rbox(W, 0.6, 0.07, 0.025, M.black), 0, -0.11, 1.035));
  front.add(at(rbox(1.06, 0.34, 0.014, 0.01, M.grey), 0.62, -0.2, 1.075));
  front.add(at(cyl(0.04, 0.04, 0.03, M.alu, 24), 1.04, -0.2, 1.088, PI / 2));
  [M.ledGreen, M.ledCyan, M.ledCyan, M.ledAmber, M.ledRed].forEach((mat, i) => front.add(at(box(0.055, 0.024, 0.012, mat), -1.1 + i * 0.11, 0.08, 1.075)));
  front.add(at(box(0.8, 0.012, 0.008, M.accent), -0.72, -0.02, 1.075));
  front.add(at(box(0.12, 0.045, 0.012, M.matte), -0.95, -0.22, 1.075));
  front.add(at(box(0.16, 0.02, 0.012, M.matte), -0.72, -0.22, 1.075));
  front.add(at(box(0.34, 0.07, 0.008, M.alu), -0.25, 0.08, 1.074));
  m.part(front, [0, 0, 0.75]);

  const rear = group(at(rbox(W, 0.6, 0.06, 0.025, M.black), 0, -0.11, -1.03));
  for (let i = 0; i < 6; i++) {
    const x = -1.05 + i * 0.24;
    rear.add(at(cyl(0.075, 0.075, 0.14, M.alu, 32), x, -0.14, -1.1, PI / 2));
    rear.add(at(cyl(0.05, 0.05, 0.145, M.matte, 24), x, -0.14, -1.1, PI / 2));
  }
  for (const x of [0.48, 0.68]) rear.add(at(box(0.15, 0.12, 0.08, M.chip), x, -0.14, -1.08));
  for (const x of [0.9, 1.0, 1.1]) rear.add(at(cyl(0.032, 0.032, 0.12, M.gold, 20), x, 0.04, -1.1, PI / 2));
  rear.add(at(cyl(0.09, 0.09, 0.12, M.black, 32), 1.0, -0.22, -1.1, PI / 2));
  rear.add(at(cyl(0.095, 0.095, 0.02, M.ledRed, 32), 1.0, -0.22, -1.12, PI / 2));
  m.part(rear, [0, 0.2, -1.1]);

  m.label(lid, "Rugged metal enclosure", [1.0, 0.46, -0.3]);
  m.label(board, "Edge processing core", [-0.35, 0.22, -0.15]);
  m.label(tray, "Lockable removable storage", [0.62, -0.075, 0.6]);
  m.label(front, "Status panel & controls", [-0.95, 0.08, 1.07]);
  m.label(rear, "Camera, network & vehicle I/O", [1.1, 0.04, -1.14]);
  return m;
}

/* ------------------------------------------------------------------ DMS — driver monitoring camera */
function buildDMS(M) {
  const m = new Model(); m.yaw = 0.62; m.pitch = 0.2; m.stageYaw = [-0.2, 0.5];
  const hy = 0.55;

  const ws = chamfer(THREE.Shape, 1.1, 0.6, 0.12);
  ws.holes.push(new THREE.Path().absarc(0, 0, 0.115, 0, PI * 2, true));
  const win = group(at(extrude(ws, 0.02, M.glass, 0.004), 0, hy, 0.53));
  m.part(win, [0, 0, 1.3]);

  const bs = chamfer(THREE.Shape, 1.26, 0.81, 0.17);
  bs.holes.push(chamfer(THREE.Path, 1.1, 0.6, 0.12));
  const bezel = group(at(extrude(bs, 0.14, M.slate, 0.012), 0, hy, 0.46), at(box(0.16, 0.03, 0.06, M.grey), 0, hy + 0.405, 0.5));
  m.part(bezel, [0, 0, 0.98]);

  const sb = group(at(rbox(1.02, 0.58, 0.03, 0.02, M.pcb), 0, hy, 0.36));
  sb.add(at(cyl(0.125, 0.13, 0.16, M.black), 0, hy, 0.45, PI / 2));
  sb.add(at(cyl(0.095, 0.095, 0.02, M.lens), 0, hy, 0.535, PI / 2));
  sb.add(at(mesh(new THREE.TorusGeometry(0.105, 0.012, 12, 48), M.alu), 0, hy, 0.535));
  for (const s of [-1, 1]) {
    sb.add(at(cyl(0.05, 0.05, 0.12, M.black, 24), s * 0.33, hy, 0.42, PI / 2));
    sb.add(at(cyl(0.035, 0.035, 0.012, M.ir, 24), s * 0.33, hy, 0.486, PI / 2));
  }
  m.part(sb, [0, 0, 0.66]);

  const mb = group(at(rbox(1.02, 0.6, 0.03, 0.02, M.pcb), 0, hy, 0.2));
  mb.add(at(box(0.3, 0.3, 0.04, M.chip), 0, hy, 0.165));
  for (const y of [0.12, -0.12]) mb.add(at(box(0.18, 0.12, 0.03, M.chip), 0.32, hy + y, 0.17));
  for (let i = 0; i < 4; i++) mb.add(at(box(0.05, 0.05, 0.03, M.grey), -0.38, hy - 0.18 + i * 0.12, 0.17));
  m.part(mb, [0, 0, 0.36]);

  const rb = group(at(rbox(1.02, 0.6, 0.03, 0.02, M.pcb), 0, hy, 0.06));
  rb.add(at(box(0.3, 0.14, 0.08, M.black), -0.2, hy - 0.18, 0.01));
  for (let i = 0; i < 3; i++) rb.add(at(cyl(0.04, 0.04, 0.09, M.alu, 20), 0.15 + i * 0.1, hy + 0.12, 0.0, PI / 2));
  rb.add(at(box(0.16, 0.16, 0.03, M.chip), 0.25, hy - 0.14, 0.03));
  m.part(rb, [0, 0, 0.08]);

  const sh = group(at(rbox(1.26, 0.81, 0.88, 0.07, M.alu), 0, hy, -0.06), at(box(0.2, 0.2, 0.02, M.pad), 0, hy, 0.39));
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) sh.add(at(box(0.02, 0.6, 0.035, M.alu), s * 0.64, hy, -0.4 + i * 0.12));
  sh.add(at(cyl(0.06, 0.06, 0.12, M.black, 24), 0.3, hy - 0.46, -0.35));
  const cable = new THREE.CatmullRomCurve3([new THREE.Vector3(0.3, hy - 0.5, -0.35), new THREE.Vector3(0.32, hy - 0.75, -0.45), new THREE.Vector3(0.4, hy - 0.9, -0.75), new THREE.Vector3(0.45, hy - 0.95, -1.05)]);
  sh.add(mesh(new THREE.TubeGeometry(cable, 32, 0.035, 12, false), M.rubber));
  sh.add(at(cyl(0.07, 0.07, 0.26, M.black, 24), 0.45, hy - 0.95, -1.15, PI / 2));
  m.part(sh, [0, 0, -0.45]);

  const br = group(
    at(box(0.34, 0.12, 0.34, M.black), 0, hy - 0.465, -0.05),
    at(cyl(0.055, 0.055, 0.46, M.alu, 24), 0, hy - 0.47, -0.05, 0, 0, PI / 2),
    at(rbox(0.24, 0.9, 0.24, 0.03, M.slate), 0, hy - 0.975, -0.05),
    at(rbox(1.2, 0.13, 0.9, 0.04, M.slate), 0, hy - 1.49, -0.05)
  );
  for (const z of [-0.22, 0.22]) br.add(at(rbox(0.42, 0.136, 0.075, 0.035, M.matte), 0, hy - 1.49, -0.05 + z));
  m.part(br, [0, -0.7, -0.15]);

  m.label(sb, "Driver-facing camera & infrared", [0, hy, 0.55]);
  m.label(mb, "On-device AI processing", [0.2, hy + 0.2, 0.17]);
  m.label(sh, "Heat-managed metal shell", [0.64, hy + 0.2, -0.25]);
  m.label(br, "Compact dashboard mount", [0.5, hy - 1.43, 0.3]);
  return m;
}

/* ------------------------------------------------------------------ ADAS — windshield camera */
function buildADAS(M) {
  const m = new Model(); m.yaw = 0.95; m.pitch = 0.14;
  const tilt = -Math.atan(0.34 / 1.96); // face leans back like the windshield
  const facePoint = (y, ahead = 0) => new THREE.Vector3(0, y * Math.cos(tilt), 0.28 - y * 0.34 / 1.96 + ahead);

  const prof = new THREE.Shape();
  prof.moveTo(-0.3, -0.98); prof.lineTo(0.45, -0.98); prof.lineTo(0.11, 0.98); prof.lineTo(-0.3, 0.98); prof.closePath();
  const g = new THREE.ExtrudeGeometry(prof, { depth: 1.34, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 3 });
  g.translate(0, 0, -0.67); g.rotateY(-PI / 2);
  const shell = group(mesh(g, M.black));
  const keyhole = mesh(new THREE.RingGeometry(0.15, 0.22, 48), M.matte);
  keyhole.rotation.x = tilt; keyhole.position.copy(facePoint(0.6 / Math.cos(tilt), 0.033));
  shell.add(keyhole);
  const glow = mesh(new THREE.TorusGeometry(0.2, 0.01, 8, 64), M.accent);
  glow.rotation.x = tilt; glow.position.copy(facePoint(0.6 / Math.cos(tilt), 0.04));
  shell.add(glow);
  const tz = new THREE.Shape(); tz.moveTo(-0.17, 0.5); tz.lineTo(0.17, 0.5); tz.lineTo(0.56, -0.88); tz.lineTo(-0.56, -0.88); tz.closePath();
  const shield = extrude(tz, 0.015, M.matte, 0);
  shield.rotation.x = tilt; shield.position.copy(facePoint(0, 0.04));
  shell.add(shield);
  m.part(shell, [0, 0, 1.5]);

  const ring = chamfer(THREE.Shape, 1.36, 1.9, 0.12);
  ring.holes.push(chamfer(THREE.Path, 1.24, 1.78, 0.1));
  const tape = extrude(ring, 0.02, M.tape, 0);
  tape.rotation.x = tilt; tape.position.copy(facePoint(0, 0.06));
  const tapeG = m.part(group(tape), [0, 0, 2.1]);

  const lens = group(
    at(cyl(0.13, 0.15, 0.36, M.black), 0, 0.6, 0.07, PI / 2),
    at(cyl(0.1, 0.1, 0.02, M.lens), 0, 0.6, 0.25, PI / 2),
    at(mesh(new THREE.TorusGeometry(0.11, 0.014, 12, 48), M.alu), 0, 0.6, 0.25),
    at(box(0.5, 0.42, 0.06, M.grey), 0, 0.6, -0.08)
  );
  m.part(lens, [0, 0, 0.95]);

  const sensor = group(at(rbox(0.72, 0.62, 0.03, 0.02, M.pcb), 0, 0.6, -0.14), at(box(0.22, 0.22, 0.03, M.chip), 0, 0.6, -0.12));
  sensor.add(at(rbox(1.1, 0.8, 0.03, 0.02, M.pcb), 0, -0.4, -0.14));
  for (let i = 0; i < 4; i++) sensor.add(at(box(0.12, 0.12, 0.06, M.grey), -0.35 + i * 0.22, -0.55, -0.1));
  sensor.add(at(box(0.3, 0.14, 0.06, M.black), 0.25, -0.2, -0.1));
  m.part(sensor, [0, 0, 0.55]);

  const main = group(at(rbox(1.2, 1.7, 0.03, 0.02, M.pcb), 0, 0, -0.2), at(box(0.34, 0.34, 0.04, M.chip), 0, 0.1, -0.23));
  for (const [x, y] of [[-0.35, 0.45], [0.35, 0.45], [-0.35, -0.3], [0.35, -0.3]]) main.add(at(box(0.2, 0.14, 0.03, M.chip), x, y, -0.225));
  m.part(main, [0, 0, 0.2]);

  const spreader = group(at(rbox(1.25, 1.8, 0.03, 0.02, M.alu), 0, 0, -0.26), at(box(0.3, 0.3, 0.015, M.pad), 0, 0.1, -0.24));
  m.part(spreader, [0, 0, -0.2]);

  const rear = group(at(rbox(1.4, 1.96, 0.15, 0.06, M.light), 0, 0, -0.375));
  for (let i = 0; i < 5; i++) rear.add(at(rbox(0.62, 0.035, 0.02, 0.015, M.black), 0, 0.62 - i * 0.09, -0.452));
  rear.add(at(box(0.42, 0.26, 0.01, M.alu), 0.08, -0.2, -0.452));
  rear.add(at(cyl(0.05, 0.05, 0.02, M.grey, 24), 0.4, -0.55, -0.455, PI / 2));
  rear.add(at(cyl(0.07, 0.07, 0.15, M.black, 24), 0.35, -1.04, -0.37));
  const cable = new THREE.CatmullRomCurve3([new THREE.Vector3(0.35, -1.1, -0.37), new THREE.Vector3(0.38, -1.35, -0.5), new THREE.Vector3(0.5, -1.5, -0.85), new THREE.Vector3(0.55, -1.55, -1.1)]);
  rear.add(mesh(new THREE.TubeGeometry(cable, 32, 0.04, 12, false), M.rubber));
  rear.add(at(cyl(0.085, 0.085, 0.3, M.black, 24), 0.55, -1.55, -1.25, PI / 2));
  m.part(rear, [0, 0, -0.65]);

  m.label(tapeG, "Windshield mount", [0.62, -0.75, 0.5]);
  m.label(shell, "Glare-shielded optics", [0, -0.4, 0.4]);
  m.label(lens, "Forward road camera", [0, 0.6, 0.26]);
  m.label(main, "Edge AI processor", [0.4, -0.6, -0.22]);
  m.label(rear, "Sun-reflective rear cover", [0.5, 0.45, -0.46]);
  return m;
}

/* ------------------------------------------------------------------ Bus with 360° camera coverage */
function buildBus(M) {
  const m = new Model(); m.yaw = -0.72; m.pitch = 0.5; m.isScene = true; m.pad = 0.92;
  const L = 4.4, Wd = 1.0;
  const bus = group(
    at(rbox(Wd, 0.95, L, 0.12, M.paint), 0, 0.64, 0),
    at(box(Wd + 0.01, 0.14, L - 0.25, M.black), 0, 0.24, 0),
    at(box(Wd + 0.012, 0.36, 3.5, M.tint), 0, 0.83, -0.2),
    at(box(0.92, 0.6, 0.02, M.tint), 0, 0.77, L / 2 + 0.004, -0.05),
    at(box(0.8, 0.3, 0.02, M.tint), 0, 0.9, -L / 2 - 0.004),
    at(box(Wd + 0.014, 0.07, L - 0.3, M.livery), 0, 0.56, 0),
    at(box(Wd + 0.016, 0.018, L - 0.3, M.accent), 0, 0.605, 0),
    at(box(0.95, 0.12, 0.02, M.livery), 0, 0.38, L / 2 + 0.006),
    at(box(0.66, 0.09, 0.02, M.ledAmber), 0, 1.03, L / 2 + 0.008),
    at(rbox(0.72, 0.14, 1.1, 0.05, M.light), 0, 1.18, 0.3),
    at(cyl(0.07, 0.08, 0.04, M.black, 24), 0, 1.135, -0.9)
  );
  for (let z = -1.85; z < 1.6; z += 0.5) bus.add(at(box(Wd + 0.016, 0.36, 0.04, M.paint), 0, 0.83, z));
  for (const x of [-0.32, 0.32]) bus.add(at(box(0.16, 0.06, 0.02, M.ledWhite), x, 0.34, L / 2 + 0.01));
  for (const x of [-0.4, 0.4]) bus.add(at(box(0.1, 0.16, 0.02, M.ledRed), x, 0.42, -L / 2 - 0.01));
  for (const z of [1.55, 0.1]) bus.add(at(box(0.02, 0.66, 0.42, M.tint), Wd / 2 + 0.008, 0.54, z));
  for (const x of [-0.46, 0.46]) for (const z of [-1.4, 1.4]) {
    bus.add(at(cyl(0.21, 0.21, 0.16, M.rubber, 32), x, 0.21, z, 0, 0, PI / 2));
    bus.add(at(cyl(0.12, 0.12, 0.165, M.alu, 24), x, 0.21, z, 0, 0, PI / 2));
  }
  for (const s of [-1, 1]) {
    bus.add(at(box(0.18, 0.035, 0.035, M.black), s * 0.58, 0.98, 2.1));
    bus.add(at(rbox(0.05, 0.24, 0.12, 0.02, M.black), s * 0.67, 0.86, 2.12));
  }
  const camPos = [[0, 1.1, L / 2 + 0.04, 0], [0, 1.1, -L / 2 - 0.04, PI], [-0.56, 1.0, 1.9, -PI / 2], [0.56, 1.0, 1.9, PI / 2]];
  for (const [x, y, z, ry] of camPos) {
    const pod = group(rbox(0.1, 0.08, 0.1, 0.025, M.black), at(cyl(0.028, 0.028, 0.02, M.lens, 20), 0, 0, 0.055, PI / 2));
    bus.add(at(pod, x, y, z, 0, ry));
  }
  m.part(bus, [0, 0, 0]);

  // ground
  const gc = document.createElement("canvas"); gc.width = gc.height = 1024;
  const gx = gc.getContext("2d");
  gx.strokeStyle = "rgba(67,202,255,0.35)"; gx.lineWidth = 1.5;
  for (let i = 0; i <= 1024; i += 46) { gx.beginPath(); gx.moveTo(i, 0); gx.lineTo(i, 1024); gx.stroke(); gx.beginPath(); gx.moveTo(0, i); gx.lineTo(1024, i); gx.stroke(); }
  gx.globalCompositeOperation = "destination-in";
  const gg = gx.createRadialGradient(512, 512, 60, 512, 512, 512); gg.addColorStop(0, "rgba(0,0,0,1)"); gg.addColorStop(1, "rgba(0,0,0,0)");
  gx.fillStyle = gg; gx.fillRect(0, 0, 1024, 1024);
  const gtex = new THREE.CanvasTexture(gc); gtex.colorSpace = THREE.SRGBColorSpace;
  const ground = mesh(new THREE.PlaneGeometry(11, 11), new THREE.MeshBasicMaterial({ map: gtex, transparent: true, depthWrite: false, opacity: 0.55 }));
  ground.rotation.x = -PI / 2; ground.userData.noFit = true; m.root.add(ground);
  const shade = mesh(new THREE.PlaneGeometry(1.9, 5.6), new THREE.MeshBasicMaterial({ map: radialTexture([[0, "rgba(0,0,0,0.75)"], [1, "rgba(0,0,0,0)"]]), transparent: true, depthWrite: false }));
  shade.rotation.x = -PI / 2; shade.position.y = 0.005; shade.userData.noFit = true; m.root.add(shade);

  // coverage fans
  const fanTex = radialTexture([[0, "rgba(255,255,255,0.75)"], [0.55, "rgba(255,255,255,0.32)"], [1, "rgba(255,255,255,0)"]]);
  const fanDefs = [
    { c: [0, 0.012, L / 2], r: 1.6, dir: -PI / 2, span: PI * 1.04, col: 0x2bd0ff, label: "Front view", lp: [0, 0, L / 2 + 1.2] },
    { c: [-Wd / 2, 0.014, 0], r: 2.35, dir: PI, span: PI * 1.04, col: 0x3d8bff, label: "Left blind spot", lp: [-1.75, 0, 0.2] },
    { c: [Wd / 2, 0.016, 0], r: 2.35, dir: 0, span: PI * 1.04, col: 0x3d8bff, label: "Right blind spot", lp: [1.75, 0, 0.2] },
    { c: [0, 0.018, -L / 2], r: 1.6, dir: PI / 2, span: PI * 1.04, col: 0x8c84e8, label: "Rear view", lp: [0, 0, -L / 2 - 1.15] }
  ];
  m.fans = fanDefs.map((f) => {
    const geo = new THREE.CircleGeometry(1, 64, f.dir - f.span / 2, f.span);
    const fan = mesh(geo, new THREE.MeshBasicMaterial({ color: f.col, map: fanTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.85, toneMapped: false }));
    fan.rotation.x = -PI / 2; fan.position.set(...f.c); fan.scale.setScalar(0.001); fan.userData.noFit = true;
    const edge = mesh(new THREE.RingGeometry(0.985, 1, 64, 1, f.dir - f.span / 2, f.span), new THREE.MeshBasicMaterial({ color: f.col, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.9, side: THREE.DoubleSide, toneMapped: false }));
    edge.position.z = 0.001; fan.add(edge);
    m.root.add(fan);
    return { fan, def: f };
  });
  const ring = mesh(new THREE.RingGeometry(3.86, 3.9, 160), new THREE.MeshBasicMaterial({ color: 0x43caff, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false }));
  ring.rotation.x = -PI / 2; ring.position.y = 0.02; ring.scale.x = 0.78; ring.userData.noFit = true; m.root.add(ring); m.ring = ring;
  const ticks = new THREE.Group();
  for (let i = 0; i < 72; i++) {
    const t = mesh(new THREE.PlaneGeometry(0.02, i % 6 === 0 ? 0.22 : 0.1), ring.material);
    const a = (i / 72) * PI * 2; const ex = Math.cos(a) * 4.05 * 0.78, ez = Math.sin(a) * 4.05;
    t.position.set(ex, 0.021, ez); t.rotation.set(-PI / 2, 0, -Math.atan2(ez, ex) + PI / 2); t.userData.noFit = true; ticks.add(t);
  }
  m.root.add(ticks);

  // signal rings above the roof antenna
  m.signals = [0, 1, 2].map((i) => {
    const s = mesh(new THREE.TorusGeometry(0.22, 0.01, 8, 64), new THREE.MeshBasicMaterial({ color: 0x43caff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    s.rotation.x = PI / 2; s.position.set(0, 1.2, -0.9); s.userData.noFit = true; s.userData.phase = i / 3; m.root.add(s); return s;
  });

  m.fitRadius = 3.1; m.fitCenterY = 0.45;
  fanDefs.forEach((f, i) => m.labels.push({ obj: bus, text: f.label, anchor: new THREE.Vector3(...f.lp), fan: i }));
  m.labels.push({ obj: bus, text: "Stitched 360° bird's-eye view", anchor: new THREE.Vector3(2.15, 0, -2.6), ring: true });

  m.explode = () => {};
  m.labelPos = (l, t, out) => out.copy(l.anchor);
  m.labelOn = (l) => (l.ring ? m.ring.material.opacity > 0.5 : m.fans[l.fan].fan.scale.x > m.fans[l.fan].def.r * 0.7);
  m.update = (time, p, mode) => {
    let k;
    if (mode === "stage") {
      k = [smooth(0.04, 0.26, p), smooth(0.28, 0.5, p), smooth(0.28, 0.5, p), smooth(0.52, 0.72, p)];
      m.ring.material.opacity = smooth(0.74, 0.9, p) * 0.9;
    } else {
      const intro = m.intro ?? 1;
      k = [smooth(0, 0.4, intro), smooth(0.2, 0.6, intro), smooth(0.2, 0.6, intro), smooth(0.4, 0.8, intro)];
      m.ring.material.opacity = smooth(0.7, 1, intro) * (0.55 + 0.25 * Math.sin(time * 1.4));
    }
    const breathe = mode === "stage" ? 0 : Math.sin(time * 1.6) * 0.08;
    m.fans.forEach(({ fan }, i) => {
      const r = m.fans[i].def.r * easeInOut(k[i]) + breathe * k[i];
      fan.scale.setScalar(Math.max(0.001, r));
      fan.material.opacity = 0.85 * k[i];
      fan.children[0].material.opacity = 0.9 * k[i];
    });
    ticks.visible = m.ring.material.opacity > 0.02;
    m.signals.forEach((s) => {
      const ph = ((time * 0.45 + s.userData.phase) % 1);
      s.scale.setScalar(1 + ph * 3.2); s.position.y = 1.2 + ph * 0.9; s.material.opacity = (1 - ph) * 0.8 * (mode === "stage" ? 0.5 : 1);
    });
  };
  return m;
}

const BUILDERS = { mnvr: buildMNVR, dms: buildDMS, adas: buildADAS, bus: buildBus };

/* ------------------------------------------------------------------ viewer */
const viewers = [];
let shadowTex = null;

class Viewer {
  constructor(canvas) {
    this.canvas = canvas;
    this.mode = canvas.dataset.mode || "spin";
    this.host = canvas.parentElement;
    this.stage = canvas.closest(".stage");
    const still = this.mode === "still";
    const r = (this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance", preserveDrawingBuffer: still }));
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, still ? 2 : window.innerWidth < 760 ? 1.6 : 2));
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.toneMappingExposure = 1.0;
    r.outputColorSpace = THREE.SRGBColorSpace;

    const scene = (this.scene = new THREE.Scene());
    const pm = new THREE.PMREMGenerator(r);
    scene.environment = pm.fromScene(new RoomEnvironment(r), 0.04).texture;
    pm.dispose();
    scene.add(new THREE.HemisphereLight(0xcfeaff, 0x0a1426, 0.7));
    const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(4, 7, 6); scene.add(key);
    const rim = new THREE.DirectionalLight(0x43caff, 2.2); rim.position.set(-6, 3, -5); scene.add(rim);
    const fill = new THREE.DirectionalLight(0x8c84e8, 0.9); fill.position.set(-4, -2, 6); scene.add(fill);

    this.camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
    this.model = BUILDERS[canvas.dataset.model](makeMaterials());
    scene.add(this.model.root);
    if (canvas.dataset.yaw) this.model.yaw = parseFloat(canvas.dataset.yaw);
    if (canvas.dataset.pitch) this.model.pitch = parseFloat(canvas.dataset.pitch);

    if (!this.model.isScene) {
      if (!shadowTex) shadowTex = radialTexture([[0, "rgba(0,0,0,0.6)"], [0.6, "rgba(0,0,0,0.22)"], [1, "rgba(0,0,0,0)"]]);
      this.shadow = mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }));
      this.shadow.rotation.x = -PI / 2;
      scene.add(this.shadow);
    }
    this.measure();

    this.te = this.mode === "hero" && !reduceMotion && !this.model.isScene ? 1 : 0;
    this.tTarget = 0;
    this.pShown = 0;
    this.spin = 0; this.yawOff = 0; this.yawTarget = 0; this.pitchOff = 0; this.pitchTarget = 0; this.drag = null;
    this.visible = still; this.introStart = null;
    if (still) this.te = parseFloat(canvas.dataset.explode || "0");
    if (this.model.isScene) this.model.intro = this.mode === "hero" && !reduceMotion ? 0 : 1;
    this.v = new THREE.Vector3();

    this.initCallouts();
    this.bind();
    this.resize();
  }

  measure() {
    const box = new THREE.Box3(), tmp = new THREE.Box3(), s = new THREE.Sphere();
    const fit = (t) => {
      this.model.explode(t); this.model.root.rotation.set(0, 0, 0); this.model.root.updateMatrixWorld(true);
      box.makeEmpty();
      this.model.root.traverse((o) => {
        if (!o.isMesh || o.userData.noFit) return;
        let skip = false; let q = o.parent; while (q) { if (q.userData.noFit) { skip = true; break; } q = q.parent; }
        if (skip) return;
        if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
        tmp.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); box.union(tmp);
      });
      box.getBoundingSphere(s);
      return { R: s.radius + Math.hypot(s.center.x, s.center.z), cy: s.center.y, minY: box.min.y, w: box.max.x - box.min.x, d: box.max.z - box.min.z };
    };
    if (this.model.isScene) {
      const f = { R: this.model.fitRadius, cy: this.model.fitCenterY, minY: 0, w: 1, d: 1 };
      this.fit0 = this.fit1 = f;
    } else {
      this.fit0 = fit(0); this.fit1 = fit(1); this.model.explode(0);
    }
  }

  initCallouts() {
    this.callouts = [];
    const layer = this.host.querySelector(".callouts");
    if (!layer || !this.model.labels.length) return;
    this.model.labels.forEach((l) => {
      const el = document.createElement("div");
      el.className = "callout";
      el.innerHTML = `<i></i><b></b>`;
      el.querySelector("b").textContent = l.text;
      layer.appendChild(el);
      this.callouts.push({ l, el, side: 0 });
    });
  }

  bind() {
    if ("ResizeObserver" in window) new ResizeObserver(() => this.resize()).observe(this.host);
    else window.addEventListener("resize", () => this.resize());
    if ("IntersectionObserver" in window && this.mode !== "still") {
      new IntersectionObserver(([en]) => { this.visible = en.isIntersecting; if (this.visible) this.dirty = true; }, { rootMargin: "120px" }).observe(this.host);
    } else this.visible = true;

    if (this.mode === "hero") {
      window.addEventListener("pointermove", (e) => {
        if (!finePointer) return;
        this.yawTarget = ((e.clientX / window.innerWidth) - 0.5) * 0.5;
        this.pitchTarget = ((e.clientY / window.innerHeight) - 0.5) * 0.18;
      }, { passive: true });
      const go = () => { this.introStart = performance.now(); };
      if (document.querySelector(".loader.is-done") || !document.querySelector(".loader")) go();
      else window.addEventListener("pe:ready", go, { once: true });
    }

    if (this.mode === "spin") {
      const c = this.canvas;
      c.style.touchAction = "pan-y";
      c.style.cursor = "grab";
      c.addEventListener("pointerenter", () => { if (finePointer && this.tTarget < 1) this.tTarget = 0.35; });
      c.addEventListener("pointerleave", () => { if (this.tTarget < 1) this.tTarget = 0; this.drag = null; c.style.cursor = "grab"; });
      c.addEventListener("pointerdown", (e) => { this.drag = { x: e.clientX, yaw: this.yawOff, moved: false }; c.style.cursor = "grabbing"; });
      window.addEventListener("pointermove", (e) => {
        if (!this.drag) return;
        const dx = e.clientX - this.drag.x;
        if (Math.abs(dx) > 4) this.drag.moved = true;
        this.yawOff = this.drag.yaw + dx * 0.01; this.yawTarget = this.yawOff;
      }, { passive: true });
      window.addEventListener("pointerup", () => {
        if (this.drag && !this.drag.moved) {
          this.tTarget = this.tTarget >= 1 ? (finePointer ? 0.35 : 0) : 1;
          const btn = this.host.querySelector("[data-explode-toggle]");
          if (btn) btn.setAttribute("aria-pressed", String(this.tTarget >= 1));
        }
        this.drag = null; c.style.cursor = "grab";
      });
      const btn = this.host.querySelector("[data-explode-toggle]");
      if (btn) btn.addEventListener("click", () => { this.tTarget = this.tTarget >= 1 ? 0 : 1; btn.setAttribute("aria-pressed", String(this.tTarget >= 1)); });
    }
  }

  resize() {
    const w = this.host.clientWidth, h = this.host.clientHeight;
    if (!w || !h) return;
    this.w = w; this.h = h;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.dirty = true;
    if (this.callouts) this.callouts.forEach((c) => { c.wd = 0; });
    if (this.mode === "still") {
      this.model.update(2, parseFloat(this.canvas.dataset.progress || "1"), "stage");
      this.render();
    }
  }

  tick(dt, time) {
    const m = this.model;
    const k = 1 - Math.exp(-dt * 7);
    let p = 0;
    if (this.mode === "stage" && this.stage) {
      const target = this.stage.peProgress || 0;
      // a settled product view doesn't need redrawing (the bus scene keeps animating)
      if (!m.isScene && !this.dirty && Math.abs(target - this.pShown) < 0.0005) return;
      this.dirty = false;
      this.pShown += (target - this.pShown) * (reduceMotion ? 1 : k);
      p = this.pShown;
      this.te = easeInOut(smooth(0.1, 0.7, p));
      this.yawOff = m.stageYaw[0] + p * m.stageYaw[1];
    } else if (this.mode === "hero") {
      if (!reduceMotion) this.spin += dt * 0.16;
      this.yawOff += (this.yawTarget - this.yawOff) * k;
      this.pitchOff += (this.pitchTarget - this.pitchOff) * k;
      if (this.introStart != null) {
        const ip = clamp((performance.now() - this.introStart) / 2600);
        if (m.isScene) m.intro = ip; else this.te = 1 - easeInOut(ip);
      }
      m.root.position.y = reduceMotion ? 0 : Math.sin(time * 1.1) * 0.035;
    } else if (this.mode === "spin") {
      if (!this.drag && !reduceMotion) this.spin += dt * 0.22;
      this.te += (this.tTarget - this.te) * k;
    }
    m.update(time, p, this.mode);
    this.render(time, p);
  }

  render() {
    const m = this.model, cam = this.camera;
    m.explode(this.te);
    m.root.rotation.y = m.yaw + this.yawOff + this.spin;
    const R = lerp(this.fit0.R, this.fit1.R, this.te);
    const cy = lerp(this.fit0.cy, this.fit1.cy, this.te);
    const fv = THREE.MathUtils.degToRad(cam.fov / 2);
    const fh = Math.atan(Math.tan(fv) * cam.aspect);
    const pad = m.pad * (this.mode === "stage" ? (m.isScene ? 1.12 : lerp(1.1, 1.04, this.te)) : this.mode === "hero" ? (m.isScene ? 0.86 : 0.95) : this.mode === "still" ? 0.82 : 0.78);
    const d = (R / Math.sin(Math.min(fv, fh))) * pad;
    const pitch = m.pitch + this.pitchOff;
    cam.position.set(0, cy + d * Math.sin(pitch), d * Math.cos(pitch));
    cam.lookAt(0, cy, 0);
    if (this.shadow) {
      const minY = lerp(this.fit0.minY, this.fit1.minY, this.te);
      this.shadow.position.set(0, minY - 0.01 + m.root.position.y * 0.2, 0);
      const s = Math.max(lerp(this.fit0.w, this.fit1.w, this.te), lerp(this.fit0.d, this.fit1.d, this.te)) * 1.25;
      this.shadow.scale.set(s, s, 1);
    }
    this.renderer.render(this.scene, cam);
    if (this.callouts.length) this.placeCallouts();
    if (this.mode === "still") window.__peRendered = (window.__peRendered || 0) + 1;
  }

  placeCallouts() {
    const m = this.model; const cw = this.w, ch = this.h;
    m.root.updateMatrixWorld(true);
    const placed = [];
    for (const c of this.callouts) {
      const on = m.labelOn(c.l, this.te);
      if (!on) { c.el.classList.remove("is-on"); continue; }
      m.labelPos(c.l, this.te, this.v);
      m.root.localToWorld(this.v);
      this.v.project(this.camera);
      const x = (this.v.x * 0.5 + 0.5) * cw, y = (-this.v.y * 0.5 + 0.5) * ch;
      if (!c.wd) c.wd = c.el.offsetWidth || 160;
      let left = x < cw * 0.5;
      if (!left && x + c.wd > cw - 6) left = true;
      else if (left && x - c.wd < 6) left = false;
      // skip a label that would sit on top of one already shown
      const box = left ? [x - c.wd, y - 16, x, y + 16] : [x, y - 16, x + c.wd, y + 16];
      const clash = placed.some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1]);
      c.el.classList.toggle("is-on", !clash);
      if (clash) continue;
      placed.push(box);
      if (left !== c.left) { c.left = left; c.el.classList.toggle("callout--left", left); }
      c.el.style.transform = left ? `translate(${(x + 5).toFixed(1)}px, ${y.toFixed(1)}px) translate(-100%, -50%)` : `translate(${(x - 5).toFixed(1)}px, ${y.toFixed(1)}px) translateY(-50%)`;
    }
  }
}

/* ------------------------------------------------------------------ boot */
function boot() {
  const canvases = Array.from(document.querySelectorAll("canvas[data-model]"));
  if (!canvases.length) return;
  for (const c of canvases) {
    try { viewers.push(new Viewer(c)); }
    catch (err) {
      document.documentElement.classList.add("no-webgl");
      console.warn("3D view unavailable:", err);
      break;
    }
  }
  let last = performance.now();
  const loop = (now) => {
    requestAnimationFrame(loop);
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    const time = now / 1000;
    for (const v of viewers) {
      if (!v.visible || v.mode === "still" || v.failed) continue;
      try { v.tick(dt, time); }
      catch (err) { v.failed = true; v.host.classList.add("is-failed"); console.warn("3D view stopped:", err); }
    }
  };
  requestAnimationFrame(loop);
  window.__peViewers = viewers;
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
else boot();
