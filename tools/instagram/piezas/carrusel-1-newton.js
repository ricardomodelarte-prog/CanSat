// Carrusel 1 · Newton vio caer una manzana (6 imágenes, 1080 x 1350)
import { C, ctx, W, H, fondo, txt, encaja, cota, punto, linea, azar, propulsor, cargar, duotono } from '../lienzo.js';
import { cargarModelo, modelo, soloExterior } from '../modelo.js';
import { lata } from '../figuras.js';

const X = 80, FOTO = '/privado-instagram/fotos/trabajo/IMG_3630.jpg', RECORTE = [520, 1650, 1370, 1370];   // manos y teclado: sin caras y sin texto legible en la pantalla
const tit = (l, y, o = {}) => { const t = encaja(l, o.w ?? W - 2 * X, o.max ?? 150); txt(l, X, y + t * .72, t, { margen: 60, ...o }); return y + t * l.length * .98; };
const par = (l, y, o = {}) => txt(l, X, y, 44, { peso: 500, ancho: 'normal', esp: 0, inter: 1.32, margen: 60, ...o });

function manzana(x, y, r) {      // una manzana cualquiera, a propósito distinta de la del logo del centro
  ctx.save(); ctx.translate(x, y); ctx.fillStyle = C.rojo; ctx.beginPath();
  ctx.moveTo(0, -r * .72); ctx.bezierCurveTo(r * .35, -r * 1.12, r * 1.12, -r * .95, r, -r * .05); ctx.bezierCurveTo(r * .92, r * .62, r * .45, r * 1.08, 0, r * .88);
  ctx.bezierCurveTo(-r * .45, r * 1.08, -r * .92, r * .62, -r, -r * .05); ctx.bezierCurveTo(-r * 1.12, -r * .95, -r * .35, -r * 1.12, 0, -r * .72); ctx.fill();
  ctx.strokeStyle = C.tronco; ctx.lineWidth = r * .13; ctx.beginPath(); ctx.moveTo(0, -r * .66); ctx.quadraticCurveTo(r * .02, -r * 1.05, r * .2, -r * 1.25); ctx.stroke(); ctx.restore();
}
export function paracaidas(x, y, r, c) {   // y: enganche de abajo
  const top = y - r * 1.75;
  ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, top, r, Math.PI, 0); ctx.closePath(); ctx.fill();
  for (const k of [-1, -.34, .34, 1]) linea(x + r * k, top, x, y, c, 4);
}
const rayas = (x, y, n, sep, l, c) => { for (let i = 0; i < n; i++) linea(x + (i - (n - 1) / 2) * sep, y - l * (.6 + .4 * azar(i + 3)), x + (i - (n - 1) / 2) * sep, y, c, 8); };

