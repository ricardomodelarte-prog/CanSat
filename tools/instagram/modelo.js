// El CanSat en 3D con las mallas de mecanica/render, sobre fondo transparente y con los colores de la serie.
// preparar.py --modelo lo actualiza cuando cambia el diseño.
import * as THREE from 'three';
import { C, lim, mez } from './lienzo.js';

const EXTERIOR = ['Cuerda del paracaídas', 'Mosquetón', 'Giratorio'];
export const TOK = {
  fr4: '2f6b3c', estano: 'c9ccd0', oro: 'd9b25a', metal: 'c4c7cb', metal_blindaje: 'b9bcc0', acero: 'b5b8bc', laton: 'c9a24e', cobre: 'c67a4b', niquel: 'bdbbb2', aluminio: 'd4d6d9', plata: 'd8d8d6',
  nicrom: 'A9D39F', pcb_negra: '17191c', pcb_modulo: '1d2126', pcb_azul: '1d4f91', pcb_verde: '1f6b45', pcb_violeta: '5a2c82', plastico_negro: '16171a', epoxi_negro: '1b1c1f', res_beige: 'd8c08c', res_azul: '4a86bd',
  res_at: '3f7fbf', res_slim: '2a4f86', ferrita: '3b3d42', vidrio_naranja: 'c8551e', elco_funda: '23305c', elco_banda: 'c3cbd8', cer_naranja: 'd88a2b', cer_azul: '3d7fb8', cer_smd: 'b09a78', ptc_amarillo: 'e2b01e',
  pot_azul: '2f6fc4', funda_celda: 'C90118', ceramica: 'cdbf9f', conector: 'ece9e0', microsd: '202226', jumper_rojo: 'd02a22', nailon: 'efece2', cuerda: '823B2C', led_rojo: 'e0261c', led_ambar: 'f0a21a', led_verde: '28b34a', led_azul: '2b5fe0',
  cable_rojo: 'cf2020', cable_negro: '17181a', cable_naranja: 'ef7a1a', 'cable_marrón': '6b4024', cable_amarillo: 'f0cd1e', cable_verde: '2c9a45', cable_azul: '2363c9', cable_blanco: 'f0f0ec', cable_violeta: '7d3bb0', cable_gris: '8d9196', cable_at: 'C90118', cable_antena: '3a3d42',
  banda_negro: '111111', 'banda_marrón': '6a3a1a', banda_rojo: 'c42020', banda_naranja: 'ea7a18', banda_amarillo: 'f0d020', banda_verde: '2a9040', banda_azul: '2050b0', banda_violeta: '7a38a8', banda_gris: 'b8babd', banda_blanco: 'f0f0f0', banda_oro: 'b8923a',
};
export const METAL = /estano|oro|metal|acero|laton|cobre|niquel|aluminio|plata/;
// Piezas impresas: todo lo del propulsor es verde hoja; el resto, blanco. El cuerpo y la tapa cambian según el fondo.
const VERDES = ['Tapa inferior con rejilla', 'Soporte del anillo', 'Soporte del hilo', 'Laberinto de salidas'];

let rend, esc, cam, obs = [], mats = {}, luz;
export async function cargarModelo(base) {
  const [ind, buf] = await Promise.all([fetch(base + 'modelo.json').then(r => r.json()), fetch(base + 'modelo.bin').then(r => r.arrayBuffer())]);
  rend = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
  rend.setPixelRatio(1); rend.shadowMap.enabled = true; rend.shadowMap.type = THREE.PCFSoftShadowMap;
  rend.toneMapping = THREE.NoToneMapping;
  esc = new THREE.Scene(); cam = new THREE.PerspectiveCamera(16, 1, 50, 6000); cam.up.set(0, 0, 1);
  esc.add(new THREE.HemisphereLight(0xffffff, 0xb9a9a4, 2.1));
  luz = new THREE.DirectionalLight(0xffffff, 2.3); luz.castShadow = true; luz.shadow.mapSize.set(2048, 2048); luz.shadow.bias = -.0006; luz.shadow.normalBias = .35; luz.shadow.radius = 5;
  esc.add(luz, luz.target);
  for (const m of ind) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(buf, m.pos, m.v * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(buf, m.pos + m.v * 12, m.v * 3), 3));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, m.pos + m.v * 24, m.i), 1));
    const k = m.mat === 'pla' ? 'pla ' + m.ref : m.mat;
    mats[k] ??= new THREE.MeshStandardMaterial({ color: '#' + (m.mat === 'pla' ? 'ffffff' : TOK[m.mat] ?? '888888'), roughness: METAL.test(k) ? .38 : .62, metalness: METAL.test(k) ? .25 : 0 });
    if (m.mat === 'pla' && VERDES.includes(m.ref)) mats[k].color.set(C.hoja);
    const o = new THREE.Mesh(g, mats[k]); o.castShadow = o.receiveShadow = true; o.userData = m; o.matrixAutoUpdate = false;
    esc.add(o); obs.push(o);
  }
}

