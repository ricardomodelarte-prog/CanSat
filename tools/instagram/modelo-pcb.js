// El CanSat del diseño actual (PCB v1.2, con el conector J2) en 3D, para las piezas de Instagram.
// Las mallas son las de mecanica/render/v4-pcb; las deja listas «preparar.py --modelo-pcb». El primer diseño, el que no cabía, sigue en modelo.js.
import * as THREE from 'three';
import { C, mez, lim, suave } from './lienzo.js';
import { TOK, METAL } from './modelo.js';

const COLOR = { ...TOK, fr4: '14532f', pcb_pista: '2f8a50', pcb_estano: 'd3d5d8', pcb_letra: 'f6f6f2', funda_celda: '823B2C' };
// Piezas impresas: lo del propulsor, verde hoja; el resto, blanco. La funda y la tapa cambian según el fondo.
const VERDES = ['Base del conducto', 'Soporte del hilo'];
const TAPA = ['Tapa superior', 'S1', 'S2', 'D2', 'D3', 'D10', 'BZ1', 'J1', 'Tuercas de la tapita', 'U8', 'Tarjeta microSD', 'U9'];

let rend, esc, cam, luz, obs = [], mats = {};
export async function cargarModelo(base) {
  const [ind, buf] = await Promise.all([fetch(base + 'modelo-pcb.json').then(r => r.json()), fetch(base + 'modelo-pcb.bin').then(r => r.arrayBuffer())]);
  rend = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
  rend.setPixelRatio(1); rend.shadowMap.enabled = true; rend.shadowMap.type = THREE.PCFSoftShadowMap; rend.toneMapping = THREE.NoToneMapping;
  esc = new THREE.Scene(); cam = new THREE.PerspectiveCamera(16, 1, 50, 8000); cam.up.set(0, 0, 1);
  esc.add(new THREE.HemisphereLight(0xffffff, 0xb9a9a4, 2.1));
  luz = new THREE.DirectionalLight(0xffffff, 2.3); luz.castShadow = true; luz.shadow.mapSize.set(2048, 2048); luz.shadow.bias = -.0006; luz.shadow.normalBias = .35; luz.shadow.radius = 5;
  esc.add(luz, luz.target);
  for (const m of ind) {
    if (m.ref === 'Brida del paracaídas') continue;          // en el modelo va plegada: aquí no hace falta
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(buf, m.pos, m.v * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(buf, m.pos + m.v * 12, m.v * 3), 3));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, m.pos + m.v * 24, m.i), 1));
    const k = m.mat === 'pla' ? 'pla ' + m.ref : /^Tuerca de ojo/.test(m.ref) ? m.mat + ' ojo' : m.mat;
    mats[k] ??= new THREE.MeshStandardMaterial({ color: '#' + (m.mat === 'pla' ? 'ffffff' : COLOR[m.mat] ?? '888888'), roughness: METAL.test(k) ? .38 : .62, metalness: METAL.test(k) ? .25 : 0 });
    if (m.mat === 'pla' && VERDES.includes(m.ref)) mats[k].color.set(C.hoja);
    const o = new THREE.Mesh(g, mats[k]); o.castShadow = o.receiveShadow = true; o.userData = m; o.matrixAutoUpdate = false;
    m.g = grupo(m); esc.add(o); obs.push(o);
  }
}

function grupo(m) {
  if (m.clase === 'cable' || m.grupo === 'Alta tensión') return 'cables';
  if (m.placa) return 'placa ' + m.placa;
  if (/^J2/.test(m.ref)) return 'placa B';
  if (TAPA.includes(m.ref)) return 'tapa';
  if (/^(Tapita|Contacto \+)/.test(m.ref)) return 'tapita';
  if (/^(Hilo|Soporte|Varillas de nailon|Tuercas de nailon)/.test(m.ref)) return 'soporte';
  if (/^(Varilla M3|Tuercas M3|Terminal|Base)/.test(m.ref)) return 'base';
  if (/^Tuerca de ojo/.test(m.ref)) return 'ojos';
  if (/^(U10|Cinta)/.test(m.ref)) return 'generador';
  return { 'J1 puente': 'tapón', 'Tornillos de la tapita': 'tornillos', 'Anillo X1': 'anillo', Separador: 'separador', 'Cuerpo (funda)': 'funda', 'Tapa de la caja de alta tensión': 'tapa caja', BT1: 'batería', U6: 'sensor', U1: 'protección' }[m.ref] ?? 'núcleo';
}

