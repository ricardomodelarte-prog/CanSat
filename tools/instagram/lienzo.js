// Lienzo común de las piezas de Instagram: colores, texto, movimiento, subtítulos.
// Todo se dibuja en función del tiempo t (s), sin azar: el mismo t da siempre el mismo fotograma.

export const C = {
  rojo: '#C90118',      // manzana del logo del IES Isaac Newton
  hoja: '#5A8054',      // hoja
  tronco: '#823B2C',    // tronco
  negro: '#140A08',     // letras del logo (negro) con un punto del tronco
  blanco: '#FFFFFF',
  hojaClara: '#A9D39F', // la hoja aclarada para que se vea sobre negro
  hojaOscura: '#3F5F3A',// la hoja oscurecida para llevar letra blanca encima
};

export let ctx, W, H;
export function abrir(lienzo) { ctx = lienzo.getContext('2d'); W = lienzo.width; H = lienzo.height; }

// ---------------------------------------------------------------- movimiento
export const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mez = (a, b, k) => a + (b - a) * k;
export const tramo = (t, a, b) => lim((t - a) / (b - a));
export const salida = k => 1 - Math.pow(1 - lim(k), 4);          // llega y frena
export const suave = k => { k = lim(k); return k * k * (3 - 2 * k); };
export const azar = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
// Caída libre: sale en t0, con g en píxeles/s²; devuelve cuánto ha bajado.
export const caida = (t, t0, g = 5200, v0 = 0) => { const u = Math.max(0, t - t0); return v0 * u + g * u * u / 2; };

// ---------------------------------------------------------------- dibujo
export function fondo(c) { ctx.fillStyle = c; ctx.fillRect(0, 0, W, H); }

export function letra(tam, peso = 900, ancho = 'expanded', esp = -0.02) {
  ctx.font = `${peso} ${tam}px Archivo`;
  ctx.fontStretch = ancho;
  ctx.letterSpacing = `${tam * esp}px`;
}

// Texto en líneas. `y` es la línea base de la primera. Avisa si algo se sale del margen.
export function txt(lineas, x, y, tam, { color = C.blanco, peso = 900, ancho = 'expanded', esp = -0.02, inter = .98, al = 'left', margen = 40 } = {}) {
  if (typeof lineas === 'string') lineas = [lineas];
  ctx.save();
  letra(tam, peso, ancho, esp);
  ctx.fillStyle = color; ctx.textAlign = al; ctx.textBaseline = 'alphabetic';
  lineas.forEach((l, i) => {
    const m = ctx.measureText(l).width, x0 = al === 'center' ? x - m / 2 : al === 'right' ? x - m : x;
    if (x0 < margen - 1 || x0 + m > W - margen + 1) (window.avisos ??= new Set()).add(`«${l}» se sale: ${Math.round(x0)}-${Math.round(x0 + m)} de ${W}`);
    ctx.fillText(l, x, y + i * tam * inter);
  });
  ctx.restore();
}
export function mide(l, tam, peso = 900, ancho = 'expanded', esp = -0.02) { ctx.save(); letra(tam, peso, ancho, esp); const m = ctx.measureText(l).width; ctx.restore(); return m; }

export function linea(x1, y1, x2, y2, c, g = 6) { ctx.strokeStyle = c; ctx.lineWidth = g; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); }
export function punto(x, y, r, c) { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); }

// Cota de dibujo técnico: línea con topes que crece desde el centro.
export function cota(x1, y1, x2, y2, c, k = 1, g = 7, tope = 26) {
  const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
  const a = [mez(mx, x1, k), mez(my, y1, k)], b = [mez(mx, x2, k), mez(my, y2, k)];
  linea(...a, ...b, c, g);
  const v = Math.abs(x2 - x1) < 1;
  for (const p of [a, b]) v ? linea(p[0] - tope, p[1], p[0] + tope, p[1], c, g) : linea(p[0], p[1] - tope, p[0], p[1] + tope, c, g);
}

const fotos = {};
export function cargar(url) {
  return fotos[url] ??= new Promise((ok, mal) => { const i = new Image(); i.onload = () => { fotos[url + '#'] = i; ok(i); }; i.onerror = () => mal(new Error('no se puede leer ' + url)); i.src = url; });
}
// Foto a dos tintas: las sombras van a un color y las luces a otro. Recorte r = [x, y, ancho, alto] en píxeles de la foto.
const tintas = {};
export function duotono(url, r, w, h, oscuro, claro, contraste = 1.25) {
  const k = [url, r, w, h, oscuro, claro].join();
  if (tintas[k]) return tintas[k];
  const o = new OffscreenCanvas(w, h), c = o.getContext('2d');
  c.filter = `grayscale(1) contrast(${contraste})`;
  c.drawImage(fotos[url + '#'], ...r, 0, 0, w, h);
  c.filter = 'none';
  const d = c.getImageData(0, 0, w, h), n = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)), A = n(oscuro), B = n(claro);
  for (let i = 0; i < d.data.length; i += 4) { const v = d.data[i] / 255; for (let j = 0; j < 3; j++) d.data[i + j] = mez(A[j], B[j], v); }
  c.putImageData(d, 0, 0);
  return tintas[k] = o;
}

