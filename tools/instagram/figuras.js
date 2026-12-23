// Figuras planas de la lata y del paracaídas: no dependen del modelo 3D, así que no cambian si cambia el interior.
import { C, ctx, linea, punto } from './lienzo.js';

// Lata de 66 × 115 mm. (x, y) es el centro y `alto` su altura en píxeles.
export function lata(x, y, alto, { cuerpo = C.blanco, tapa = C.negro, hueco = C.negro, alfa = 1 } = {}) {
  const w = alto * 66 / 115, e = w * .11, a = y - alto / 2, b = y + alto / 2;
  ctx.save(); ctx.globalAlpha = alfa;
  ctx.fillStyle = cuerpo; ctx.beginPath();
  ctx.moveTo(x - w / 2, a); ctx.lineTo(x - w / 2, b); ctx.ellipse(x, b, w / 2, e, 0, Math.PI, 0, true); ctx.lineTo(x + w / 2, a); ctx.fill();
  ctx.fillStyle = tapa; ctx.beginPath(); ctx.ellipse(x, a, w / 2, e, 0, 0, 7); ctx.fill();
  ctx.fillStyle = hueco;
  for (const dx of [-.3, .06]) ctx.fillRect(x + dx * w, b - alto * .15, w * .24, alto * .09);
  ctx.restore();
}

// Paracaídas semiesférico visto de frente. (x, y) es el borde de la tela; `abre` va de 0 (plegado) a 1.
export function paracaidas(x, y, r, yEnganche, { color = C.rojo, hilo = C.negro, abre = 1 } = {}) {
  const rx = r * (.12 + .88 * abre), ry = r * (.95 - .33 * abre);
  for (const k of [-1, -.34, .34, 1]) linea(x + rx * k, y, x, yEnganche, hilo, 5);
  ctx.fillStyle = color; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, Math.PI, 0);
  for (let i = 0; i < 4; i++) ctx.quadraticCurveTo(x + rx - rx / 2 * i - rx / 4, y - ry * .16, x + rx - rx / 2 * (i + 1), y);
  ctx.fill();
  punto(x, yEnganche, 9, hilo);
}

// Flecha gruesa vertical de (x, y1) a (x, y2), con la punta en y2.
export function flechon(x, y1, y2, c, g = 36) {
  const s = Math.sign(y2 - y1), p = Math.min(g * 1.7, Math.abs(y2 - y1));
  ctx.fillStyle = c; ctx.fillRect(x - g / 2, Math.min(y1, y2 - s * p), g, Math.abs(y2 - s * p - y1));
  ctx.beginPath(); ctx.moveTo(x - g * 1.25, y2 - s * p); ctx.lineTo(x + g * 1.25, y2 - s * p); ctx.lineTo(x, y2); ctx.fill();
}