// Despiece. De cada grupo: eje propio [x, y], dónde queda en la lámina [x, y], cuánto sube ahí, giro en grados y cuánto sube en la torre.
// La torre es el paso intermedio: todo en fila sobre el eje, en el orden en que se monta. Así las piezas no se cruzan al juntarse.
const E0 = [0, 0], X1 = [-116, 0], X2 = [-42, 0], X3 = [23, 0], X4 = [84, 0], X5 = [132, 0];
const SITIO = {
  funda: [E0, X1, 0, 0, 0], ojos: [E0, X1, 14, 0, 0],
  base: [E0, X2, 0, 0, 0], anillo: [E0, X2, 40, 0, 38], soporte: [E0, X2, 46, 0, 50], separador: [E0, X2, 51, 0, 56],
  tapa: [E0, X2, 30, 0, 205], tapita: [E0, X2, 42, 0, 221], 'tapón': [E0, X2, 38, 0, 214], tornillos: [E0, X2, 52, 0, 236],
  'placa A': [[0, 17], X3, 31, 180, 150], 'placa B': [[0, -17], X3, -41, 0, 150],
  'tapa caja': [[-7, 0], X4, 38, 0, 160], generador: [[-9, 0], X4, 32, 0, 152], 'núcleo': [E0, X4, -42, 0, 82],
  'batería': [[16.7, 0], X5, -42, 0, 146], 'protección': [[28.5, 0], X5, 35, -90, 82], sensor: [[28.5, 0], X5, 42, -90, 82],
};
const M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4(), M3 = new THREE.Matrix4();
/* k: 2 = lámina de despiece, 1 = torre, 0 = montado. */
function coloca(o, k) {
  const g = o.userData.g, s = SITIO[g];
  if (!s || k <= 0) { o.matrix.identity(); return; }
  const [de, a, dz, giro, torre] = s, q = lim(k - 1), r = lim(k), fuera = g === 'funda' || g === 'ojos';
  // la funda y las tuercas de ojo salen de la lámina por la izquierda y aparecen ya puestas: ver «transparencia» y «ojos»
  const kz = fuera ? 0 : torre * suave((r - .4) / .6);
  if (fuera && q > 0) M1.makeTranslation(a[0] - (1 - q) * 330, a[1], dz); else M1.makeTranslation(mez(de[0], a[0], q), mez(de[1], a[1], q), mez(kz, dz, q));
  M2.makeRotationZ(giro * q * Math.PI / 180); M3.makeTranslation(-de[0], -de[1], 0);
  if (fuera && q > 0) M3.identity();
  o.matrix.copy(M1).multiply(M2).multiply(M3);
}

const lienzos = new Map();
/* Dibuja el modelo y devuelve un lienzo transparente de w x h. az, el: grados. centro: [x, y, z] en mm. alto: mm que caben en vertical.
   despiece: de 0 a 2 (ver coloca). ver: función (malla) => se ve o no. funda, tapa: color.
   transparencia: opacidad de la funda, de 0 a 1. ojos: lo mismo para las tuercas de ojo. */
export function modelo(w, h, { az = -62, el = 12, centro = [0, 0, 57], alto = 150, despiece = 0, ver = null, funda = '#FFFFFF', tapa = C.negro, cables = true, transparencia = 1, ojos = 1 } = {}) {
  rend.setSize(w, h, false);
  const a = az * Math.PI / 180, e = el * Math.PI / 180, d = alto / 2 / Math.tan(8 * Math.PI / 180), c = new THREE.Vector3(...centro);
  const D = new THREE.Vector3(Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e));
  cam.aspect = w / h; cam.position.copy(c).addScaledVector(D, d); cam.lookAt(c); cam.updateProjectionMatrix();
  luz.position.copy(c).addScaledVector(new THREE.Vector3(Math.cos(a - .75) * .8, Math.sin(a - .75) * .8, .95).normalize(), 700); luz.target.position.copy(c);
  const s = Math.max(70, alto * .62 * Math.max(1, w / h)); Object.assign(luz.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 100, far: 1400 }); luz.shadow.camera.updateProjectionMatrix();
  mats['pla Cuerpo (funda)'].color.set(funda);
  for (const [k, f] of Object.entries(mats)) {
    const op = k === 'pla Cuerpo (funda)' ? transparencia : k.endsWith(' ojo') ? ojos : 1;
    if (f.transparent !== op < 1) f.needsUpdate = true;
    f.transparent = op < 1; f.opacity = op; f.depthWrite = op === 1;
  }
  for (const t of ['pla Tapa superior', 'pla Tapita de la celda']) mats[t].color.set(tapa);
  for (const o of obs) {
    const m = o.userData;
    o.visible = (ver ? ver(m) : true) && (cables || m.g !== 'cables');
    if (m.g === 'funda') o.castShadow = transparencia === 1;
    if (m.g === 'ojos') o.castShadow = ojos === 1;
    if (o.visible) { coloca(o, despiece); o.matrixWorldNeedsUpdate = true; }
  }
  rend.render(esc, cam);
  let l = lienzos.get(w + 'x' + h);
  if (!l) lienzos.set(w + 'x' + h, l = new OffscreenCanvas(w, h));
  const x = l.getContext('2d'); x.clearRect(0, 0, w, h); x.drawImage(rend.domElement, 0, 0);
  return l;
}
// Dónde cae en el lienzo un punto del espacio (mm), con la última cámara usada.
export function proyecta(p, w, h) { const v = new THREE.Vector3(...p).project(cam); return [(v.x + 1) / 2 * w, (1 - v.y) / 2 * h]; }
export function centroDe(ref) {
  const b = obs.filter(o => o.userData.ref === ref).map(o => o.userData);
  return [0, 1, 2].map(i => (Math.min(...b.map(m => m.min[i])) + Math.max(...b.map(m => m.max[i]))) / 2);
}
export const soloExterior = m => ['funda', 'tapa', 'tapita', 'tapón', 'tornillos', 'ojos', 'base'].includes(m.g);
export const soloInterior = m => !['funda', 'ojos'].includes(m.g);
export const soloPropulsor = m => ['anillo', 'soporte'].includes(m.g) || m.ref === 'Base del conducto';