// ---------------------------------------------------------------- escenas y subtítulos
// Cada escena recibe (u, d): segundos desde que empieza y lo que dura. Usa u/d para lo que
// acompaña a la voz y u para lo que tiene velocidad propia (una caída, por ejemplo).
export function pintarReel(escenas, plan, t) {
  const i = Math.max(0, plan.escenas.findLastIndex(e => t >= e.ini - 1e-6)), e = plan.escenas[i];
  const u = t - e.ini, d = e.fin - e.ini, C_ = .24;      // el corte: la escena nueva cae encima
  if (i > 0 && u < C_) {
    const a = plan.escenas[i - 1];
    ctx.save(); escenas[a.id](a.fin - a.ini + u, a.fin - a.ini); ctx.restore();
    const y = -H * (1 - Math.pow((u + 1 / 30) / (C_ + 1 / 30), 2));
    ctx.save(); ctx.translate(0, y); ctx.beginPath(); ctx.rect(0, 0, W, H); ctx.clip();
    escenas[e.id](u, d); ctx.restore();
  } else { ctx.save(); escenas[e.id](u, d); ctx.restore(); }
  subtitulo(plan.subs.find(s => t >= s.ini - 1e-6 && t < s.fin - 1e-6));
}

// Subtítulos: en el tercio inferior, por encima de la interfaz de Instagram (que tapa los 420 px de abajo).
export const SUB = { y: 1385, tam: 58 };
function subtitulo(s) {
  if (!s) return;
  const alto = SUB.tam * 1.34;
  s.lineas.forEach((l, i) => {
    const m = mide(l, SUB.tam, 700, 'normal', 0), y = SUB.y + (i - (s.lineas.length - 1)) * alto;
    ctx.fillStyle = C.negro; ctx.fillRect(W / 2 - m / 2 - 26, y - alto * .77, m + 52, alto + 1);
    txt(l, W / 2, y, SUB.tam, { peso: 700, ancho: 'normal', esp: 0, al: 'center', margen: 100 });
  });
}

// ---------------------------------------------------------------- el propulsor en esquema (hilo y anillo)
// Vista en perspectiva simple: x de lado, z hacia arriba, `inc` achata los círculos.
export function propulsor(cx, cy, esc, t, { hilo = 1, anillo = 1, iones = 1, viento = 1, neutro = C.blanco, colAnillo = '#D9D3CF', inc = .3, sep = 12 } = {}) {
  const P = (r, a, z) => [cx + r * Math.cos(a) * esc, cy - z * esc + r * Math.sin(a) * inc * esc];
  const RH = 21, RA = 22.5, zH = sep * .9, zA = -sep * .9;
  const hex = (s = 1) => Array.from({ length: 7 }, (_, i) => P(RH, i * Math.PI / 3 * s + .26, zH));
  const enHex = a => { const p = Math.PI / 3, k = ((a - .26) % p + p) % p; return RH * Math.cos(p / 2) / Math.cos(k - p / 2); };
  // aire en reposo alrededor, que el viento arrastra hacia abajo
  const N = 90;
  for (let i = 0; i < N; i++) {
    const a = azar(i) * 6.283, r = 25 * Math.sqrt(azar(i + 300));
    const z0 = 34 * azar(i + 600) - 12, z = z0 - viento * 0 + .6 * Math.sin(t * 1.7 + i);
    const [x, y] = P(r, a, z);
    if (z > zA) punto(x, y, 5, neutro + '66');
  }
  const arco = (a0, a1, g, c) => { ctx.strokeStyle = c; ctx.lineWidth = g; ctx.beginPath(); ctx.ellipse(cx, cy - zA * esc, RA * esc, RA * inc * esc, 0, a0, a1); ctx.stroke(); };
  if (anillo > 0) { arco(Math.PI, Math.PI + Math.PI * anillo, 4 * esc * .8, colAnillo); }
  // iones: del hilo al anillo
  const T = .55, NI = 110;
  if (iones > 0) for (let i = 0; i < NI * iones; i++) {
    const k = (t / T + azar(i + 50)) % 1, n = Math.floor(t / T + azar(i + 50)), a = azar(i * 7 + n * 13) * 6.283;
    const [x, y] = P(mez(enHex(a), RA, k), a, mez(zH, zA + 1, k * k * .55 + k * .45));
    punto(x, y, 9, C.hojaClara);
  }
  // viento: rayas que bajan por dentro del anillo
  if (viento > 0) for (let i = 0; i < 46; i++) {
    const k = (t / .8 + azar(i + 900)) % 1, n = Math.floor(t / .8 + azar(i + 900)), a = azar(i * 3 + n * 17) * 6.283, r = 19 * Math.sqrt(azar(i * 5 + n * 11));
    const z = mez(zH - 4, zA - 24, k), l = 5 * viento, [x, y] = P(r, a, z), g = Math.sin(Math.PI * k);
    ctx.globalAlpha = g * viento; linea(x, y - l * esc / 2, x, y + l * esc / 2, neutro, 6); ctx.globalAlpha = 1;
  }
  if (anillo > 0) arco(0, Math.PI * anillo, 4 * esc * .8, colAnillo);
  if (hilo > 0) {
    const h = hex(); ctx.strokeStyle = C.hojaClara; ctx.lineWidth = 5; ctx.lineJoin = 'round'; ctx.beginPath();
    const tot = 6 * hilo; ctx.moveTo(...h[0]);
    for (let i = 0; i < tot; i++) { const k = Math.min(1, tot - i); ctx.lineTo(mez(h[i][0], h[i + 1][0], k), mez(h[i][1], h[i + 1][1], k)); }
    ctx.stroke();
  }
  return P;
}