const laminas = [
  () => {
    fondo(C.blanco); ctx.fillStyle = C.rojo; ctx.fillRect(0, H / 2, W, H / 2);
    tit(['NEWTON', 'VIO CAER', 'UNA', 'MANZANA.'], 90, { color: C.negro, w: 640, max: 128 });
    rayas(880, 285, 3, 60, 200, C.rojo); manzana(880, 440, 125);
    tit(['NOSOTROS', 'QUEREMOS', 'SOLTAR', 'UNA LATA.'], H / 2 + 85, { w: 640, max: 128 });
    rayas(880, H / 2 + 165, 3, 60, 130, C.blanco);
    ctx.save(); ctx.translate(880, H / 2 + 390); ctx.rotate(.12); ctx.drawImage(modelo(700, 560, { ver: soloExterior, az: -62, el: 8, centro: [0, 0, 60], alto: 165 }), -350, -280); ctx.restore();
  },
  () => {
    fondo(C.rojo);
    tit(['ESTO ES', 'UN CANSAT'], 90);
    par(['Un satélite de prácticas del tamaño', 'de una lata. Lo sueltan desde lo alto', 'y baja en paracaídas.'], 450, {});
    paracaidas(300, 985, 125, C.blanco);
    ctx.drawImage(modelo(620, 560, { ver: soloExterior, az: -62, el: 5, centro: [0, 0, 60], alto: 215 }), -10, 860);
    const pm = 560 / 215, y1 = 860 + 280 - 55 * pm, y2 = y1 + 115 * pm;
    cota(470, y1, 470, y2, C.blanco); txt('115 mm', 540, (y1 + y2) / 2 - 62, 84, { ancho: 'normal' });
    txt('de alto', 540, (y1 + y2) / 2 - 8, 46, { peso: 500, ancho: 'normal', esp: 0 });
    txt('66 mm', 540, (y1 + y2) / 2 + 92, 84, { ancho: 'normal' }); txt('de ancho', 540, (y1 + y2) / 2 + 146, 46, { peso: 500, ancho: 'normal', esp: 0 });
  },
  () => {
    fondo(C.negro);
    tit(['MIENTRAS CAE,', 'MIDE EL AIRE'], 90);
    // la lata dibujada mandando ondas: no depende de cómo quede el interior
    lata(715, 800, 400, { tapa: C.rojo });
    for (let i = 0; i < 3; i++) {
      ctx.save(); ctx.globalAlpha = 1 - i * .3; ctx.strokeStyle = C.blanco; ctx.lineWidth = 16;
      ctx.beginPath(); ctx.arc(850, 690, 60 + 62 * i, -.62, .62); ctx.stroke(); ctx.restore();
    }
    ['Temperatura', 'Presión', 'Humedad'].forEach((p, i) => txt(p, X, 560 + i * 92, 70, { ancho: 'normal', color: C.hojaClara }));
    par(['Está pensado para', 'mandar los datos', 'por radio una vez', 'por segundo y', 'guardarlos en una', 'tarjeta microSD.'], 890);
  },
  () => {
    fondo(C.hojaOscura);
    tit(['ABAJO LLEVA', 'UN MOTOR', 'SIN HÉLICES'], 90, { max: 130 });
    propulsor(335, 790, 11, 2.35, { inc: .3 });
    const n = (a, b, y) => { txt(a, 640, y, 56, { ancho: 'normal' }); txt(b, 640, y + 54, 40, { peso: 500, ancho: 'normal', esp: 0, inter: 1.25 }); };
    n('El hilo', ['carga el aire con', 'electricidad.'], 680); n('El anillo', ['atrae ese aire, que', 'empuja al resto.'], 870); n('Y sale viento', ['sin mover ninguna', 'pieza.'], 1060);
    txt(['Usa alta tensión: no se prueba en casa.', 'Nosotros, solo con nuestro mentor delante.'], X, 1232, 40, { inter: 1.25, peso: 600, ancho: 'normal', esp: 0, color: C.blanco });
  },
  () => {
    fondo(C.blanco);
    tit(['¿EMPUJA MENOS', 'SI HAY MENOS', 'AIRE?'], 90, { color: C.rojo, max: 130 });
    const y0 = 555, a = 390;
    for (const [i, x] of [[0, X], [1, 560]]) {
      ctx.fillStyle = C.rojo; ctx.fillRect(x, y0, 440, a);
      for (let k = 0; k < (i ? 24 : 63); k++) { const m = i ? 6 : 9, q = i ? 4 : 7; punto(x + 440 * (k % m + .22 + .56 * azar(k * 2 + i)) / m, y0 + a * (Math.floor(k / m) + .22 + .56 * azar(k * 5 + 2 + i)) / q, 12, C.blanco); }
      txt(i ? 'Más arriba (exagerado)' : 'Abajo', x, y0 - 22, 38, { color: C.negro, peso: 700, ancho: 'normal', esp: 0 });
    }
    par(['Creemos que sí. A 1.000 m de altura hay', 'un 9 % menos de aire (calculado).', 'También queremos medir el empuje en', 'tierra, dentro de una campana de vacío.'], 1040, { color: C.negro, });
  },
  () => {
    fondo(C.rojo);
    ctx.drawImage(duotono(FOTO, RECORTE, W, 1080, '#4A0009', '#F2B9BE', 1.3), 0, 610);
    ctx.fillStyle = C.rojo; ctx.fillRect(0, 0, W, 660);
    tit(['SOMOS SEIS Y', 'EMPEZAMOS', 'DE CERO'], 90, { max: 130 });
    par(['1.º de Bachillerato, IES Isaac Newton (Madrid).', 'Todavía no hay nada montado.', 'Síguenos y mira si lo conseguimos.'], 508, {});
  },
];
export default { w: 1080, h: 1350, laminas, async preparar(base) { await Promise.all([cargarModelo(base), cargar(FOTO)]); }, pintar: t => laminas[t]() };
