// Reel 3 · Nuestro primer diseño no cabía. El modelo 3D es el del diseño que falló (mecanica/render, sin v4), dibujado sin rótulos.
// Si preparar.py --modelo trae otro diseño, este reel ya no se debe volver a exportar.
import { C, ctx, W, H, fondo, txt, encaja, mide, linea, cota, lim, mez, tramo, salida, suave, pintarReel } from '../lienzo.js';
import { cargarModelo, modelo, proyecta, centroDe } from '../modelo.js';

const X = 70;
const titular = (l, y, o = {}) => { const t = encaja(l, o.w ?? 860, o.max ?? 170); txt(l, X, y + t * .72, t, o); return y + t * l.length * .98; };
const Y0 = 640, ALTO = 1920 - Y0;                 // el modelo ocupa la pantalla por debajo del titular
const sinCuerpo = m => !['Cuerpo', 'Tornillos M3'].includes(m.ref);

// Dibuja el modelo debajo del titular y devuelve dónde cae en la pantalla un punto del espacio (mm).
function vista(o) {
  ctx.drawImage(modelo(W, ALTO, o), 0, Y0);
  return p => { const [x, y] = proyecta(p, W, ALTO); return [x, y + Y0]; };
}
// rótulo fijo: que nadie crea que este es el diseño que va a volar
function sello() {
  const t = 'Primer diseño (el que falló) · dibujo 3D', m = mide(t, 36, 700, 'normal', 0);
  ctx.fillStyle = C.blanco; ctx.fillRect(X - 18, 668, m + 36, 58); txt(t, X, 710, 36, { color: C.negro, peso: 700, ancho: 'normal', esp: 0 });
}
function aro(x, y, r, k, c) {
  if (k <= 0) return;
  ctx.strokeStyle = c; ctx.lineWidth = 14; ctx.beginPath(); ctx.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * k); ctx.stroke();
}
// La cámara mira de modo que el fusible F1 quede de perfil, a la izquierda. `k` acerca.
function fusibleVisto(k) {
  const f = centroDe('F1'), th = Math.atan2(f[1], f[0]), r = mez(14, 24, k);
  const P = vista({ az: th * 180 / Math.PI + 84, el: 7, centro: [r * Math.cos(th), r * Math.sin(th), f[2] - mez(23, 16, k)], alto: mez(98, 66, k), cuerpo: C.blanco });
  const en = radio => P([radio * Math.cos(th), radio * Math.sin(th), f[2]]);
  return { centro: en(Math.hypot(f[0], f[1])), pared: en(33), punta: en(39.9) };     // 33 mm es la pared; sobresale 6,9 mm
}

const escenas = {
  gancho(u, d) {
    fondo(C.rojo);
    const F = fusibleVisto(.35 * suave(u / d));
    titular(['NO', 'CABÍA'], 265, { max: 215 });
    sello();
    aro(...F.centro, 90, 1, C.negro);
  },
  fusible(u, d) {
    fondo(C.negro);
    const F = fusibleVisto(.35 + .65 * salida(tramo(u, 0, .9)));
    titular(['6,9 mm', 'DE MÁS'], 265, { max: 190 });
    sello();
    aro(...F.centro, 122, salida(tramo(u, .1, .6)), C.rojo);
    // la cota: desde la pared del cuerpo hasta el extremo del fusible
    if (u > .5) {
      const y = F.centro[1] + 150;
      cota(F.punta[0], y, F.pared[0], y, C.rojo, salida(tramo(u, .5, 1)), 10, 34);
      const t = 'F1, el fusible', x = Math.max(X, F.punta[0] - 10);
      ctx.fillStyle = C.blanco; ctx.fillRect(x - 14, y + 32, mide(t, 46, 800, 'normal', 0) + 28, 64);
      txt(t, x, y + 80, 46, { color: C.negro, peso: 800, ancho: 'normal', esp: 0 });
    }
  },
  choques(u, d) {
    fondo(C.blanco);
    vista({ ver: sinCuerpo, az: -96 + 14 * suave(u / d), el: 9, centro: [0, 0, 78], alto: mez(108, 98, suave(u / d)) });
    txt(String(Math.round(97 * suave(tramo(u, .1, 1.5)))), X - 6, 455, 230, { color: C.negro });
    titular(['CHOQUES'], 500, { color: C.rojo, max: 100 });
    sello();
  },
  cables(u, d) {
    fondo(C.hojaOscura);
    vista({ ver: sinCuerpo, az: 82 + 16 * suave(u / d), el: 9, centro: [0, 0, 80], alto: mez(104, 96, suave(u / d)) });
    titular(['13 DE 49', 'CABLES'], 265, { max: 185 });
    sello();
  },
  antes(u, d) {
    fondo(C.rojo);
    vista({ ver: sinCuerpo, az: -52 + 40 * suave(u / d), el: 8, centro: [0, 0, 62], alto: 150 });
    titular(['VISTO', 'A TIEMPO'], 265, { max: 180 });
    sello();
  },
  final(u, d) {
    fondo(C.negro);
    const k = salida(tramo(u, 0, .6));
    titular(['LO ESTAMOS', 'REDISEÑANDO'], 330);
    // el hueco del diseño nuevo: un plano en blanco que se va trazando
    const cx = W / 2, y0 = 790, w = 220, h = w * 115 / 66, p = salida(tramo(u, .3, 1.8));
    ctx.save(); ctx.setLineDash([26, 18]); ctx.lineDashOffset = -u * 30; ctx.strokeStyle = C.hojaClara; ctx.lineWidth = 7;
    ctx.globalAlpha = p; ctx.strokeRect(cx - w / 2, y0, w, h); ctx.restore();
    cota(cx - w / 2, y0 - 46, cx + w / 2, y0 - 46, C.blanco, k, 6, 20);
    txt('Newton_CanSat', W / 2, 1230, 44, { peso: 700, ancho: 'normal', esp: 0, al: 'center' });
  },
};

export default { w: 1080, h: 1920, preparar: base => cargarModelo(base), pintar: (t, plan) => pintarReel(escenas, plan, t) };