// Tamaño de letra para que la línea más larga mida `ancho` px (con un tope).
export function encaja(lineas, ancho, tope = 400, peso = 900, estilo = 'expanded', esp = -0.02) {
  return Math.min(tope, 100 * ancho / Math.max(...lineas.map(l => mide(l, 100, peso, estilo, esp))));
}

// ---------------------------------------------------------------- figuras planas
export function engranaje(x, y, r, giro, c, hueco) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(giro); ctx.fillStyle = c; ctx.beginPath();
  const n = 9;
  for (let i = 0; i < n; i++) {
    const p = 2 * Math.PI / n, a = i * p;
    [[a, .8], [a + p * .12, 1], [a + p * .42, 1], [a + p * .54, .8]].forEach(([b, k], j) => (i + j ? ctx.lineTo : ctx.moveTo).call(ctx, r * k * Math.cos(b), r * k * Math.sin(b)));
  }
  ctx.closePath(); ctx.moveTo(r * .34, 0); ctx.arc(0, 0, r * .34, 0, 2 * Math.PI, true); ctx.fill('evenodd'); ctx.restore();
}
export function helice(x, y, r, giro, c) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(giro); ctx.fillStyle = c;
  for (let i = 0; i < 3; i++) {
    ctx.rotate(2 * Math.PI / 3); ctx.beginPath(); ctx.moveTo(0, -r * .1);
    ctx.bezierCurveTo(r * .25, -r * .42, r * .72, -r * .42, r, -r * .12); ctx.bezierCurveTo(r * .98, r * .1, r * .5, r * .14, 0, r * .1); ctx.fill();
  }
  ctx.beginPath(); ctx.arc(0, 0, r * .17, 0, 7); ctx.fill(); ctx.restore();
}
export function piston(x, y, r, giro, c) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(giro); ctx.fillStyle = c;
  ctx.fillRect(-r * .5, -r, r, r * .2); ctx.fillRect(-r * .5, -r * .74, r, r * .52);
  ctx.beginPath(); ctx.moveTo(-r * .13, -r * .22); ctx.lineTo(r * .13, -r * .22); ctx.lineTo(r * .1, r * .62); ctx.lineTo(-r * .1, r * .62); ctx.fill();
  ctx.beginPath(); ctx.arc(0, r * .76, r * .25, 0, 7); ctx.arc(0, r * .76, r * .12, 0, 7, true); ctx.fill('evenodd'); ctx.restore();
}
export function clip(x, y, alto, giro, c, g = .07) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(giro); ctx.scale(alto, alto); ctx.strokeStyle = c; ctx.lineWidth = g; ctx.lineCap = 'round'; ctx.beginPath();
  ctx.moveTo(-.07, -.18); ctx.lineTo(-.07, .22); ctx.arc(.03, .22, .1, Math.PI, 0, true); ctx.lineTo(.13, -.3); ctx.arc(-.03, -.3, .16, 0, Math.PI, true);
  ctx.lineTo(-.19, .28); ctx.arc(.03, .28, .22, Math.PI, 0, true); ctx.lineTo(.25, -.2); ctx.stroke(); ctx.restore();
}
