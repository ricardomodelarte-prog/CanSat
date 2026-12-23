// Reel 3 · Nuestro primer diseño no cabía. Usa las imágenes de mecanica/render/imagenes: son el diseño que falló.
import { C, ctx, W, H, fondo, txt, encaja, mide, linea, punto, cota, lim, mez, tramo, salida, suave, cargar, pintarReel } from '../lienzo.js';

const X = 70, R = '/mecanica/render/imagenes/';
const titular = (l, y, o = {}) => { const t = encaja(l, o.w ?? 860, o.max ?? 170); txt(l, X, y + t * .72, t, o); return y + t * l.length * .98; };
const IMG = {};
const ARCHIVOS = ['01-exterior', '02b-corte', '04-electronica-placa-B', '04b-electronica-placa-A'];

// Dibuja el trozo de la imagen centrado en (cx, cy), de `ancho` píxeles de origen, en la franja de pantalla [y0, H].
function recorte(n, cx, cy, ancho, y0 = 640) {
  const h = ancho * (H - y0) / W;
  ctx.drawImage(IMG[n], cx - ancho / 2, cy - h / 2, ancho, h, 0, y0, W, H - y0);
  return (x, y) => [(x - cx + ancho / 2) * W / ancho, y0 + (y - cy + h / 2) * W / ancho];
}
function cabecera(color, lineas, o = {}) { ctx.fillStyle = color; ctx.fillRect(0, 0, W, 640); titular(lineas, 265, o); }
// rótulo fijo sobre la imagen: que nadie crea que este es el diseño que va a volar
function sello() {
  const t = 'Primer diseño (el que falló) · dibujo 3D', m = mide(t, 36, 700, 'normal', 0);
  ctx.fillStyle = C.blanco; ctx.fillRect(X - 18, 658, m + 36, 58); txt(t, X, 700, 36, { color: C.negro, peso: 700, ancho: 'normal', esp: 0 });
}
// el fusible F1 en la imagen exterior (píxeles de 01-exterior.png)
function exterior(k) {
  const P = recorte('01-exterior', mez(1010, 900, k), mez(2428, 2355, k), mez(960, 720, k));
  return P;
}
function aro(x, y, r, k) {
  if (k <= 0) return;
  ctx.strokeStyle = C.rojo; ctx.lineWidth = 16; ctx.beginPath(); ctx.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * k); ctx.stroke();
}

const escenas = {
  gancho(u, d) {
    fondo(C.rojo);
    const P = exterior(.45 * suave(u / d));
    cabecera(C.rojo, ['NO', 'CABÍA'], { max: 215 });
    sello();
    const [x, y] = P(615, 2135);
    aro(x, y, Math.min(100, x - 12), 1);
  },
  fusible(u, d) {
    fondo(C.negro);
    const P = exterior(.45 + .55 * salida(tramo(u, 0, .9)));
    cabecera(C.negro, ['6,9 mm', 'DE MÁS'], { max: 190 });
    sello();
    const [x, y] = P(615, 2135), [borde] = P(668, 2135), [punta] = P(563, 2135);
    aro(x, y, Math.min(110, x - 12), salida(tramo(u, .1, .6)));
    // la cota: desde la pared del cuerpo hasta el extremo del fusible
    if (u > .5) { cota(punta, y + 190, borde, y + 190, C.rojo, salida(tramo(u, .5, 1)), 10, 34); txt('F1, el fusible', Math.max(X, punta - 10), y + 265, 46, { color: C.negro, peso: 800, ancho: 'normal', esp: 0 }); }
  },
  choques(u, d) {
    fondo(C.blanco);
    recorte('04-electronica-placa-B', 1880 + 60 * suave(u / d), 1100, mez(1180, 1000, suave(u / d)));
    cabecera(C.blanco, ['CHOQUES'], { color: C.rojo });
    const n = Math.round(97 * suave(tramo(u, .1, 1.5)));
    txt(String(n), X - 6, 615, 250, { color: C.negro });
    sello();
  },
  cables(u, d) {
    fondo(C.hojaOscura);
    recorte('04b-electronica-placa-A', 1850, mez(950, 1250, suave(u / d)), 1000);
    cabecera(C.hojaOscura, ['13 DE 49', 'CABLES'], { max: 185 });
    sello();
  },
  antes(u, d) {
    fondo(C.rojo);
    recorte('02b-corte', 1900, mez(1500, 700, suave(u / d)), 1180);
    cabecera(C.rojo, ['VISTO', 'A TIEMPO'], { max: 180 });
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

export default {
  w: 1080, h: 1920,
  async preparar() {
    for (const n of ARCHIVOS) IMG[n] = await cargar(R + n + '.png');
    // en la imagen exterior se borra la línea del rótulo que llega al fusible, copiando el fondo de justo debajo
    const o = new OffscreenCanvas(IMG['01-exterior'].width, IMG['01-exterior'].height), c = o.getContext('2d');
    c.drawImage(IMG['01-exterior'], 0, 0);
    c.drawImage(IMG['01-exterior'], 380, 2185, 180, 60, 380, 2122, 180, 60);
    IMG['01-exterior'] = o;
  },
  pintar: (t, plan) => pintarReel(escenas, plan, t),
};
