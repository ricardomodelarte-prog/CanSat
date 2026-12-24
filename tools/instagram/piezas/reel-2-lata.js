// Reel 2 · Todo esto, en una lata. Con el diseño actual: PCB v1.2 y conector J2 (modelo-pcb.js).
import { C, ctx, W, H, fondo, txt, encaja, mide, cota, linea, mez, tramo, salida, suave, azar, pintarReel } from '../lienzo.js';
import { cargarModelo, modelo, proyecta, centroDe, soloPropulsor, soloExterior, soloInterior } from '../modelo-pcb.js';

const X = 70;
const MASA = 322;                                   // g, calculada: docs/especificacion.md, «Reparto de masa». Falta pesarla
const titular = (l, y, o = {}) => { const t = encaja(l, o.w ?? 860, o.max ?? 170); txt(l, X, y + t * .72, t, o); return y + t * l.length * .98; };
const LAMINA = { alto: 212, centro: [-4, 0, 80], el: 7 };
// sin el propulsor, las varillas ni la antena: así lo de arriba llena la escena y nada sale cortado
const soloElectronica = m => soloInterior(m) && !['base', 'soporte', 'anillo'].includes(m.g) && !['W44', 'W46', 'W48'].includes(m.ref);
// rótulo fijo, como en el reel 3: que nadie crea que ya está hecho
function sello(y) {
  const t = 'Dibujo 3D · aún sin montar', m = mide(t, 36, 700, 'normal', 0);
  ctx.fillStyle = C.blanco; ctx.fillRect(X, y, m + 36, 58); txt(t, X + 18, y + 42, 36, { color: C.negro, peso: 700, ancho: 'normal', esp: 0 });
}

