// Reel 2 · Todo esto, en una lata
import { C, ctx, W, H, fondo, txt, encaja, cota, linea, lim, mez, tramo, salida, suave, azar, cargar, duotono, pintarReel } from '../lienzo.js';
import { cargarModelo, modelo, proyecta, centroDe, soloPropulsor, soloExterior, soloInterior } from '../modelo.js';

const X = 70;
const FOTO = '/privado-instagram/fotos/trabajo/IMG_3625.jpg', RECORTE = [330, 470, 2100, 2722];   // la tapa del CanSat en Onshape, sin caras
const titular = (l, y, o = {}) => { const t = encaja(l, o.w ?? 860, o.max ?? 170); txt(l, X, y + t * .72, t, o); return y + t * l.length * .98; };
const DESP = { alto: 238, centro: [-11, 0, 72], el: 9 };

const escenas = {
  todo(u, d) {
    fondo(C.rojo);
    ctx.drawImage(modelo(1080, 820, { ...DESP, despiece: 1, az: -90 - 9 + 18 * suave(u / d), cables: false, tapa: C.negro }), 0, 480);
    titular(['TODO ESTO,', 'EN UNA LATA'], 270);
  },
  medidas(u, d) {
    fondo(C.blanco);
    const w = 900, h = 900, x0 = 40, y0 = 420, o = { ver: soloExterior, az: -62, el: 4, centro: [0, 0, 60], alto: 172, cuerpo: C.rojo };
    ctx.drawImage(modelo(w, h, o), x0, y0);
    const [, ya] = proyecta([0, 0, 115], w, h), [, yb] = proyecta([0, 0, 0], w, h), xi = w / 2 - 33 * w / 172, xd = w / 2 + 33 * w / 172;
    const k1 = salida(tramo(u, .15, .7)), k2 = salida(tramo(u, d * .5, d * .5 + .55));
    cota(xi + x0, y0 + ya - 78, xd + x0, y0 + ya - 78, C.negro, k1);
    txt('66 mm', X, 400, 150, { color: C.negro });
    if (k2 > 0) { cota(xd + 75, y0 + ya, xd + 75, y0 + yb, C.negro, k2); txt('115', xd + 105, y0 + (ya + yb) / 2, 120, { color: C.negro, margen: 20, ancho: 'normal' }); txt('mm', xd + 105, y0 + (ya + yb) / 2 + 92, 90, { color: C.negro, margen: 20, ancho: 'normal' }); }
  },
  electronica(u, d) {
    fondo(C.negro);
    // el modelo gira hasta que cada pieza queda delante cuando se la nombra
    const f = u / d, P = [['ORDENADOR', 'ESP32', 0], ['RADIO', 'LoRa, a 433 MHz', .5], ['SENSOR', 'presión, temperatura y humedad', .72]];
    const i = f < P[1][2] ? 0 : f < P[2][2] ? 1 : 2;
    const az = mez(90, 104, suave(f / .5)) + (6 - 104) * suave(tramo(f, .58, .76));
    const w = 1080, h = 790, y0 = 490;
    ctx.drawImage(modelo(w, h, { ver: soloInterior, az, el: 9, centro: [0, 0, 80], alto: 98 }), 0, y0);
    const [px, py] = proyecta(centroDe(['U4', 'U5', 'U6'][i]), w, h), r = [165, 125, 85][i];
    ctx.strokeStyle = C.blanco; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(px, py + y0, r, 0, 7); ctx.stroke();
    linea(px, py + y0 - r, px, 490, C.blanco, 9);
    txt(P[i][0], X, 390, encaja([P[i][0]], 860, 128)); txt(P[i][1], X, 458, 48, { peso: 600, ancho: 'normal', esp: 0 });
  },
  propulsor(u, d) {
    fondo(C.rojo);
    titular(['SIN', 'HÉLICES'], 270);
    const w = 1080, h = 800, y0 = 520;
    ctx.drawImage(modelo(w, h, { ver: soloPropulsor, az: -112 + 16 * u / d, el: 22, centro: [0, 0, 12], alto: 66 }), 0, y0);
    // viento: baja por el centro y sale por la rejilla
    for (let n = 0; n < 30; n++) {
      const k = (u / .75 + azar(n)) % 1, m = Math.floor(u / .75 + azar(n)), x = W / 2 + (azar(n * 3 + m * 7) - .5) * 520, y = mez(800, 1240, k);
      ctx.globalAlpha = Math.sin(Math.PI * k) * tramo(u, d * .3, d * .5); linea(x, y - 45, x, y + 45, C.blanco, 8); ctx.globalAlpha = 1;
    }
  },
  peso(u, d) {
    fondo(C.blanco);
    // regla de masa: de 0 a 350 g. La franja permitida va de 300 a 350 g.
    const x = 70, w = 780, y0 = 1205, alto = 600, y = g => y0 - alto * g / 350, g = 312 * salida(tramo(u, .1, 1.3));
    ctx.fillStyle = C.rojo; ctx.fillRect(x, y(g), w, y0 - y(g));
    linea(x, y(350), x + w + 80, y(350), C.negro, 8); linea(x, y(300), x + w + 80, y(300), C.negro, 8);
    txt('350', x + w + 18, y(350) - 18, 58, { color: C.negro, ancho: 'normal', margen: 20 }); txt('300', x + w + 18, y(300) + 62, 58, { color: C.negro, ancho: 'normal', margen: 20 });
    titular(['MÁXIMO', '350 g'], 270, { color: C.negro, max: 150 });
    txt(`${Math.round(g)} g`, x + 40, y0 - 210, 190);
    txt('es lo que calculamos. Falta pesarlo.', x + 44, y0 - 130, 42, { peso: 600, ancho: 'normal', esp: 0 });
  },
  ordenador(u, d) {
    const z = 1 + .06 * u / d;
    const a = H - 520;
    ctx.save(); ctx.translate(W / 2, 520 + a / 2); ctx.scale(z, z); ctx.drawImage(duotono(FOTO, RECORTE, W, a, '#140A08', '#E9E1DC', 1.25), -W / 2, -a / 2); ctx.restore();
    ctx.fillStyle = C.negro; ctx.fillRect(0, 0, W, 520);
    titular(['¿CABRÁ?'], 300, { max: 190 });
  },
  pregunta(u, d) {
    fondo(C.rojo);
    const k = 1 - suave(tramo(u, .1, 1.25));
    ctx.drawImage(modelo(1080, 820, { despiece: k, alto: mez(150, 238, k), centro: [-11 * k, 0, mez(60, 72, k)], el: 9, az: -90 + 50 * (1 - k), cables: false, tapa: C.negro }), 0, 480);
    titular(['¿TÚ QUÉ', 'QUITARÍAS?'], 270);
  },
};

export default { w: 1080, h: 1920, async preparar(base) { await Promise.all([cargarModelo(base), cargar(FOTO)]); }, pintar: (t, plan) => pintarReel(escenas, plan, t) };
