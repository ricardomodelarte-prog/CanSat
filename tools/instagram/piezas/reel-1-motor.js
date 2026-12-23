// Reel 1 · Un motor sin piezas móviles
import { C, ctx, W, H, fondo, txt, encaja, punto, linea, lim, mez, tramo, salida, suave, caida, azar, propulsor, engranaje, helice, piston, clip, cargar, duotono, pintarReel } from '../lienzo.js';
import { cargarModelo, modelo, soloPropulsor, soloExterior } from '../modelo.js';

const X = 70;                                   // margen izquierdo de los titulares
const FOTO = '/privado-instagram/fotos/trabajo/IMG_3630.jpg', RECORTE = [560, 440, 1440, 2560];   // manos y teclado, sin caras
const titular = (l, y, o = {}) => { const t = encaja(l, o.w ?? 860, o.max ?? 170); txt(l, X, y + t * .72, t, o); return y + t * l.length * .98; };

const escenas = {
  // Se caen la hélice, el pistón y el engranaje: queda lo que de verdad lleva el motor.
  motor(u, d) {
    fondo(C.rojo);
    titular(['UN MOTOR', 'SIN PIEZAS', 'MÓVILES'], 290);
    const k = salida(tramo(u, .5, 1.6)), w = 1080, h = 900;
    ctx.drawImage(modelo(w, h, { ver: soloPropulsor, az: -112 + u * 5, el: 27, centro: [0, 0, 13], alto: mez(84, 78, k) }), 0, 525);
    const piezas = [[helice, 330, 930, 320, .2, .62], [piston, 850, 850, 200, .35, .42], [engranaje, 730, 1110, 175, .1, .22]];
    for (const [f, x, y, r, g, t0] of piezas) {
      const c = caida(u, t0, 6200); f(x, y + c, r, g + Math.max(0, u - t0) * 1.6 * (x < 500 ? -1 : 1), C.negro);
    }
  },
  // La lata cae y se para; las cotas dicen cuánto mide.
  lata(u, d) {
    fondo(C.blanco);
    const t1 = .5, y = u < t1 ? -900 + 900 * Math.pow(u / t1, 2) : 0, w = 900, h = 700, cx = 540, y0 = 600;
    const golpe = u > t1 ? 9 * Math.exp(-(u - t1) * 9) * Math.sin((u - t1) * 45) : 0;
    ctx.drawImage(modelo(w, h, { ver: soloExterior, az: -62 + 14 * suave(u / d), el: 6, centro: [0, 0, 62], alto: 156, cuerpo: C.rojo, tapa: C.negro }), cx - w / 2, y0 + y + golpe);
    // el texto va después: la lata pasa por detrás al caer y se sigue leyendo
    titular(['DENTRO DE', 'UNA LATA'], 290, { color: C.negro });
    txt('66 mm de ancho y 115 mm de alto', X, 578, 46, { color: C.negro, peso: 600, ancho: 'normal', esp: 0 });
  },
  hilo(u, d) {
    fondo(C.negro);
    titular(['UN HILO', 'DE 0,05 mm'], 290);
    propulsor(W / 2, 945, 16.5, u + 3, { hilo: suave(tramo(u, .1, .9)), anillo: 0, iones: 0, viento: 0 });
    // el aire que toca el hilo se carga: se vuelve verde
    const k = tramo(u, d * .38, d * .75);
    for (let i = 0; i < 44 * k; i++) {
      const a = azar(i * 3) * 6.283, p = Math.PI / 3, r = 21 * Math.cos(p / 2) / Math.cos(((a - .26) % p + p) % p - p / 2), s = 16.5, f = .4 * Math.sin(u * 9 + i);
      punto(W / 2 + (r + f) * Math.cos(a) * s, 945 - 10.8 * s + (r + f) * Math.sin(a) * .3 * s + 16 * azar(i) - 8, 12, C.hojaClara);
    }
    aviso();
  },
  anillo(u, d) {
    fondo(C.negro);
    titular(['UN ANILLO', 'Y SALE VIENTO'], 290);
    propulsor(W / 2, 945, 16.5, u + 3, { anillo: suave(tramo(u, .05, .7)), iones: tramo(u, .2, 1), viento: suave(tramo(u, d * .45, d * .7)) });
    aviso();
  },
  // Balanza de juguete: el clip pesa más que el empuje.
  clip(u, d) {
    fondo(C.hojaOscura);
    titular(['¿EMPUJA', 'MUCHO?'], 290);
    const k = suave(tramo(u, d * .3, d * .52)), g = .2 * k, cx = W / 2, cy = 1045, L = 350;
    ctx.fillStyle = C.blanco; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx - 80, cy + 165); ctx.lineTo(cx + 80, cy + 165); ctx.fill();
    const a = [cx - L * Math.cos(g), cy + L * Math.sin(g)], b = [cx + L * Math.cos(g), cy - L * Math.sin(g)];
    linea(...a, ...b, C.blanco, 22);
    clip(a[0] + 40, a[1] - 185, 340, -.08 * k, C.blanco);
    // el empuje: una flecha de viento pequeña
    const by = b[1] - 30;
    for (let i = -1; i < 2; i++) flecha(b[0] - 60 + i * 62, by - 150, by - 20, C.hojaClara);
    if (u > d * .5) {
      txt('0,1-0,2 g', W - 90, 700, 92, { al: 'right', color: C.hojaClara });
      txt('de empuje (calculado, sin medir)', W - 90, 757, 40, { al: 'right', peso: 600, ancho: 'normal', esp: 0 });
    }
  },
  aire(u, d) {
    fondo(C.blanco);
    titular(['¿Y CON', 'MENOS AIRE?'], 290, { color: C.rojo });
    const quita = suave(tramo(u, d * .25, d * .7)), y0 = 600, a = 590;
    for (const [i, x] of [[0, 70], [1, 570]]) {
      ctx.fillStyle = C.rojo; ctx.fillRect(x, y0, 440, a);
      for (let n = 0; n < 88; n++) {
        const fuera = i && azar(n + 5) < .55 * quita;
        if (fuera) continue;
        const px = x + 30 + 380 * azar(n * 2 + i), py = y0 + 30 + (a - 60) * azar(n * 5 + 2 + i);
        punto(px + 7 * Math.sin(u * 3 + n), py + 7 * Math.cos(u * 2.6 + n * 2), 12, C.blanco);
      }
    }
    txt('Abajo', 70, y0 - 24, 46, { color: C.negro, peso: 700, ancho: 'normal' });
    txt('Más arriba (exagerado)', 570, y0 - 24, 40, { color: C.negro, peso: 700, ancho: 'normal', esp: -.01 });
  },
  equipo(u, d) {
    const z = 1 + .05 * u / d;
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.drawImage(duotono(FOTO, RECORTE, W, H, '#4A0009', '#F2B9BE', 1.3), -W / 2, -H / 2); ctx.restore();
    ctx.fillStyle = C.rojo; ctx.fillRect(0, 0, W, 800);
    titular(['TODAVÍA', 'NO ESTÁ', 'MONTADO'], 290);
    txt('Newton_CanSat · IES Isaac Newton, Madrid', X, 760, 38, { peso: 600, ancho: 'normal', esp: 0 });
  },
};
// flecha de viento hacia abajo
function flecha(x, y1, y2, c) { linea(x, y1, x, y2 - 22, c, 13); ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(x - 23, y2 - 26); ctx.lineTo(x + 23, y2 - 26); ctx.lineTo(x, y2); ctx.fill(); }
function aviso() { txt('Lleva alta tensión: no se prueba en casa', X, 600, 42, { peso: 600, ancho: 'normal', esp: 0, color: C.hojaClara }); }

export default { w: 1080, h: 1920, async preparar(base) { await Promise.all([cargarModelo(base), cargar(FOTO)]); }, pintar: (t, plan) => pintarReel(escenas, plan, t) };