const escenas = {
  todo(u, d) {
    fondo(C.rojo);
    ctx.drawImage(modelo(1080, 740, { ...LAMINA, despiece: 2, az: -90 - 5 + 10 * suave(u / d), cables: false, tapa: C.negro }), 0, 515);
    titular(['TODO ESTO,', 'EN UNA LATA'], 265);
    sello(462);
  },
  medidas(u, d) {
    fondo(C.blanco);
    const w = 900, h = 900, x0 = 40, y0 = 420, o = { ver: soloExterior, az: -62, el: 4, centro: [0, 0, 66], alto: 172, funda: C.rojo };
    ctx.drawImage(modelo(w, h, o), x0, y0);
    const [, ya] = proyecta([0, 0, 115], w, h), [, yb] = proyecta([0, 0, 0], w, h), [, yo] = proyecta([0, 0, 131], w, h), xi = w / 2 - 33 * w / 172, xd = w / 2 + 33 * w / 172;
    const k1 = salida(tramo(u, .15, .7)), k2 = salida(tramo(u, d * .5, d * .5 + .55));
    cota(xi + x0, y0 + yo - 44, xd + x0, y0 + yo - 44, C.negro, k1);
    txt('66 mm', X, 400, 150, { color: C.negro });
    if (k2 > 0) { cota(xd + 75, y0 + ya, xd + 75, y0 + yb, C.negro, k2); txt('115', xd + 105, y0 + (ya + yb) / 2, 120, { color: C.negro, margen: 20, ancho: 'normal' }); txt('mm', xd + 105, y0 + (ya + yb) / 2 + 92, 90, { color: C.negro, margen: 20, ancho: 'normal' }); }
  },
  electronica(u, d) {
    fondo(C.negro);
    // el modelo gira hasta que cada pieza queda delante cuando se la nombra
    const f = u / d, P = [['ORDENADOR', 'ESP32', 0], ['RADIO', 'LoRa, a 433 MHz', .36], ['SENSOR', 'presión, temperatura y humedad', .68]];
    const i = f < P[1][2] ? 0 : f < P[2][2] ? 1 : 2;
    const az = mez(98, 84, suave(f / .6)) - 80 * suave(tramo(f, .56, .74));
    const w = 1080, h = 790, y0 = 490;
    ctx.drawImage(modelo(w, h, { ver: soloElectronica, az, el: 9, centro: [0, 0, 74], alto: 101, tapa: C.blanco }), 0, y0);
    const [px, py] = proyecta(centroDe(['U4', 'U5', 'U6'][i]), w, h), r = [178, 114, 98][i];
    ctx.strokeStyle = C.blanco; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(px, py + y0, r, 0, 7); ctx.stroke();
    linea(px, py + y0 - r, px, 490, C.blanco, 9);
    txt(P[i][0], X, 390, encaja([P[i][0]], 860, 128)); txt(P[i][1], X, 458, 48, { peso: 600, ancho: 'normal', esp: 0 });
  },
  propulsor(u, d) {
    fondo(C.rojo);
    titular(['SIN', 'HÉLICES'], 270);
    const w = 1080, h = 800, y0 = 520;
    ctx.drawImage(modelo(w, h, { ver: soloPropulsor, az: -118 + 16 * u / d, el: 46, centro: [0, 0, 15], alto: 94 }), 0, y0);
    // viento: baja por el centro y sale por la rejilla
    for (let n = 0; n < 30; n++) {
      const k = (u / .75 + azar(n)) % 1, m = Math.floor(u / .75 + azar(n)), x = W / 2 + (azar(n * 3 + m * 7) - .5) * 360, y = mez(800, 1080, k);
      ctx.globalAlpha = Math.sin(Math.PI * k) * tramo(u, d * .3, d * .5); linea(x, y - 45, x, y + 45, C.blanco, 8); ctx.globalAlpha = 1;
    }
  },
  peso(u, d) {
    fondo(C.blanco);
    // regla de masa: de 0 a 350 g. La franja permitida va de 300 a 350 g.
    const x = 70, w = 780, y0 = 1205, alto = 600, y = g => y0 - alto * g / 350, g = MASA * salida(tramo(u, .1, 1.3));
    ctx.fillStyle = C.rojo; ctx.fillRect(x, y(g), w, y0 - y(g));
    linea(x, y(350), x + w + 80, y(350), C.negro, 8); linea(x, y(300), x + w + 80, y(300), C.negro, 8);
    txt('350', x + w + 18, y(350) - 18, 58, { color: C.negro, ancho: 'normal', margen: 20 }); txt('300', x + w + 18, y(300) + 62, 58, { color: C.negro, ancho: 'normal', margen: 20 });
    titular(['MÁXIMO', '350 g'], 270, { color: C.negro, max: 150 });
    txt(`${Math.round(g)} g`, x + 40, y0 - 210, 190);
    txt('es lo que calculamos. Falta pesarlo.', x + 44, y0 - 130, 42, { peso: 600, ancho: 'normal', esp: 0 });
  },
  ordenador(u, d) {
    fondo(C.hojaOscura);
    ctx.drawImage(modelo(1080, 760, { az: -75 + 70 * suave(u / d), el: 8, centro: [0, 0, 70], alto: 150, transparencia: .22, tapa: C.blanco }), 0, 490);
    titular(['¿CABE?'], 265, { max: 190 });
    sello(440);
  },
  pregunta(u, d) {
    fondo(C.rojo);
    // de la lámina a la torre, de la torre a la lata y, al final, aparece la funda ya puesta
    const q = suave(tramo(u, .25, 1.5)), r = tramo(u, 1.5, 3.3), k = r > 0 ? 1 - r : 2 - q, z = suave(tramo(r, 0, .75));
    const alto = r > 0 ? mez(400, 178, z) : mez(LAMINA.alto, 400, q), cz = r > 0 ? mez(160, 62, z) : mez(80, 160, q);
    const op = k > 1 ? 1 : suave(tramo(r, .74, 1));
    ctx.drawImage(modelo(1080, 740, { despiece: k, transparencia: op, ojos: op, alto, centro: [-4 * (k > 1 ? k - 1 : 0), 0, cz], el: 7, az: -90 + 30 * q + 18 * suave(tramo(u, 1.5, d)), cables: false, tapa: C.negro }), 0, 515);
    titular(['¿TÚ QUÉ', 'QUITARÍAS?'], 265);
  },
};

export default { w: 1080, h: 1920, async preparar(base) { await cargarModelo(base); }, pintar: (t, plan) => pintarReel(escenas, plan, t) };
