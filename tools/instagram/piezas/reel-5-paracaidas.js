// Reel 5 · Cómo se frena una lata. Fotos repetidas cada cierto tiempo: los huecos dicen si acelera o no.
import { C, ctx, W, H, fondo, txt, encaja, linea, lim, mez, tramo, salida, suave, azar, pintarReel } from '../lienzo.js';
import { lata, paracaidas, flechon } from '../figuras.js';

const X = 70;
const titular = (l, y, o = {}) => { const t = encaja(l, o.w ?? 860, o.max ?? 170); txt(l, X, y + t * .72, t, o); return y + t * l.length * .98; };
const peq = (t, x, y, o = {}) => txt(t, x, y, o.tam ?? 48, { peso: 700, ancho: 'normal', esp: 0, ...o });
function conjunto(x, y, alto, abre = 1, o = {}) {       // lata con paracaídas; (x, y) es el centro de la lata
  if (abre > 0) paracaidas(x, y - alto * 1.45, alto * 1.05, y - alto * .56, { abre, ...o });
  lata(x, y, alto, o);
}
function viento(u, x0, x1, y0, y1, c, v) {              // rayas que suben: el aire visto desde la lata
  for (let i = 0; i < 26; i++) {
    const x = mez(x0, x1, azar(i)), y = y1 - ((u * v + azar(i + 40) * (y1 - y0)) % (y1 - y0));
    linea(x, y, x, Math.min(y1, y + 55), c, 7);
  }
}

const escenas = {
  // Caída libre fotografiada a intervalos iguales: los huecos crecen.
  gancho(u, d) {
    fondo(C.blanco);
    titular(['CADA VEZ', 'MÁS RÁPIDO'], 290, { color: C.rojo });
    const ys = [0, 1, 2, 3].map(i => 600 + 62 * i * i);
    const n = Math.min(3, Math.floor(u / .4));
    for (let i = 0; i <= n; i++) lata(W / 2, ys[i], 120, { cuerpo: C.negro, tapa: C.rojo, hueco: C.blanco, alfa: i === n ? 1 : .25 + .15 * i });
    for (let i = 1; i <= n; i++) { linea(760, ys[i - 1], 760, ys[i], C.hoja, 9); linea(730, ys[i], 790, ys[i], C.hoja, 9); if (i === 1) linea(730, ys[0], 790, ys[0], C.hoja, 9); }
  },
  abre(u, d) {
    fondo(C.negro);
    titular(['SE ABRE', 'EL FRENO'], 290);
    const abre = salida(tramo(u, .35, .9)), y = 1100 + 18 * Math.sin(u * 3) * abre;
    viento(u, 110, 970, 620, 1240, C.hojaClara + '88', mez(1300, 500, abre));
    conjunto(W / 2, y, 210, abre, { color: C.rojo, hilo: C.blanco });
  },
  fuerzas(u, d) {
    fondo(C.hojaOscura);
    titular(['DOS', 'FUERZAS'], 290);
    conjunto(400, 1010, 180, 1, { color: C.blanco, hilo: C.blanco, tapa: C.rojo });
    const k = salida(tramo(u, .2, .8)), kb = salida(tramo(u, d * .45, d * .7));
    flechon(760, 920, 920 + 250 * k, C.rojo, 46);
    if (kb > 0) flechon(760, 900, 900 - 140 * kb, C.hojaClara, 46);
    ctx.globalAlpha = k; peq('peso', 830, 1090); ctx.globalAlpha = kb; peq('aire', 830, 830, { color: C.hojaClara }); ctx.globalAlpha = 1;
  },
  crece(u, d) {
    fondo(C.negro);
    titular(['EL AIRE', 'FRENA MÁS'], 290);
    const k = suave(tramo(u, .15, d * .85));
    viento(u * (1 + 2 * k), 90, 560, 640, 1240, C.blanco + '55', 420);
    conjunto(340, 1040, 180, 1, { color: C.blanco, hilo: C.blanco, tapa: C.rojo });
    flechon(760, 950, 1200, C.rojo, 46);
    flechon(760, 930, 930 - mez(70, 250, k), C.hojaClara, 46);
    peq('peso', 830, 1090); peq('aire', 830, 850, { color: C.hojaClara });
  },
  // Las flechas se igualan y las fotos a intervalos quedan igual de separadas.
  igual(u, d) {
    fondo(C.blanco);
    titular(['EMPATE'], 290, { color: C.rojo });
    const k = salida(tramo(u, .1, 1));
    flechon(170, 900, 1130, C.rojo, 46); flechon(170, 880, 880 - mez(150, 230, k), C.hoja, 46);
    peq('peso', 170, 1200, { color: C.negro, al: 'center' }); peq('aire', 170, 620, { color: C.negro, al: 'center' });
    const paso = 150, ys = [0, 1, 2, 3].map(i => 700 + paso * i), n = Math.min(3, Math.floor(u / .5));
    for (let i = 0; i <= n; i++) lata(520, ys[i], 110, { cuerpo: C.negro, tapa: C.rojo, hueco: C.blanco, alfa: i === n ? 1 : .3 });
    for (let i = 1; i <= n; i++) { linea(700, ys[i - 1], 700, ys[i], C.hoja, 9); for (const y of [ys[i - 1], ys[i]]) linea(670, y, 730, y, C.hoja, 9); }
    if (n === 3) peq(['huecos', 'iguales'], 770, 910, { color: C.negro });
  },
  cifra(u, d) {
    fondo(C.rojo);
    titular(['9 m/s'], 320, { max: 300 });
    peq('unos 32 km/h · calculado, sin ensayar', X, 650, { tam: 46 });
    viento(u, 110, 970, 720, 1250, C.blanco + '66', 420);
    conjunto(W / 2, 1110 + 14 * Math.sin(u * 2.4), 170, 1, { color: C.blanco, hilo: C.blanco, tapa: C.negro });
  },
  final(u, d) {
    fondo(C.negro);
    titular(['AHORA HAY', 'QUE SOLTARLO'], 330);
    conjunto(W / 2, 1050 + 14 * Math.sin(u * 2.4), 170, 1, { color: C.rojo, hilo: C.blanco, tapa: C.rojo });
    peq('Newton_CanSat', W / 2, 1215, { al: 'center' });
  },
};

export default { w: 1080, h: 1920, async preparar() {}, pintar: (t, plan) => pintarReel(escenas, plan, t) };
