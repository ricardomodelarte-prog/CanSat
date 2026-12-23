// Historia 1 · ¿Este motor frena la lata? (encuesta) e historia 2 con la respuesta. 1080 x 1920
import { C, ctx, W, H, fondo, txt, encaja, punto, linea, propulsor } from '../lienzo.js';
import { cargarModelo, modelo, soloExterior } from '../modelo.js';

const X = 80;
const tit = (l, y, o = {}) => { const t = encaja(l, W - 2 * X, o.max ?? 170); txt(l, X, y + t * .72, t, { margen: 60, ...o }); return y + t * l.length * .98; };
const laminas = [
  () => {       // deja libre de y = 1170 a 1540 para la pegatina de encuesta de Instagram
    fondo(C.rojo);
    tit(['¿ESTE MOTOR', 'FRENA', 'LA LATA?'], 280, { max: 160 });
    ctx.drawImage(modelo(560, 500, { ver: soloExterior, az: -62, el: 5, centro: [0, 0, 60], alto: 140 }), 20, 680);
    linea(420, 1080, 560, 1000, C.blanco, 7);
    propulsor(780, 900, 9, 2.35, { inc: .3 });
  },
  () => {
    fondo(C.negro);
    tit(['NO.'], 270, { max: 330 });
    txt(['La lata pesa al menos 1.500 veces', 'más de lo que empuja el motor.'], X, 620, 50, { peso: 600, ancho: 'normal', esp: 0, inter: 1.3, margen: 60 });
    const nx = 50, ny = 30, s = 18.4;     // 1.500 puntos: cada uno, un empuje
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) punto(X + 9 + i * s, 760 + j * s, 6.2, i + j ? C.blanco : C.hojaClara);
    linea(X + 9, 752, X + 9, 728, C.hojaClara, 6); txt('un punto = lo que empuja', X + 30, 738, 36, { peso: 700, ancho: 'normal', esp: 0, color: C.hojaClara });
    txt(['Está calculado, no medido: la lata,', 'entre 300 y 350 g; el empuje, 0,1 a 0,2 g.', 'Lo que queremos saber es si con menos', 'aire empuja menos.'], X, 1390, 44, { peso: 500, ancho: 'normal', esp: 0, inter: 1.3, margen: 60 });
  },
];
export default { w: 1080, h: 1920, laminas, async preparar(base) { await cargarModelo(base); }, pintar: t => laminas[t]() };
