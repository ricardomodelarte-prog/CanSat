// Reel 6 · Qué es un CanSat. La presentación del equipo; por fuera y dibujado, sin depender del interior.
import { C, ctx, W, H, fondo, txt, encaja, cota, linea, punto, lim, mez, tramo, salida, suave, azar, caida, cargar, duotono, pintarReel } from '../lienzo.js';
import { lata, paracaidas, flechon } from '../figuras.js';

const X = 70, FOTO = '/privado-instagram/fotos/trabajo/IMG_3625.jpg', RECORTE = [330, 470, 2100, 2722];   // la tapa en Onshape, sin caras
const titular = (l, y, o = {}) => { const t = encaja(l, o.w ?? 860, o.max ?? 170); txt(l, X, y + t * .72, t, o); return y + t * l.length * .98; };
const peq = (t, x, y, o = {}) => txt(t, x, y, o.tam ?? 48, { peso: 700, ancho: 'normal', esp: 0, ...o });
function ondas(x, y, u, c) {                     // la radio: arcos que salen y se apagan
  for (let i = 0; i < 3; i++) {
    const k = (u + i / 3) % 1;
    ctx.save(); ctx.globalAlpha = 1 - k; ctx.strokeStyle = c; ctx.lineWidth = 14;
    ctx.beginPath(); ctx.arc(x, y, 60 + 230 * k, -.65, .65); ctx.stroke(); ctx.restore();
  }
}

const escenas = {
  gancho(u) {
    fondo(C.rojo);
    titular(['UN SATÉLITE', 'DE LATA'], 290);
    const g = 14 * Math.exp(-u * 3) * Math.sin(u * 16);
    lata(W / 2, 915 + g, 560);
  },
  medidas(u) {
    fondo(C.blanco);
    titular(['CABE EN', 'UNA MANO'], 290, { color: C.negro });
    const alto = 460, w = alto * 66 / 115, x = 440, y = 910, k = salida(tramo(u, .15, .8));
    lata(x, y, alto, { cuerpo: C.rojo });
    cota(x - w / 2, y - alto / 2 - 70, x + w / 2, y - alto / 2 - 70, C.negro, k);
    cota(x + w / 2 + 70, y - alto / 2, x + w / 2 + 70, y + alto / 2, C.negro, k);
    peq('66 mm', x - w / 2 - 30, y - alto / 2 - 58, { color: C.negro, al: 'right', tam: 56 });
    peq(['115 mm'], x + w / 2 + 105, y + 18, { color: C.negro, tam: 56 });
  },
  suelta(u, d) {
    fondo(C.negro);
    titular(['SE SUELTA', 'Y BAJA'], 290);
    const abre = salida(tramo(u, .7, 1.3)), y = mez(1010, 1125, tramo(u, .1, d));   // empieza baja: el paracaídas no cruza el título
    for (let i = 0; i < 40; i++) punto(90 + 900 * azar(i), 560 + 600 * azar(i + 90), 4, C.blanco + '77');
    if (abre > 0) paracaidas(W / 2, y - 200, 170, y - 70, { abre, hilo: C.blanco });
    lata(W / 2, y, 130, { tapa: C.rojo });
  },
  mision1(u, d) {
    fondo(C.hojaOscura);
    titular(['MISIÓN 1:', 'MEDIR'], 290);
    peq('Temperatura', X, 720, { tam: 72, color: C.hojaClara, peso: 900 });
    peq('Presión', X, 810, { tam: 72, color: C.hojaClara, peso: 900 });
    lata(330, 1060, 250, { tapa: C.rojo });
    if (u > d * .55) { ondas(430, 990, u * 1.1, C.blanco); peq(['por radio,', '1 vez por segundo', 'como mínimo'], 560, 1140, { tam: 44 }); }
  },
  mision2(u, d) {
    fondo(C.negro);
    titular(['MISIÓN 2:', 'LA NUESTRA'], 290);
    // cada vez hay menos aire alrededor; la flecha del empuje queda en duda
    const k = suave(tramo(u, d * .35, d * .8));
    for (let i = 0; i < 160 * (1 - .65 * k); i++) punto(120 + 840 * azar(i * 3) + 6 * Math.sin(u * 3 + i), 600 + 580 * azar(i * 7 + 2) + 6 * Math.cos(u * 2.5 + i), 9, C.hojaClara + 'aa');
    lata(W / 2, 800, 290, { cuerpo: C.blanco, tapa: C.rojo });
    flechon(W / 2, 975, 1130, C.rojo, 44);
    txt('¿?', W / 2 + 90, 1100, 110, { color: C.blanco });
    peq('Usa alta tensión: no se prueba en casa', X, 1230, { tam: 40, peso: 600, color: C.hojaClara });
  },
  equipo(u, d) {
    const z = 1 + .05 * u / d;
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.drawImage(duotono(FOTO, RECORTE, W, H, '#4A0009', '#F2B9BE', 1.3), -W / 2, -H / 2); ctx.restore();
    ctx.fillStyle = C.rojo; ctx.fillRect(0, 0, W, 760);
    titular(['SOMOS', 'SEIS'], 290);
    peq(['IES Isaac Newton (Madrid)', 'CanSat Spain 2026-2027'], X, 660, { tam: 46 });
  },
};

export default { w: 1080, h: 1920, async preparar() { await cargar(FOTO); }, pintar: (t, plan) => pintarReel(escenas, plan, t) };
