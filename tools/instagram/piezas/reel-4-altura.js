// Reel 4 · Cómo sabe una lata a qué altura está. Todo dibujado: no hay datos medidos.
import { C, ctx, W, H, fondo, txt, encaja, linea, punto, lim, mez, tramo, salida, suave, azar, pintarReel } from '../lienzo.js';
import { lata, flechon } from '../figuras.js';

const X = 70;
const titular = (l, y, o = {}) => { const t = encaja(l, o.w ?? 860, o.max ?? 170); txt(l, X, y + t * .72, t, o); return y + t * l.length * .98; };
const peq = (t, x, y, o = {}) => txt(t, x, y, o.tam ?? 44, { peso: 700, ancho: 'normal', esp: 0, ...o });

// Columna de aire entre `arriba` y la lata. Los puntos tiemblan; debajo están más juntos.
function aire(x0, x1, arriba, abajo, n, u, c) {
  for (let i = 0; i < n; i++) {
    const k = Math.pow(azar(i + 3), .7), x = mez(x0, x1, azar(i * 7 + 1)), y = mez(arriba, abajo, k);
    punto(x + 6 * Math.sin(u * 3 + i), y + 6 * Math.cos(u * 2.4 + i * 2), 11, c);
  }
}

const escenas = {
  // La lata sube y baja delante de una regla sin números: no sabe dónde está.
  gancho(u, d) {
    fondo(C.negro);
    titular(['¿A QUÉ', 'ALTURA', 'ESTOY?'], 290);
    const y = 1020 + 75 * Math.sin(u * 2.6);
    for (let i = 0; i < 9; i++) { const yy = 800 + i * 52; linea(850, yy, i % 4 ? 900 : 940, yy, C.hojaClara, 7); }
    lata(430, y, 280, { tapa: C.rojo });
    txt('?', 690, y + 80, 220, { color: C.hojaClara });
  },
  peso(u, d) {
    fondo(C.blanco);
    titular(['EL AIRE', 'PESA'], 290, { color: C.negro });
    aire(230, 850, 660, 1020, 150, u, C.hoja);
    const baja = salida(tramo(u, d * .3, d * .65));
    flechon(W / 2, 760, mez(800, 990, baja), C.rojo, 52);
    lata(W / 2, 1100, 210, { cuerpo: C.negro, tapa: C.rojo, hueco: C.blanco });
  },
  sube(u, d) {
    fondo(C.rojo);
    titular(['MÁS ARRIBA,', 'MENOS AIRE'], 290);
    const k = suave(tramo(u, d * .15, d * .85)), y = mez(1120, 800, k);
    aire(250, 830, 610, y - 100, Math.round(mez(170, 45, k)), u, C.blanco);
    lata(W / 2, y, 190, { tapa: C.negro });
    linea(90, 1225, W - 90, 1225, C.blanco, 10);
  },
  presion(u, d) {
    fondo(C.negro);
    titular(['BAJA LA', 'PRESIÓN'], 290);
    // una aguja que cae, sin escala: no es una lectura
    const cx = W / 2, cy = 1100, r = 340, a = mez(-.5, -2.65, suave(tramo(u, .2, d * .8)));
    ctx.strokeStyle = C.blanco; ctx.lineWidth = 18; ctx.beginPath(); ctx.arc(cx, cy, r, Math.PI, 2 * Math.PI); ctx.stroke();
    for (let i = 0; i <= 10; i++) { const b = Math.PI + i * Math.PI / 10; linea(cx + (r - 70) * Math.cos(b), cy + (r - 70) * Math.sin(b), cx + (r - 24) * Math.cos(b), cy + (r - 24) * Math.sin(b), C.blanco, 8); }
    linea(cx, cy, cx + (r - 60) * Math.cos(a), cy + (r - 60) * Math.sin(a), C.hojaClara, 24);
    punto(cx, cy, 34, C.hojaClara);
    peq('menos', cx - r, cy + 70, { al: 'left' }); peq('más', cx + r, cy + 70, { al: 'right' });
  },
  regla(u, d) {
    fondo(C.hojaOscura);
    titular(['1 hPa', 'CADA 8 m'], 290, { max: 190 });
    const x = 330, y0 = 1220, paso = 140, k = tramo(u, .2, d * .85), n = Math.min(3, Math.floor(k * 3 + .001));
    linea(x, y0, x, y0 - paso * 3, C.blanco, 10);
    for (let i = 0; i <= 3; i++) {
      linea(x - 40, y0 - i * paso, x + 40, y0 - i * paso, C.blanco, 10);
      peq(i ? `${i * 8} m` : 'suelo', x - 70, y0 - i * paso + 16, { al: 'right', tam: 52 });
      if (i && n >= i) peq(`−${i} hPa`, 860, y0 - i * paso + 20, { al: 'right', tam: 68, color: C.hojaClara, peso: 900 });
    }
    lata(470, y0 - paso * 3 * suave(k) - 62, 124, { tapa: C.rojo });
  },
  sensor(u, d) {
    fondo(C.blanco);
    titular(['RESTA DOS', 'PRESIONES'], 290, { color: C.rojo });
    const k = salida(tramo(u, .2, .9)), kb = salida(tramo(u, d * .45, d * .7));
    lata(230, mez(1110, 760, suave(tramo(u, .2, d * .7))), 190, { cuerpo: C.negro, tapa: C.rojo, hueco: C.blanco });
    linea(90, 1215, 990, 1215, C.negro, 10);
    ctx.globalAlpha = k; peq('La del suelo', 430, 1105, { color: C.negro, tam: 58 }); peq('se apunta antes de volar', 430, 1165, { color: C.negro, tam: 40, peso: 600 });
    ctx.globalAlpha = kb; peq('La de ahora', 430, 780, { color: C.negro, tam: 58 }); peq('la mide un BME280', 430, 840, { color: C.negro, tam: 40, peso: 600 }); ctx.globalAlpha = 1;
    if (kb > 0) flechon(600, 900, mez(890, 1035, kb), C.hoja, 30);
  },
  final(u, d) {
    fondo(C.rojo);
    titular(['FALTA', 'PROBARLO'], 330);
    lata(W / 2, 935, 340, { tapa: C.negro });
    peq('Newton_CanSat', W / 2, 1215, { al: 'center' });
  },
};

export default { w: 1080, h: 1920, async preparar() {}, pintar: (t, plan) => pintarReel(escenas, plan, t) };