// Sitio de cada pieza en el despiece: [eje propio x, y] -> [x, y] nuevo, subida, giro en grados.
// Es la misma idea que v3() de mecanica/render/vistas.py, pero en cinco columnas para que llene un móvil.
const O = [0, 0], AT = [-12.5, 0], C1 = [-112, 0], C2 = [-42, 0], C4 = [66, 0], C5 = [106, 0];
const SITIO = {
  'Cuerpo': [O, C1, 0], 'Tornillos M3': [O, C1, 0], 'Tapa superior': [O, C1, 24], 'Mosquetón': [O, C1, 24], 'Giratorio': [O, C1, 24], 'J1': [[22, -16], C1, 58],
  'Tapa inferior con rejilla': [O, C2, 0], 'Soporte del anillo': [O, C2, 14], 'Anillo': [O, C2, 27], 'Varillas de nailon': [O, C2, 38], 'Soporte del hilo': [O, C2, 52], 'Hilo': [O, C2, 60],
  'Laberinto de salidas': [O, C2, 80], 'Placa separadora con ranuras de placas': [O, C2, 92],
  'Caja de alta tensión': [AT, C4, -44], 'U10': [AT, C4, 14], 'R30': [AT, C4, 24], 'R31': [AT, C4, 27], 'R33': [AT, C4, 24], 'R34': [AT, C4, 24], 'R35': [AT, C4, 24],
  'Tapa de la caja de alta tensión': [AT, C4, 36], 'Soporte de la microSD': [AT, C4, 42], 'U8': [AT, C4, 48], 'Soporte del GPS': [[-15, 0], C4, 50], 'U9': [[-15, 0], C4, 58],
  'BZ1': [O, [14, 0], 48], 'S1': [O, [14, 0], 48], 'S2': [O, [14, 0], 48], 'D2': [O, [14, 0], 48], 'D3': [O, [14, 0], 48], 'D10': [O, [14, 0], 48],
  'Alojamiento de la celda 18650': [[14.3, 0], C5, -44], 'BT1': [[14.3, 0], C5, 6], 'Soporte del BME280': [[28.3, 0], C5, 66, -90], 'U6': [[28.3, 0], C5, 82, -90],
  'Soporte de la placa de protección U1': [[28.3, 0], C5, 78, -90], 'U1': [[28.3, 0], C5, 92, -90],
};
const M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4(), M3 = new THREE.Matrix4();
function coloca(o, k) {
  const m = o.userData; let s;
  if (m.placa === 'A') s = [[0, 15], [14, 0], 30, 180];
  else if (m.placa === 'B') s = [[0, -15], [14, 0], -52, 0];
  else s = SITIO[m.ref] || SITIO[m.grupo] || [O, O, 0];
  const [de, a, dz, giro = 0] = s;
  // primero suben y después se separan de lado, para que no se atraviesen
  const q = lim(k), kz = q, kx = q;
  M1.makeTranslation(mez(de[0], a[0], kx), mez(de[1], a[1], kx), dz * kz);
  M2.makeRotationZ(giro * kx * Math.PI / 180); M3.makeTranslation(-de[0], -de[1], 0);
  o.matrix.copy(M1).multiply(M2).multiply(M3);
}

const lienzos = new Map();
/* Dibuja el modelo y devuelve un lienzo transparente de w x h.
   az, el: grados. centro: [x, y, z] en mm. alto: mm que caben en vertical. despiece: 0-1.
   ver: función (malla) => se ve o no. cuerpo, tapa: color. */
export function modelo(w, h, { az = -62, el = 12, centro = [0, 0, 57], alto = 150, despiece = 0, ver = null, cuerpo = '#FFFFFF', tapa = C.negro, cables = true, cuerda = false, transparencia = 1 } = {}) {
  rend.setSize(w, h, false);
  const a = az * Math.PI / 180, e = el * Math.PI / 180, d = alto / 2 / Math.tan(8 * Math.PI / 180), c = new THREE.Vector3(...centro);
  const D = new THREE.Vector3(Math.cos(a) * Math.cos(e), Math.sin(a) * Math.cos(e), Math.sin(e));
  cam.aspect = w / h; cam.position.copy(c).addScaledVector(D, d); cam.lookAt(c); cam.updateProjectionMatrix();
  // la luz va con la cámara: arriba a la izquierda
  const L = new THREE.Vector3(Math.cos(a - .75) * .8, Math.sin(a - .75) * .8, .95).normalize();
  luz.position.copy(c).addScaledVector(L, 700); luz.target.position.copy(c);
  const s = Math.max(70, alto * .62 * Math.max(1, w / h)); Object.assign(luz.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: 100, far: 1400 }); luz.shadow.camera.updateProjectionMatrix();
  mats['pla Cuerpo'].color.set(cuerpo); mats['pla Tapa superior'].color.set(tapa);
  mats['pla Cuerpo'].transparent = transparencia < 1; mats['pla Cuerpo'].opacity = transparencia; mats['pla Cuerpo'].depthWrite = transparencia === 1;
  for (const o of obs) {
    const m = o.userData;
    o.visible = (ver ? ver(m) : true) && (cuerda || !EXTERIOR.includes(m.ref)) && (cables || m.clase !== 'cable');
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

// Centro de una pieza en su sitio (mm), leído de las propias mallas.
export function centroDe(ref) {
  const b = obs.filter(o => o.userData.ref === ref).map(o => o.userData);
  return [0, 1, 2].map(i => (Math.min(...b.map(m => m.min[i])) + Math.max(...b.map(m => m.max[i]))) / 2);
}

const FUERA = ['Cuerpo', 'Tapa superior', 'Laberinto de salidas', 'Tornillos M3'];
export const soloExterior = m => ['Cuerpo', 'Tapa superior', 'Tapa inferior con rejilla', 'Laberinto de salidas', 'Tornillos M3', 'S1', 'S2', 'D2', 'D3', 'D10', 'J1'].includes(m.ref) || EXTERIOR.includes(m.ref);
export const soloInterior = m => !FUERA.includes(m.ref) && !EXTERIOR.includes(m.ref) && !soloPropulsor(m) && !['W44', 'W46'].includes(m.ref);
export const soloPropulsor = m => ['Hilo', 'Anillo', 'Soporte del hilo', 'Soporte del anillo', 'Tapa inferior con rejilla', 'Varillas de nailon'].includes(m.ref);
