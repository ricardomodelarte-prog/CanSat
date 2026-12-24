FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// ============================================================================
//  CanSatPiezasV4: PROPUESTA de piezas impresas del CanSat del equipo Newton_CanSat
//  («esqueleto y funda», con dos varillas de acero M3 de arriba a abajo).
//
//  Es una propuesta: no sustituye a cansat_piezas.fs hasta que Ricardo la apruebe.
//  No se imprime nada hasta medir las piezas reales.
//  Versión con las dos PCB v1.2 de 1,0 mm. Da las mismas piezas que el modelo comprobado (fs_v4.py),
//  y en Onshape sale lo mismo (24-12-2026): Feature Studio «CanSat piezas v4 (PCB 1,0 mm)», sin comentarios.
//  El Feature Studio «CanSat piezas v4 (perforada)» es la versión anterior y ya no vale.
//  Si cambias este archivo, pasa render/v4/fs_v4.py comprobar y vuelve a compilarlo allí.
//
//  Los cuerpos «REF ...» no se imprimen: placas, componentes, varillas, tuercas, celda, generador y módulos. Se ven con
//  «Mostrar componentes de referencia». No están las patillas, las soldaduras, las vías, los cables finos,
//  los contactos de la celda ni el hilo caliente.
//
//  Etiquetas de los parámetros:
//    (sin etiqueta)         medida de la especificación o de la guía de montaje
//    [supuesto]             valor puesto por nosotros en el diseño
//    [PENDIENTE DE MEDIR]   depende de una pieza real que aún no hemos medido
//
//  Ejes: z va de abajo (cara inferior, z = 0) hacia arriba; la placa A está en
//  y > 0 y la placa B en y < 0; la celda va en x > 0 y la caja de alta tensión
//  en x < 0. Las varillas de acero están en x = 0, y = +-28,7 mm.
//
//  Las posiciones están ajustadas a décimas: si cambias un número, vuelve a pasar
//  las comprobaciones de render/v4 antes de imprimir.
// ============================================================================

// Un color por pieza impresa, en el orden en que se crean (rojo, verde, azul de 0 a 1).
const COLORES = [[0.85, 0.85, 0.85], [0.95, 0.85, 0.2], [0.9, 0.4, 0.75], [0.95, 0.55, 0.1], [0.1, 0.7, 0.7], [0.55, 0.8, 0.2], [0.2, 0.5, 0.95], [0.9, 0.2, 0.2]];

// Agujeros de las patillas y los cables de cada PCB: [u, v, diametro] en mm, con los mismos ejes que BLOQUES. No estan las vias.
// Los escribe render/v4/fs_v4.py a partir de hardware/pcb/cansat_A.kicad_pcb y cansat_B.kicad_pcb: no los cambies aqui a mano.
const TALADROS = {
    // <TALADROS>
    "A" : [[21.59, -1.15, 0.8], [22.425, -50.32, 1.1], [22.425, -47.78, 1.1], [22.425, -45.24, 1.1], [22.425, -42.7, 1.1], [22.425, -40.16, 1.1], [22.425, -37.62, 1.1], [22.425, -35.08, 1.1], [22.425, -32.54, 1.1], [22.425, -30, 1.1], [22.425, -27.46, 1.1], [22.425, -24.92, 1.1], [22.425, -22.38, 1.1], [22.425, -19.84, 1.1], [22.425, -17.3, 1.1], [22.425, -14.76, 1.1], [-2.825, -50.32, 1.1], [-2.825, -47.78, 1.1], [-2.825, -45.24, 1.1], [-2.825, -42.7, 1.1], [-2.825, -40.16, 1.1], [-2.825, -37.62, 1.1], [-2.825, -35.08, 1.1], [-2.825, -32.54, 1.1], [-2.825, -30, 1.1], [-2.825, -27.46, 1.1], [-2.825, -24.92, 1.1], [-2.825, -22.38, 1.1], [-2.825, -19.84, 1.1], [-2.825, -17.3, 1.1], [-2.825, -14.76, 1.1], [16.5, -1.15, 0.8], [-11.43, -4.25, 0.8], [-8.89, -1.15, 0.8], [14.1, -1.15, 0.8], [-8.885, -20.955, 0.8], [-6.345, -20.955, 0.8], [-9.506, -54.61, 0.8], [-12.046, -54.61, 0.8], [-14.586, -54.61, 0.8], [-1.27, -1.15, 0.8], [-21.59, -1.15, 0.8], [-17.061, -7.375, 0.8], [-19.601, -7.375, 0.8], [-21.59, -4.25, 0.8], [-6.35, -1.15, 0.8], [-22.479, -20.32, 0.8], [-22.479, -10.16, 0.8], [-1.27, -4.25, 0.8], [-16.51, -4.25, 0.8], [-13.34, -44.401, 0.8], [-10.8, -44.401, 0.8], [21.59, -4.25, 0.8], [-9.513, -47.641, 0.8], [-14.593, -47.641, 0.8], [-6.317, -46.99, 0.8], [-6.317, -52.07, 0.8], [19.05, -4.25, 0.8], [-6.35, -7.606, 0.8], [-6.35, -12.686, 0.8], [-13.792, -7.616, 0.8], [-13.792, -12.696, 0.8], [-6.35, -4.25, 0.8], [19.05, -1.15, 0.8], [11.7, -1.15, 0.8], [-7.62, -15.266, 0.8], [-7.62, -17.806, 0.8], [-13.97, -4.25, 0.8], [-12.065, -15.246, 0.8], [-12.065, -17.786, 0.8], [-16.515, -22.562, 0.8], [-11.435, -22.562, 0.8], [14.1, -4.25, 0.8], [-3.81, -4.25, 0.8], [16.5, -4.25, 0.8], [9.3, -4.25, 0.8], [-9.557, -50.881, 0.8], [-12.097, -50.881, 0.8], [11.7, -4.25, 0.8], [-8.89, -4.25, 0.8], [-3.81, -1.15, 0.8], [-6.35, -59.69, 0.8], [-8.25, -44.401, 0.8], [-5.71, -44.401, 0.8], [6.9, -1.15, 0.8], [-13.97, -1.15, 0.8], [-10.16, -7.606, 0.8], [-10.16, -12.686, 0.8], [-11.43, -1.15, 0.8], [-17.176, -43.85, 0.8], [-19.716, -43.85, 0.8], [9.3, -1.15, 0.8], [-19.05, -4.25, 0.8]],
    "B" : [[12.884, -48.895, 0.8], [12.884, -46.355, 0.8], [-2.85, -15.24, 0.8], [-2.85, -12.7, 0.8], [-5.327, -15.244, 0.8], [-10.407, -15.244, 0.8], [-6.926, -36.659, 0.8], [-4.386, -36.659, 0.8], [-21.376, -17.78, 0.8], [-21.376, -7.62, 0.8], [-0.539, -24.13, 0.8], [-0.539, -29.21, 0.8], [8.89, -59.69, 0.8], [1.27, -4.25, 0.8], [3.038, -27.131, 0.8], [3.038, -32.211, 0.8], [15.24, -52.07, 0.8], [15.24, -54.61, 0.8], [12.7, -55.903, 0.8], [10.16, -55.903, 0.8], [7.62, -55.903, 0.8], [21.132, -36.202, 0.8], [16.052, -36.202, 0.8], [3.71, -52.75, 1.1], [3.71, -50.21, 1.1], [-4.406, -26.67, 0.8], [-6.946, -26.67, 0.8], [5.041, -44.562, 0.8], [7.581, -44.562, 0.8], [-2.85, -10.16, 0.8], [-2.85, -7.62, 0.8], [-11.7, -1.15, 0.8], [-2.54, -49.104, 0.8], [0, -49.104, 0.8], [16.51, -1.4, 1.1], [-16.5, -4.25, 0.8], [19.05, -1.4, 1.1], [-1.27, -1.4, 1.1], [3.045, -24.837, 0.8], [3.045, -19.757, 0.8], [-14.1, -1.15, 0.8], [3.81, -59.69, 0.8], [-7.62, -57.4, 0.8], [-5.08, -57.4, 0.8], [-3.578, -19.084, 1], [-3.578, -21.624, 1], [-22.232, -20.32, 0.8], [-22.232, -27.94, 0.8], [-11.7, -4.25, 0.8], [7.32, -47.365, 1.2], [5.034, -47.365, 1.2], [2.748, -47.365, 1.2], [-14.303, -36.83, 1], [-16.843, -36.83, 1], [-19.383, -36.83, 1], [9.552, -36.202, 0.8], [9.552, -41.282, 0.8], [3.81, -4.25, 0.8], [5.658, -36.656, 0.8], [5.658, -41.736, 0.8], [-9.3, -1.15, 0.8], [-5.827, -43.358, 0.8], [-8.367, -43.358, 0.8], [21.59, -1.4, 1.1], [18.415, -57.15, 0.8], [15.875, -57.15, 0.8], [-7.573, -31.75, 0.8], [-5.033, -31.75, 0.8], [-17.049, -8.222, 0.8], [-11.969, -8.222, 0.8], [1.905, -34.67, 0.8], [-0.635, -34.67, 0.8], [-18.28, -11.463, 1], [-15.74, -11.463, 1], [-13.2, -11.463, 1], [13.97, -1.15, 0.8], [6.35, -1.15, 0.8], [12.942, -41.034, 1.2], [12.942, -38.748, 1.2], [12.942, -36.462, 1.2], [-9.265, -18.434, 0.8], [-6.725, -18.434, 0.8], [-6.35, -48.657, 1.1], [-8.89, -48.657, 1.1], [-21.59, -4.25, 0.8], [-14.1, -4.25, 0.8], [7.06, -52.555, 0.8], [7.06, -50.015, 0.8], [-10.796, -37.465, 0.8], [-10.796, -32.385, 0.8], [12.7, -43.815, 0.8], [10.16, -43.815, 0.8], [18.415, -52.07, 0.8], [18.415, -54.61, 0.8], [10.084, -48.895, 0.8], [10.084, -46.355, 0.8], [13.97, -4.25, 0.8], [1.334, -38.079, 1], [-1.206, -38.079, 1], [6.35, -4.25, 0.8], [3.058, -7.437, 0.8], [3.058, -12.517, 0.8], [3.175, -17.257, 0.8], [3.175, -14.717, 0.8], [-0.135, -19.05, 0.8], [-0.135, -21.59, 0.8], [-2.637, -42.987, 0.8], [-0.097, -42.987, 0.8], [2.443, -42.987, 0.8], [-7.62, -53.304, 0.8], [-5.08, -53.304, 0.8], [12.1, -52.07, 0.8], [9.56, -52.07, 0.8], [0, -51.863, 0.8], [-2.54, -51.863, 0.8], [-14.157, -40.005, 1], [-19.237, -40.005, 1], [-10.814, -24.765, 0.8], [-10.814, -29.845, 0.8], [6.755, -9.498, 1], [6.755, -12.038, 1], [6.755, -14.578, 1], [6.755, -17.118, 1], [6.755, -19.658, 1], [6.755, -22.198, 1], [6.755, -24.738, 1], [6.755, -27.278, 1], [6.755, -29.818, 1], [6.755, -32.358, 1], [-19.05, -1.4, 1.1], [-0.091, -10.16, 0.8], [-0.091, -7.62, 0.8], [-9.3, -4.25, 0.8], [-16.5, -1.15, 0.8], [-2.54, -57.215, 0.8], [0, -57.215, 0.8], [-7.175, -21.59, 1.1], [-9.715, -21.59, 1.1], [-6.9, -1.15, 0.8], [-0.016, -46.346, 0.8], [-2.556, -46.346, 0.8], [11.43, -1.15, 0.8], [-0.091, -15.24, 0.8], [-0.091, -12.7, 0.8], [-8.83, -10.104, 0.8], [-6.29, -10.104, 0.8], [-1.905, -54.623, 0.8], [0.635, -54.623, 0.8], [-0.152, -31.75, 0.8], [-2.692, -31.75, 0.8], [8.89, -1.15, 0.8]]
    // </TALADROS>
};

// Componentes de las dos PCB, con sus medidas reales, como cajas: [nombre, placa, [[u0, u1, v0, v1, h0, h1], ...]] en mm. Solo son referencias.
// u va a la derecha mirando la cara de los componentes, v sube desde el borde de arriba de la placa (negativo = hacia abajo)
// y h sale de la cara. La escribe render/v4/fs_v4.py a partir de render/v4-pcb/posiciones-pcb.csv: no la cambies aqui a mano.
const BLOQUES = [
    // <BLOQUES>
    ["C5", "A", [[-14.593, -9.513, -49.231, -46.051, 1.3, 7.9]]],
    ["C6", "A", [[-7.907, -4.727, -52.07, -46.99, 1.3, 7.9]]],
    ["C7", "A", [[-20.946, -15.946, -56.8, -45.75, 0.15, 5.15]]],
    ["C8", "A", [[-16.515, -11.435, -24.152, -20.972, 1.3, 7.9]]],
    ["C9", "A", [[-10.12, -5.12, -19.036, -14.036, 0.4, 11.45]]],
    ["C10", "A", [[-7.94, -4.76, -12.686, -7.606, 1.3, 7.9]]],
    ["C11", "A", [[-15.382, -12.202, -12.696, -7.616, 1.3, 7.9]]],
    ["C13", "A", [[-20.831, -15.831, -20.325, -9.275, 0.15, 5.15]]],
    ["C14", "A", [[-11.75, -8.57, -12.686, -7.606, 1.3, 7.9]]],
    ["Q5", "A", [[-14.716, -9.376, -57.33, -52.81, 2.4, 7.7]]],
    ["R4", "A", [[-10.125, -7.645, -22.195, -19.715, 0.7, 7.5]]],
    ["R7", "A", [[-13.305, -10.825, -16.486, -14.006, 0.7, 7.5]]],
    ["R8", "A", [[-14.58, -12.1, -45.641, -43.161, 0.7, 7.5]]],
    ["R9", "A", [[-9.49, -7.01, -45.641, -43.161, 0.7, 7.5]]],
    ["R28", "A", [[-23.719, -21.239, -18.64, -11.84, 0.11, 2.59]]],
    ["R29", "A", [[-10.798, -8.318, -52.121, -49.641, 0.7, 7.5]]],
    ["U4", "A", [[-4.285, 23.885, -56.47, -5.16, 0.8, 2.4], [1.8, 17.8, -49.47, -31.97, 3.15, 5.5], [0.8, 18.8, -56.42, -30.97, 2.4, 3.2], [5.9, 13.7, -10.46, -4.66, 2.4, 5.1], [3.6, 8.6, -19.66, -14.66, 2.4, 3.4], [0.2, 3.4, -10.86, -6.86, 2.4, 4.3], [11.8, 15.4, -20.66, -14.16, 2.4, 4.1], [16.2, 19.4, -10.86, -6.86, 2.4, 4.3]]],
    ["U5", "A", [[-22.3, -6.3, -42.5, -25.5, 0.05, 0.85], [-21.5, -7.1, -41.7, -26.1, 0.8, 3.25], [-21.1, -18.1, -28.8, -25.8, 0.85, 2.05], [-21.1, -18.1, -28.8, -24.6, 2.05, 3.35]]],
    ["C1", "B", [[-10.71, -4.41, -13.254, -6.954, 0.4, 11.45]]],
    ["C2", "B", [[-17.049, -11.969, -9.812, -6.632, 1.3, 7.9]]],
    ["C3", "B", [[-8.826, -2.526, -29.82, -23.52, 0.4, 11.45]]],
    ["C4", "B", [[-12.404, -9.224, -29.845, -24.765, 1.3, 7.9]]],
    ["C12", "B", [[1.468, 4.648, -12.517, -7.437, 1.3, 7.9]]],
    ["C15", "B", [[-8.806, -2.506, -39.809, -33.509, 0.4, 11.45]]],
    ["C16", "B", [[-10.247, -3.947, -46.508, -40.208, 0.4, 11.45]]],
    ["C17", "B", [[-12.386, -9.206, -37.465, -32.385, 1.3, 7.9]]],
    ["C18", "B", [[-10.407, -5.327, -16.834, -13.654, 1.3, 7.9]]],
    ["C19", "B", [[-8.85, -3.85, -55.804, -50.804, 0.4, 11.45]]],
    ["C20", "B", [[7.962, 11.142, -41.282, -36.202, 1.3, 7.9]]],
    ["C21", "B", [[3.753, 7.563, -43.006, -35.386, 1.3, 10.44]]],
    ["C22", "B", [[-2.129, 1.051, -29.21, -24.13, 1.3, 7.9]]],
    ["C23", "B", [[1.448, 4.628, -32.211, -27.131, 1.3, 7.9]]],
    ["C24", "B", [[1.455, 4.635, -24.837, -19.757, 1.3, 7.9]]],
    ["D1", "B", [[-8.565, -5.785, -22.98, -20.2, 0.7, 5.9]]],
    ["D4", "B", [[-8.19, -4.51, -50.496, -46.816, 0.7, 8.3]]],
    ["D5", "B", [[17.425, 19.405, -58.14, -56.16, 0.7, 4.3]]],
    ["D6", "B", [[17.425, 19.405, -53.06, -51.08, 0.7, 4.3]]],
    ["D7", "B", [[1.87, 5.55, -54.59, -50.91, 0.7, 8.3]]],
    ["D8", "B", [[-23.222, -21.242, -25.93, -22.33, 0.11, 2.09]]],
    ["D9", "B", [[-3.53, -1.55, -58.206, -56.226, 0.7, 4.3]]],
    ["F1", "B", [[-22.697, -10.697, -58.405, -46.405, 0.25, 3.25]]],
    ["F2", "B", [[14.642, 22.542, -49.902, -42.002, 0.25, 3.25]]],
    ["FB1", "B", [[-0.516, 3.184, -39.929, -36.229, 0.7, 7.7]]],
    ["FB2", "B", [[-5.428, -1.728, -20.934, -17.234, 0.7, 7.7]]],
    ["Q1", "B", [[1.734, 8.334, -48.485, -46.215, 1.8, 8.9]]],
    ["Q2", "B", [[11.822, 14.092, -42.048, -35.448, 1.8, 8.9]]],
    ["Q3", "B", [[-2.767, 2.573, -44.787, -40.267, 2.4, 7.7]]],
    ["Q4", "B", [[7.49, 12.83, -58.623, -54.103, 2.4, 7.7]]],
    ["R1", "B", [[-4.09, -1.61, -11.4, -8.92, 0.7, 7.5]]],
    ["R2", "B", [[-1.331, 1.149, -11.4, -8.92, 0.7, 7.5]]],
    ["R3", "B", [[-22.616, -20.136, -16.1, -9.3, 0.11, 2.59]]],
    ["R5", "B", [[1.935, 4.415, -18.497, -16.017, 0.7, 7.5]]],
    ["R6", "B", [[-1.331, 1.149, -16.48, -14, 0.7, 7.5]]],
    ["R10", "B", [[-3.78, -1.3, -50.344, -47.864, 0.7, 7.5]]],
    ["R11", "B", [[-1.256, 1.224, -47.586, -45.106, 0.7, 7.5]]],
    ["R12", "B", [[-8.813, -6.333, -32.99, -30.51, 0.7, 7.5]]],
    ["R13", "B", [[11.644, 14.124, -50.135, -47.655, 0.7, 7.5]]],
    ["R14", "B", [[8.844, 11.324, -50.135, -47.655, 0.7, 7.5]]],
    ["R15", "B", [[11.46, 13.94, -45.055, -42.575, 0.7, 7.5]]],
    ["R16", "B", [[-1.375, 1.105, -20.29, -17.81, 0.7, 7.5]]],
    ["R17", "B", [[0.665, 3.145, -35.91, -33.43, 0.7, 7.5]]],
    ["R18", "B", [[-1.24, 1.24, -53.103, -50.623, 0.7, 7.5]]],
    ["R19", "B", [[14, 16.48, -53.31, -50.83, 0.7, 7.5]]],
    ["R20", "B", [[10.86, 13.34, -53.31, -50.83, 0.7, 7.5]]],
    ["R21", "B", [[-4.09, -1.61, -16.48, -14, 0.7, 7.5]]],
    ["R22", "B", [[5.82, 8.3, -53.795, -51.315, 0.7, 7.5]]],
    ["R23", "B", [[-10.505, -8.025, -19.674, -17.194, 0.7, 7.5]]],
    ["R24", "B", [[-8.86, -6.38, -58.64, -56.16, 0.7, 7.5]]],
    ["R25", "B", [[3.801, 6.281, -45.802, -43.322, 0.7, 7.5]]],
    ["R26", "B", [[-1.392, 1.088, -32.99, -30.51, 0.7, 7.5]]],
    ["R32", "B", [[-3.145, -0.665, -55.863, -53.383, 0.7, 7.5]]],
    ["U2", "B", [[-19.79, -11.69, -23.293, -10.193, 2.54, 3.56], [-19.29, -15.29, -22.793, -18.793, 3.56, 5.36], [-15.99, -14.79, -17.293, -15.093, 3.56, 4.66], [-14.74, -12.64, -14.293, -12.993, 3.56, 4.91], [-14.49, -12.79, -21.793, -20.793, 3.56, 4.26], [-16.09, -14.39, -18.593, -17.593, 3.56, 4.26], [-18.89, -16.79, -14.293, -12.993, 3.56, 4.91], [-19.53, -11.95, -12.713, -10.213, 0.05, 2.54]]],
    ["U3", "B", [[-20.893, -12.793, -38.1, -25, 2.54, 3.56], [-17.293, -13.293, -29.5, -25.5, 3.56, 5.36], [-17.793, -16.593, -33.2, -31, 3.56, 4.66], [-19.943, -17.843, -35.3, -34, 3.56, 4.91], [-19.793, -18.093, -27.5, -26.5, 3.56, 4.26], [-18.193, -16.493, -30.7, -29.7, 3.56, 4.26], [-15.793, -13.693, -35.3, -34, 3.56, 4.91], [-20.633, -13.053, -38.08, -35.58, 0.05, 2.54]]],
    ["U7", "B", [[4.995, 21.995, -34.898, -6.898, 2.54, 4.14], [5.505, 8.005, -33.608, -8.248, 0.05, 2.54], [12.955, 15.955, -29.698, -26.698, 4.14, 5.14], [13.355, 16.655, -10.298, -8.898, 4.14, 4.74], [13.355, 16.655, -12.798, -11.398, 4.14, 4.74], [13.355, 16.655, -15.298, -13.898, 4.14, 4.74], [13.355, 16.655, -17.898, -16.498, 4.14, 4.74], [13.355, 16.655, -20.398, -18.998, 4.14, 4.74], [13.355, 16.655, -22.898, -21.498, 4.14, 4.74]]]
    // </BLOQUES>
];

// Valores por defecto. Los escribe render/v4/fs_v4.py a partir de piezas_v4.py: no los cambies aquí a mano.
const DEFECTOS = {
    // <DEFECTOS>
    "Re" : 33 * millimeter,
    "Ri" : 31.8 * millimeter,
    "Rlid" : 31.6 * millimeter,
    "Resq" : 31.4 * millimeter,
    "zBase" : 2 * millimeter,
    "zSep0" : 40 * millimeter,
    "zSep1" : 43 * millimeter,
    "zTapa0" : 111 * millimeter,
    "zTapa1" : 113 * millimeter,
    "zTot" : 115 * millimeter,
    "rLabio" : 30.4 * millimeter,
    "rv" : 28.7 * millimeter,
    "dv" : 3 * millimeter,
    "dagv" : 3.4 * millimeter,
    "afT" : 5.5 * millimeter,
    "hT" : 2.4 * millimeter,
    "zVar0" : 0.2 * millimeter,
    "zVar1" : 119 * millimeter,
    "rFundaV" : 4.75 * millimeter,
    "zCubo" : 37 * millimeter,
    "rCubo" : 8.5 * millimeter,
    "zHilo" : 20 * millimeter,
    "zAnillo" : 8 * millimeter,
    "lado" : 21 * millimeter,
    "anchoMarco" : 5 * millimeter,
    "grosorMarco" : 3 * millimeter,
    "altoClavija" : 4 * millimeter,
    "dClavija" : 3 * millimeter,
    "rNylon" : 26.5 * millimeter,
    "angNylon1" : 31 * degree,
    "angNylon2" : 149 * degree,
    "angNylon3" : 211 * degree,
    "angNylon4" : 332 * degree,
    "rAnillo" : 22.5 * millimeter,
    "dTuboAnillo" : 4 * millimeter,
    "angSalida1" : 0 * degree,
    "angSalida2" : 58 * degree,
    "angSalida3" : 122 * degree,
    "angSalida4" : 180 * degree,
    "angSalida5" : 238 * degree,
    "angSalida6" : 304 * degree,
    "anchoSalida" : 12 * millimeter,
    "altoSalida" : 14 * millimeter,
    "zSalida" : 12 * millimeter,
    "margenDef" : 3.2 * millimeter,
    "rRej" : 25 * millimeter,
    "pasoRej" : 6.75 * millimeter,
    "ranRej" : 4 * millimeter,
    "gNervio" : 2.5 * millimeter,
    "rDef" : 29.3 * millimeter,
    "gDef" : 1.2 * millimeter,
    "gPuntal" : 1.7 * millimeter,
    "aPuntal" : 9 * millimeter,
    "xW46" : 3.6 * millimeter,
    "dW46" : 1.6 * millimeter,
    "xHV" : -23.2 * millimeter,
    "dHV" : 4.6 * millimeter,
    "dEnchufe" : 1.8 * millimeter,
    "xBox1" : 7.2 * millimeter,
    "yBox" : 13.8 * millimeter,
    "xCam0" : -21.4 * millimeter,
    "xCam1" : 4.2 * millimeter,
    "yCam" : 10.8 * millimeter,
    "xCanal1" : -24.4 * millimeter,
    "rCanal" : 28.4 * millimeter,
    "zComp1" : 47.6 * millimeter,
    "zGen0" : 50.6 * millimeter,
    "zGen1" : 93.2 * millimeter,
    "zBox1" : 94.7 * millimeter,
    "zTapaCaja" : 96.2 * millimeter,
    "zChim" : 99 * millimeter,
    "ranura" : 1 * millimeter,
    "genL" : 42 * millimeter,
    "genA" : 25 * millimeter,
    "genF" : 21 * millimeter,
    "cx" : 16.7 * millimeter,
    "rCelda" : 9.2 * millimeter,
    "hCelda" : 0.3 * millimeter,
    "pCuna" : 1.2 * millimeter,
    "zCelda0" : 43.5 * millimeter,
    "zCelda1" : 108.5 * millimeter,
    "xPlaca0" : 26.2 * millimeter,
    "xPlaca1" : 27.2 * millimeter,
    "yIn" : 16.65 * millimeter,
    "gPl" : 1 * millimeter,
    "yRan0" : 16.3 * millimeter,
    "yRan1" : 17.7 * millimeter,
    "wPl" : 50.8 * millimeter,
    "altoPl" : 60.96 * millimeter,
    "zPl0" : 43.1 * millimeter,
    "gpsX" : -12.5 * millimeter,
    "gpsL" : 22 * millimeter,
    "gpsW" : 20 * millimeter,
    "gpsH" : 6 * millimeter,
    "sdX" : -9.57 * millimeter,
    "sdL" : 22.86 * millimeter,
    "sdW" : 25.4 * millimeter,
    "zSd" : 97.4 * millimeter,
    "zBme" : 72 * millimeter,
    "bmeL" : 15.4 * millimeter,
    "bmeW" : 11.6 * millimeter,
    "zU1" : 45.5 * millimeter,
    "u1W" : 8 * millimeter,
    "s1X" : -12 * millimeter,
    "s1Y" : -23.6 * millimeter,
    "s2X" : -28.4 * millimeter,
    "s2Y" : 0 * millimeter,
    "d2X" : 8.8 * millimeter,
    "d2Y" : -25 * millimeter,
    "d3X" : 15.4 * millimeter,
    "d3Y" : -21.4 * millimeter,
    "d10X" : -20.2 * millimeter,
    "d10Y" : 20.2 * millimeter,
    "bzX" : 11.9 * millimeter,
    "bzY" : 22.2 * millimeter,
    "j1X" : 22.5 * millimeter,
    "j1Y" : -17.6 * millimeter,
    "antX" : 21.6 * millimeter,
    "antY" : 19 * millimeter,
    "usbX" : -10.16 * millimeter,
    "usbY" : 21.6 * millimeter,
    "swL" : 10 * millimeter,
    "swA" : 2.5 * millimeter,
    "rLed" : 2.5 * millimeter,
    "rBz" : 6 * millimeter,
    "j1ang" : 52 * degree,
    "usbL" : 12.6 * millimeter,
    "usbA" : 9 * millimeter,
    "angTor1" : 75 * degree,
    "angTor2" : -105 * degree,
    "rTor" : 14.2 * millimeter,
    "dTor" : 3.4 * millimeter,
    "mostrarReferencias" : false,
    "conComponentes" : true,
    "conAgujeros" : false
    // </DEFECTOS>
};

// Pasa los parámetros de Onshape (con unidades) a números en mm y grados.
function aNumeros(d is map) returns map
{
    return {
        // <NUMEROS>
        "Re" : d.Re / millimeter,
        "Ri" : d.Ri / millimeter,
        "Rlid" : d.Rlid / millimeter,
        "Resq" : d.Resq / millimeter,
        "zBase" : d.zBase / millimeter,
        "zSep0" : d.zSep0 / millimeter,
        "zSep1" : d.zSep1 / millimeter,
        "zTapa0" : d.zTapa0 / millimeter,
        "zTapa1" : d.zTapa1 / millimeter,
        "zTot" : d.zTot / millimeter,
        "rLabio" : d.rLabio / millimeter,
        "rv" : d.rv / millimeter,
        "dv" : d.dv / millimeter,
        "dagv" : d.dagv / millimeter,
        "afT" : d.afT / millimeter,
        "hT" : d.hT / millimeter,
        "zVar0" : d.zVar0 / millimeter,
        "zVar1" : d.zVar1 / millimeter,
        "rFundaV" : d.rFundaV / millimeter,
        "zCubo" : d.zCubo / millimeter,
        "rCubo" : d.rCubo / millimeter,
        "zHilo" : d.zHilo / millimeter,
        "zAnillo" : d.zAnillo / millimeter,
        "lado" : d.lado / millimeter,
        "anchoMarco" : d.anchoMarco / millimeter,
        "grosorMarco" : d.grosorMarco / millimeter,
        "altoClavija" : d.altoClavija / millimeter,
        "dClavija" : d.dClavija / millimeter,
        "rNylon" : d.rNylon / millimeter,
        "angNylon" : [d.angNylon1 / degree, d.angNylon2 / degree, d.angNylon3 / degree, d.angNylon4 / degree],
        "rAnillo" : d.rAnillo / millimeter,
        "dTuboAnillo" : d.dTuboAnillo / millimeter,
        "angSalidas" : [d.angSalida1 / degree, d.angSalida2 / degree, d.angSalida3 / degree, d.angSalida4 / degree, d.angSalida5 / degree, d.angSalida6 / degree],
        "anchoSalida" : d.anchoSalida / millimeter,
        "altoSalida" : d.altoSalida / millimeter,
        "zSalida" : d.zSalida / millimeter,
        "margenDef" : d.margenDef / millimeter,
        "rRej" : d.rRej / millimeter,
        "pasoRej" : d.pasoRej / millimeter,
        "ranRej" : d.ranRej / millimeter,
        "gNervio" : d.gNervio / millimeter,
        "rDef" : d.rDef / millimeter,
        "gDef" : d.gDef / millimeter,
        "gPuntal" : d.gPuntal / millimeter,
        "aPuntal" : d.aPuntal / millimeter,
        "xW46" : d.xW46 / millimeter,
        "dW46" : d.dW46 / millimeter,
        "xHV" : d.xHV / millimeter,
        "dHV" : d.dHV / millimeter,
        "dEnchufe" : d.dEnchufe / millimeter,
        "xBox1" : d.xBox1 / millimeter,
        "yBox" : d.yBox / millimeter,
        "xCam0" : d.xCam0 / millimeter,
        "xCam1" : d.xCam1 / millimeter,
        "yCam" : d.yCam / millimeter,
        "xCanal1" : d.xCanal1 / millimeter,
        "rCanal" : d.rCanal / millimeter,
        "zComp1" : d.zComp1 / millimeter,
        "zGen0" : d.zGen0 / millimeter,
        "zGen1" : d.zGen1 / millimeter,
        "zBox1" : d.zBox1 / millimeter,
        "zTapaCaja" : d.zTapaCaja / millimeter,
        "zChim" : d.zChim / millimeter,
        "ranura" : d.ranura / millimeter,
        "genL" : d.genL / millimeter,
        "genA" : d.genA / millimeter,
        "genF" : d.genF / millimeter,
        "cx" : d.cx / millimeter,
        "rCelda" : d.rCelda / millimeter,
        "hCelda" : d.hCelda / millimeter,
        "pCuna" : d.pCuna / millimeter,
        "zCelda0" : d.zCelda0 / millimeter,
        "zCelda1" : d.zCelda1 / millimeter,
        "xPlaca0" : d.xPlaca0 / millimeter,
        "xPlaca1" : d.xPlaca1 / millimeter,
        "yIn" : d.yIn / millimeter,
        "gPl" : d.gPl / millimeter,
        "yRan0" : d.yRan0 / millimeter,
        "yRan1" : d.yRan1 / millimeter,
        "wPl" : d.wPl / millimeter,
        "altoPl" : d.altoPl / millimeter,
        "zPl0" : d.zPl0 / millimeter,
        "gpsX" : d.gpsX / millimeter,
        "gpsL" : d.gpsL / millimeter,
        "gpsW" : d.gpsW / millimeter,
        "gpsH" : d.gpsH / millimeter,
        "sdX" : d.sdX / millimeter,
        "sdL" : d.sdL / millimeter,
        "sdW" : d.sdW / millimeter,
        "zSd" : d.zSd / millimeter,
        "zBme" : d.zBme / millimeter,
        "bmeL" : d.bmeL / millimeter,
        "bmeW" : d.bmeW / millimeter,
        "zU1" : d.zU1 / millimeter,
        "u1W" : d.u1W / millimeter,
        "s1X" : d.s1X / millimeter,
        "s1Y" : d.s1Y / millimeter,
        "s2X" : d.s2X / millimeter,
        "s2Y" : d.s2Y / millimeter,
        "d2X" : d.d2X / millimeter,
        "d2Y" : d.d2Y / millimeter,
        "d3X" : d.d3X / millimeter,
        "d3Y" : d.d3Y / millimeter,
        "d10X" : d.d10X / millimeter,
        "d10Y" : d.d10Y / millimeter,
        "bzX" : d.bzX / millimeter,
        "bzY" : d.bzY / millimeter,
        "j1X" : d.j1X / millimeter,
        "j1Y" : d.j1Y / millimeter,
        "antX" : d.antX / millimeter,
        "antY" : d.antY / millimeter,
        "usbX" : d.usbX / millimeter,
        "usbY" : d.usbY / millimeter,
        "swL" : d.swL / millimeter,
        "swA" : d.swA / millimeter,
        "rLed" : d.rLed / millimeter,
        "rBz" : d.rBz / millimeter,
        "j1ang" : d.j1ang / degree,
        "usbL" : d.usbL / millimeter,
        "usbA" : d.usbA / millimeter,
        "angTor" : [d.angTor1 / degree, d.angTor2 / degree],
        "rTor" : d.rTor / millimeter,
        "dTor" : d.dTor / millimeter
        // </NUMEROS>
    };
}

// ============================================================================
//  Utilidades geométricas. Todas las medidas son números en milímetros.
// ============================================================================

function V(x is number, y is number, z is number) returns Vector
{
    return vector(x, y, z) * millimeter;
}

// Todos los cuerpos que existen ahora mismo bajo un identificador.
function captura(context is Context, id is Id) returns Query
{
    return qUnion(evaluateQuery(context, qCreatedBy(id, EntityType.BODY)));
}

function caja(context is Context, id is Id, x0 is number, x1 is number, y0 is number, y1 is number, z0 is number, z1 is number) returns Query
{
    fCuboid(context, id, { "corner1" : V(min(x0, x1), min(y0, y1), min(z0, z1)), "corner2" : V(max(x0, x1), max(y0, y1), max(z0, z1)) });
    return captura(context, id);
}

function cilEje(context is Context, id is Id, ax is number, ay is number, az is number, bx is number, by is number, bz is number, radio is number) returns Query
{
    fCylinder(context, id, { "bottomCenter" : V(ax, ay, az), "topCenter" : V(bx, by, bz), "radius" : radio * millimeter });
    return captura(context, id);
}

function cilZ(context is Context, id is Id, cx is number, cy is number, radio is number, z0 is number, z1 is number) returns Query
{
    return cilEje(context, id, cx, cy, z0, cx, cy, z1, radio);
}

function restar(context is Context, id is Id, objetivo is Query, herramientas is Query)
{
    if (size(evaluateQuery(context, herramientas)) == 0 || size(evaluateQuery(context, objetivo)) == 0)
        return;
    opBoolean(context, id, { "tools" : herramientas, "targets" : objetivo, "operationType" : BooleanOperationType.SUBTRACTION });
}

function unir(context is Context, id is Id, cuerpos is Query)
{
    if (size(evaluateQuery(context, cuerpos)) < 2)
        return;
    opBoolean(context, id, { "tools" : cuerpos, "operationType" : BooleanOperationType.UNION });
}

function intersecar(context is Context, id is Id, cuerpos is Query)
{
    opBoolean(context, id, { "tools" : cuerpos, "operationType" : BooleanOperationType.INTERSECTION });
}

// Une todos los cuerpos que hay bajo un identificador.
function unirTodo(context is Context, id is Id, prefijo is Id)
{
    unir(context, id, captura(context, prefijo));
}

// Cilindro hueco (tubo) en vertical.
function anillo(context is Context, id is Id, cx is number, cy is number, rExt is number, rInt is number, z0 is number, z1 is number) returns Query
{
    cilZ(context, id + "e", cx, cy, rExt, z0, z1);
    cilZ(context, id + "i", cx, cy, rInt, z0 - 1, z1 + 1);
    restar(context, id + "r", captura(context, id + "e"), captura(context, id + "i"));
    return captura(context, id + "e");
}

function girarZ(context is Context, id is Id, cuerpos is Query, angGrados is number, cx is number, cy is number)
{
    opTransform(context, id, { "bodies" : cuerpos, "transform" : rotationAround(line(V(cx, cy, 0), vector(0, 0, 1)), angGrados * degree) });
}

// Caja que atraviesa la pared en la dirección radial de un ángulo.
function ventanaRadial(context is Context, id is Id, angGrados is number, r0 is number, r1 is number, ancho is number, z0 is number, z1 is number) returns Query
{
    caja(context, id + "c", r0, r1, -ancho / 2, ancho / 2, z0, z1);
    girarZ(context, id + "g", captura(context, id + "c"), angGrados, 0, 0);
    return captura(context, id + "c");
}

// Agujero cilíndrico radial; "lat" lo desplaza a lo largo de la tangente.
function orificioRadial(context is Context, id is Id, angGrados is number, r0 is number, r1 is number, z is number, radio is number, lat is number) returns Query
{
    var c = cos(angGrados * degree);
    var s = sin(angGrados * degree);
    return cilEje(context, id, r0 * c - lat * s, r0 * s + lat * c, z, r1 * c - lat * s, r1 * s + lat * c, z, radio);
}

// Tronco de cono vertical.
function cono(context is Context, id is Id, cx is number, cy is number, z0 is number, r0 is number, z1 is number, r1 is number) returns Query
{
    fCone(context, id, { "bottomCenter" : V(cx, cy, z0), "topCenter" : V(cx, cy, z1), "bottomRadius" : r0 * millimeter, "topRadius" : r1 * millimeter });
    return captura(context, id);
}

// Prisma vertical a partir de un contorno cerrado de puntos [x, y].
function prisma(context is Context, id is Id, puntos is array, z0 is number, z1 is number) returns Query
{
    var croquis = newSketchOnPlane(context, id + "s", { "sketchPlane" : plane(V(0, 0, z0), vector(0, 0, 1), vector(1, 0, 0)) });
    var lista = [];
    for (var p in puntos)
        lista = append(lista, vector(p[0], p[1]) * millimeter);
    lista = append(lista, lista[0]);
    skPolyline(croquis, "p", { "points" : lista });
    skSolve(croquis);
    opExtrude(context, id + "e", { "entities" : qSketchRegion(id + "s"), "direction" : vector(0, 0, 1), "endBound" : BoundingType.BLIND, "endDepth" : (z1 - z0) * millimeter });
    opDeleteBodies(context, id + "d", { "entities" : qCreatedBy(id + "s", EntityType.BODY) });
    return captura(context, id);
}

// Pared que envuelve dos cilindros verticales de radios ra y rb, como una goma elástica alrededor de los dos.
function envoltura(context is Context, id is Id, ax is number, ay is number, ra is number, bx is number, by is number, rb is number, z0 is number, z1 is number) returns Query
{
    var d = sqrt((bx - ax) * (bx - ax) + (by - ay) * (by - ay));
    var t = atan2(by - ay, bx - ax);
    var f = acos((ra - rb) / d);
    cilZ(context, id + "a", ax, ay, ra, z0, z1);
    cilZ(context, id + "b", bx, by, rb, z0, z1);
    prisma(context, id + "p", [[ax + ra * cos(t + f), ay + ra * sin(t + f)], [ax + ra * cos(t - f), ay + ra * sin(t - f)],
                [bx + rb * cos(t - f), by + rb * sin(t - f)], [bx + rb * cos(t + f), by + rb * sin(t + f)]], z0, z1);
    unirTodo(context, id + "u", id);
    return captura(context, id);
}

// Hueco de una tuerca: "af" es la distancia entre caras; se hace cortando tres cajas giradas 60 grados.
function hexagono(context is Context, id is Id, cx is number, cy is number, af is number, giroGrados is number, z0 is number, z1 is number) returns Query
{
    for (var k = 0; k < 3; k += 1)
    {
        caja(context, id + ("c" ~ toString(k)), cx - af / 2, cx + af / 2, cy - 20, cy + 20, z0, z1);
        girarZ(context, id + ("g" ~ toString(k)), captura(context, id + ("c" ~ toString(k))), giroGrados + 60 * k, cx, cy);
    }
    intersecar(context, id + "i", captura(context, id));
    return captura(context, id);
}

// Lo que un cuerpo tiene dentro de un cilindro vertical centrado en el eje. Todo tiene que estar bajo "id".
function recortarCilindro(context is Context, id is Id, radio is number)
{
    cilZ(context, id + "rk", 0, 0, radio, -5, 125);
    intersecar(context, id + "ri", captura(context, id));
}

// Trozo de tubo (centrado en el eje) de "ancho" mm, mirando hacia un angulo.
function trozoTubo(context is Context, id is Id, rExt is number, rInt is number, angGrados is number, ancho is number, z0 is number, z1 is number) returns Query
{
    anillo(context, id + "t", 0, 0, rExt, rInt, z0, z1);
    caja(context, id + "c", 0, 40, -ancho / 2, ancho / 2, z0 - 1, z1 + 1);
    girarZ(context, id + "g", captura(context, id + "c"), angGrados, 0, 0);
    intersecar(context, id + "i", captura(context, id));
    return captura(context, id);
}

// Tuerca hexagonal con su agujero.
function tuerca(context is Context, id is Id, cx is number, cy is number, af is number, giroGrados is number, radio is number, z0 is number, z1 is number) returns Query
{
    hexagono(context, id + "h", cx, cy, af, giroGrados, z0, z1);
    cilZ(context, id + "a", cx, cy, radio, z0 - 1, z1 + 1);
    restar(context, id + "r", captura(context, id + "h"), captura(context, id + "a"));
    return captura(context, id);
}

// Anillo de seccion redonda (toro) tumbado: se dibuja el circulo y se le da una vuelta entera alrededor del eje z.
function toro(context is Context, id is Id, radioMedio is number, radioTubo is number, z is number) returns Query
{
    var croquis = newSketchOnPlane(context, id + "s", { "sketchPlane" : plane(V(0, 0, z), vector(0, -1, 0), vector(1, 0, 0)) });
    skCircle(croquis, "c", { "center" : vector(radioMedio, 0) * millimeter, "radius" : radioTubo * millimeter });
    skSolve(croquis);
    opRevolve(context, id + "e", { "entities" : qSketchRegion(id + "s"), "axis" : line(V(0, 0, 0), vector(0, 0, 1)), "angleForward" : 360 * degree });
    opDeleteBodies(context, id + "d", { "entities" : qCreatedBy(id + "s", EntityType.BODY) });
    return captura(context, id);
}

// PCB con sus agujeros, desde la cara de las soldaduras (y0) hacia fuera. lado = 1 para la placa A (+y) y -1 para la B (-y).
// Van dibujados en un solo croquis y salen de una sola extrusion: cortar los cilindros uno a uno seria mucho mas lento.
function placaTaladrada(context is Context, id is Id, ancho is number, z0 is number, z1 is number, y0 is number, grueso is number, lado is number, agujeros is array) returns Query
{
    var croquis = newSketchOnPlane(context, id + "s", { "sketchPlane" : plane(V(0, lado * y0, 0), vector(0, lado, 0), vector(-lado, 0, 0)) });
    skRectangle(croquis, "borde", { "firstCorner" : vector(-ancho / 2, z0) * millimeter, "secondCorner" : vector(ancho / 2, z1) * millimeter });
    for (var i = 0; i < size(agujeros); i += 1)
    {
        var a = agujeros[i];
        skCircle(croquis, "a" ~ toString(i), { "center" : vector(a[0], z1 + a[1]) * millimeter, "radius" : a[2] / 2 * millimeter });
    }
    skSolve(croquis);
    // de todas las regiones del croquis, la mayor es la placa; las demas son los agujeros
    opExtrude(context, id + "e", { "entities" : qLargest(qSketchRegion(id + "s")), "direction" : vector(0, lado, 0), "endBound" : BoundingType.BLIND, "endDepth" : grueso * millimeter });
    opDeleteBodies(context, id + "d", { "entities" : qCreatedBy(id + "s", EntityType.BODY) });
    return captura(context, id);
}

function registrar(context is Context, piezas is array, nombre is string, idp is Id, esPieza is boolean) returns array
{
    return append(piezas, { "nombre" : nombre, "q" : qCreatedBy(idp, EntityType.BODY), "esPieza" : esPieza });
}
// Nombre, color y material. Se llama una sola vez, al final, cuando ya no cambia ningun cuerpo.
function ponerPropiedades(context is Context, lista is array)
{
    for (var i = 0; i < size(lista); i += 1)
    {
        var p = lista[i];
        var c = p.esPieza ? COLORES[i % size(COLORES)] : [0.6, 0.6, 0.6];
        setProperty(context, { "entities" : p.q, "propertyType" : PropertyType.NAME, "value" : p.nombre });
        setProperty(context, { "entities" : p.q, "propertyType" : PropertyType.APPEARANCE, "value" : color(c[0], c[1], c[2], p.esPieza ? 1 : 0.5) });
        if (p.esPieza)
            setProperty(context, { "entities" : p.q, "propertyType" : PropertyType.MATERIAL, "value" : material("PLA", 1240 * kilogram / meter ^ 3) });
    }
}
// Dentro de una operacion no se puede usar getProperty sobre el contexto actual: el nombre se busca en la lista.
function nombreDe(context is Context, lista is array, cuerpo is Query) returns string
{
    for (var p in lista)
    {
        if (size(evaluateQuery(context, qIntersection([p.q, cuerpo]))) > 0)
            return p.nombre;
    }
    return "?";
}

function n2(x is number) returns string
{
    return toString(roundToPrecision(x, 2));
}

// ============================================================================
//  Comprobaciones: volumen, masa en PLA, medidas máximas e interferencias.
// ============================================================================

function analizar(context is Context, piezas is array, refs is array, avisos is array) returns string
{
    var DENSIDAD = 1.24e-3; // g/mm³ (PLA macizo)
    var t = "";
    var volTotal = 0;
    var radioMax = 0;
    for (var p in piezas)
    {
        var v = evVolume(context, { "entities" : p.q }) / (millimeter ^ 3);
        var caja3 = evBox3d(context, { "topology" : p.q, "tight" : true });
        var rx = max(abs(caja3.minCorner[0] / millimeter), abs(caja3.maxCorner[0] / millimeter));
        var ry = max(abs(caja3.minCorner[1] / millimeter), abs(caja3.maxCorner[1] / millimeter));
        radioMax = max(radioMax, max(rx, ry));
        volTotal += v;
        t = t ~ p.nombre ~ (size(evaluateQuery(context, p.q)) == 1 ? "" : " [" ~ toString(size(evaluateQuery(context, p.q))) ~ " cuerpos]")
            ~ ": V=" ~ n2(v / 1000) ~ "cm3 m=" ~ n2(v * DENSIDAD) ~ "g z" ~ n2(caja3.minCorner[2] / millimeter) ~ ".." ~ n2(caja3.maxCorner[2] / millimeter)
            ~ " x" ~ n2(caja3.minCorner[0] / millimeter) ~ ".." ~ n2(caja3.maxCorner[0] / millimeter)
            ~ " y" ~ n2(caja3.minCorner[1] / millimeter) ~ ".." ~ n2(caja3.maxCorner[1] / millimeter) ~ "\n";
    }
    t = t ~ "TOTAL: V=" ~ n2(volTotal / 1000) ~ " cm3 | m=" ~ n2(volTotal * DENSIDAD) ~ " g (PLA macizo 1,24 g/cm3; la real depende del relleno) | semiancho max (x o y) = " ~ n2(radioMax) ~ " mm\n";

    // Cada pieza contra las siguientes y contra las referencias. evCollision da un aviso por cada par de caras:
    // aqui se apunta una sola vez cada pareja de cuerpos. Tocarse (contacto) no es chocar.
    var todas = concatenateArrays([piezas, refs]);
    var nInt = 0;
    var nCon = 0;
    var contactos = "";
    for (var i = 0; i < size(piezas); i += 1)
    {
        var objetivos = [];
        for (var j = i + 1; j < size(todas); j += 1)
            objetivos = append(objetivos, todas[j].q);
        if (size(objetivos) == 0)
            continue;
        var choca = {};
        var toca = {};
        for (var c in evCollision(context, { "tools" : piezas[i].q, "targets" : qUnion(objetivos) }))
        {
            if (c["type"] == ClashType.NONE)
                continue;
            var otro = nombreDe(context, todas, c.targetBody);
            if (c["type"] == ClashType.INTERFERE || c["type"] == ClashType.TOOL_IN_TARGET || c["type"] == ClashType.TARGET_IN_TOOL)
                choca[otro] = toString(c["type"]);
            else
                toca[otro] = true;
        }
        for (var k in choca)
        {
            t = t ~ "INTERFERENCIA: " ~ piezas[i].nombre ~ " <-> " ~ k.key ~ " | " ~ k.value ~ "\n";
            nInt += 1;
        }
        for (var k in toca)
        {
            if (choca[k.key] == undefined)
            {
                contactos = contactos ~ "CONTACTO: " ~ piezas[i].nombre ~ " <-> " ~ k.key ~ "\n";
                nCon += 1;
            }
        }
    }
    t = t ~ "INTERFERENCIAS: " ~ toString(nInt) ~ " (con " ~ toString(size(refs)) ~ " referencias)\n";
    t = t ~ "CONTACTOS: " ~ toString(nCon) ~ " (se tocan sin meterse uno en otro)\n" ~ contactos;
    for (var a in avisos)
        t = t ~ "AVISO: " ~ a ~ "\n";
    return t;
}

// ============================================================================
//  Construcción de todas las piezas. Cada número de P es una cota de la interfaz.
// ============================================================================

function crearPiezas(context is Context, id is Id, P is map, ver is map) returns string
{
    var piezas = [];
    var refs = [];
    var avisos = [];
    var yOut = P.yIn + P.gPl;                      // cara exterior de las placas
    var zPl1 = P.zPl0 + P.altoPl;                  // borde de arriba de las placas
    var tor = [];                                  // tornillos de la tapita de la celda
    for (var a in P.angTor)
        tor = append(tor, [P.cx + P.rTor * cos(a * degree), P.rTor * sin(a * degree)]);
    var idp = id;
    var q = id;
    var base = qNothing();
    var h = [];

    // Comprobaciones rápidas de la alta tensión: 3 mm de PLA macizo en todas las paredes de la caja.
    var paredes = [["entre el generador y la celda", P.xBox1 - P.xCam1], ["de los lados", P.yBox - P.yCam], ["entre R30/R31 y el generador", P.xCam0 - P.xCanal1],
        ["exterior del canal de R30/R31", P.Resq - P.rCanal], ["entre el generador y R33-R35", P.zGen0 - P.zComp1], ["de la tapa de la caja", P.zTapaCaja - P.zGen1]];
    for (var w in paredes)
        avisos = append(avisos, "Pared de alta tension " ~ w[0] ~ " = " ~ n2(w[1]) ~ " mm" ~ (w[1] < 3 - 1e-9 ? " (MENOS DE 3 mm: NO VALE)" : " (cumple 3 mm)"));

    // ======================= 1. Cuerpo (funda): un tubo que se quita aflojando las dos tuercas de ojo =======================
    idp = id + "funda";
    anillo(context, idp + "a", 0, 0, P.Re, P.Ri, P.zBase, P.zTot);
    for (var s = -1; s <= 1; s += 2)
    {
        // las dos orejas, por donde salen las varillas, y su ensanche junto a la pared
        q = idp + ("o" ~ toString(s + 1));
        caja(context, q + "a", -5.4, 5.4, s * 24.4, s * 32.4, P.zTapa1, P.zTot);
        recortarCilindro(context, q, P.Re);
        q = idp + ("p" ~ toString(s + 1));
        caja(context, q + "a", -13, 13, s * 27, s * 32.6, P.zTapa1, P.zTot);
        recortarCilindro(context, q, P.Re - 0.1);
    }
    // labio que apoya en todo el borde de la tapa, con un refuerzo a 45 grados por debajo
    anillo(context, idp + "l", 0, 0, P.Re - 0.1, P.rLabio, P.zTapa1, P.zTot);
    q = idp + "m";
    cilZ(context, q + "a", 0, 0, P.Ri + 0.1, P.zTapa1 - 1, P.zTapa1 + 0.1);
    cono(context, q + "b", 0, 0, P.zTapa1 - 1.01, P.Ri, P.zTapa1 + 0.11, P.Ri - 1.12);
    restar(context, q + "z", captura(context, q + "a"), captura(context, q + "b"));
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    // el labio se corta donde asoman el zumbador, dos LED y el USB
    h = append(h, cilZ(context, idp + "h1", P.bzX, P.bzY, P.rBz + 0.6, P.zTapa1 - 1.2, 120));
    h = append(h, cilZ(context, idp + "h2", P.d2X, P.d2Y, P.rLed + 0.5, P.zTapa1 - 1.2, 120));
    h = append(h, cilZ(context, idp + "h3", P.d10X, P.d10Y, P.rLed + 0.5, P.zTapa1 - 1.2, 120));
    h = append(h, caja(context, idp + "h4", P.usbX - P.usbL / 2, P.usbX + P.usbL / 2, 0, P.usbY + P.usbA / 2, P.zTapa1 - 1.2, 120));
    for (var s = -1; s <= 1; s += 2)
        h = append(h, cilZ(context, idp + ("r" ~ toString(s + 1)), 0, s * P.rv, P.dagv / 2, 100, 120));
    for (var k = 0; k < size(P.angSalidas); k += 1)
        h = append(h, ventanaRadial(context, idp + ("x" ~ toString(k)), P.angSalidas[k], P.Ri - 1, P.Re + 1, P.anchoSalida, P.zSalida, P.zSalida + P.altoSalida));
    for (var fi = 0; fi < 3; fi += 1)
    {
        for (var co = 0; co < 2; co += 1)
            h = append(h, orificioRadial(context, idp + ("b" ~ toString(fi) ~ toString(co)), 0, P.Ri - 0.5, P.Re + 0.5, P.zBme + P.bmeL / 2 + (fi - 1) * 5, 1.5, (co - 0.5) * 5));
    }
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Cuerpo (funda)", idp, true);

    // ======================= 2. Tapa superior: S1, S2, LED, USB, J1, antena, zumbador, GPS y microSD =======================
    idp = id + "tapa";
    var t0 = P.zTapa0;
    var t1 = P.zTapa1;
    cilZ(context, idp + "a", 0, 0, P.Rlid, t0, t1 - 1.1);
    cono(context, idp + "b", 0, 0, t1 - 1.1, P.Rlid, t1, P.Rlid - 1.09);
    // marco del GPS, colgado de la tapa y abierto por -x para meterlo de lado
    var gx0 = P.gpsX - P.gpsL / 2;
    var gx1 = P.gpsX + P.gpsL / 2;
    var gy = P.gpsW / 2;
    q = idp + "g";
    caja(context, q + "a", gx0, gx1 + 1.5, -gy - 1.5, gy + 1.5, t0 - P.gpsH - 1.4, t0 + 0.1);
    base = captura(context, q);
    h = [];
    h = append(h, caja(context, q + "h1", gx0 - 2, gx1 + 0.3, -gy - 0.3, gy + 0.3, t0 - P.gpsH - 0.3, t0));
    h = append(h, caja(context, q + "h2", gx0 - 2, gx1 - 1.2, -gy + 1.2, gy - 1.2, 90, t0));
    h = append(h, caja(context, q + "h3", P.gpsX - 4.5, P.gpsX + 4.5, gy - 3, gy + 3, 90, t0 - 1.5));
    restar(context, q + "z", base, qUnion(h));
    // cuatro patas con ranura: la microSD entra de lado, y sujetan la tapa de la caja de alta tensión
    var ys = P.sdW / 2;
    var patas = [[-21, -17.2], [-6.2, -1.4]];
    for (var s = -1; s <= 1; s += 2)
    {
        for (var k = 0; k < 2; k += 1)
        {
            q = idp + ("p" ~ toString(s + 1) ~ toString(k));
            var x0 = patas[k][0];
            var x1 = patas[k][1];
            caja(context, q + "a", x0, x1, s * (ys + 0.2), s * (ys + 1.6), P.zTapaCaja + 0.1, t0 + 0.1);
            caja(context, q + "b", x0, x1, s * (gy + 1.2), s * (ys + 1.6), t0 - P.gpsH - 1.4, t0 + 0.1);
            caja(context, q + "c", x0, x1, s * (ys - 1.2), s * (ys + 0.3), P.zTapaCaja + 0.4, P.zSd - 0.1);
            caja(context, q + "d", x0, x1, s * (ys - 1.2), s * (ys + 0.3), P.zSd + 1.75, P.zSd + 2.75);
        }
    }
    // tope de la microSD
    var xt = P.sdX + P.sdL / 2;
    caja(context, idp + "t1", -1.5, xt + 1.4, ys + 0.2, ys + 1.6, P.zTapaCaja + 0.1, P.zSd + 1.75);
    caja(context, idp + "t2", xt + 0.2, xt + 1.4, ys - 1.5, ys + 1.6, P.zTapaCaja + 0.1, P.zSd + 1.75);
    for (var k = 0; k < 2; k += 1)
        cilZ(context, idp + ("n" ~ toString(k)), tor[k][0], tor[k][1], 3.8, t0 - 3, t0 + 0.1);                                 // tuercas de la tapita
    for (var s = -1; s <= 1; s += 2)
        caja(context, idp + ("s" ~ toString(s + 1)), -2.6, 2.6, s * 16.2, s * 18.8, zPl1 + 0.3, t0 + 0.1);     // topes de las placas
    anillo(context, idp + "z1", P.bzX, P.bzY, P.rBz + 1.3, P.rBz + 0.2, t0 - 1, t0 + 0.1);                                       // casquillo del zumbador
    caja(context, idp + "j1", P.j1X - 4.1, P.j1X + 4.1, P.j1Y - 2.7, P.j1Y + 2.7, t0 - 5, t0 + 0.1);                             // pozo de J1
    girarZ(context, idp + "j2", captura(context, idp + "j1"), P.j1ang, P.j1X, P.j1Y);
    unirTodo(context, idp + "v", idp);
    recortarCilindro(context, idp, P.Rlid);
    base = captura(context, idp);
    h = [];
    for (var s = -1; s <= 1; s += 2)
        h = append(h, cilZ(context, idp + ("r" ~ toString(s + 1)), 0, s * P.rv, P.dagv / 2, 90, 120));
    h = append(h, cilZ(context, idp + "h1", P.cx, 0, P.rCelda + 0.4, 90, 120));
    h = append(h, caja(context, idp + "h2", P.cx + 5, 28.4, 1, 4.4, 90, t0 + 1.2));                                               // paso del cable del positivo
    for (var k = 0; k < 2; k += 1)
    {
        h = append(h, cilZ(context, idp + ("e" ~ toString(k)), tor[k][0], tor[k][1], P.dTor / 2, 90, 120));
        h = append(h, hexagono(context, idp + ("f" ~ toString(k)), tor[k][0], tor[k][1], P.afT + 0.3, 0, 90, t0 - 0.4));
    }
    h = append(h, caja(context, idp + "s1", P.s1X - P.swL / 2 - 0.2, P.s1X + P.swL / 2 + 0.2, P.s1Y - P.swA / 2 - 0.2, P.s1Y + P.swA / 2 + 0.2, 90, 120));
    h = append(h, caja(context, idp + "s3", P.s2X - P.swA / 2 - 0.2, P.s2X + P.swA / 2 + 0.2, P.s2Y - P.swL / 2 - 0.2, P.s2Y + P.swL / 2 + 0.2, 90, 120));
    h = append(h, cilZ(context, idp + "l1", P.d2X, P.d2Y, P.rLed + 0.2, 90, 120));
    h = append(h, cilZ(context, idp + "l2", P.d3X, P.d3Y, P.rLed + 0.2, 90, 120));
    h = append(h, cilZ(context, idp + "l3", P.d10X, P.d10Y, P.rLed + 0.2, 90, 120));
    h = append(h, cilZ(context, idp + "bz", P.bzX, P.bzY, P.rBz + 0.2, 90, 120));
    h = append(h, cilZ(context, idp + "an", P.antX, P.antY, 1.1, 90, 120));
    h = append(h, caja(context, idp + "us", P.usbX - P.usbL / 2, P.usbX + P.usbL / 2, P.usbY - P.usbA / 2, P.usbY + P.usbA / 2, 90, 120));
    q = idp + "j3";
    caja(context, q + "a", P.j1X - 2.8, P.j1X + 2.8, P.j1Y - 1.5, P.j1Y + 1.5, t0 - 4, 120);
    cilZ(context, q + "b", P.j1X - 1.27, P.j1Y, 0.55, 90, 120);
    cilZ(context, q + "c", P.j1X + 1.27, P.j1Y, 0.55, 90, 120);
    girarZ(context, q + "g", captura(context, q), P.j1ang, P.j1X, P.j1Y);
    h = append(h, captura(context, q));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Tapa superior", idp, true);

    // ======================= 3. Tapita de la celda: lleva el contacto positivo y se quita con dos tornillos M3 =======================
    idp = id + "tapita";
    cilZ(context, idp + "a", P.cx, 0, P.rCelda + 0.1, 111.6, t1 + 0.1);
    for (var k = 0; k < 2; k += 1)
        envoltura(context, idp + ("e" ~ toString(k)), P.cx, 0, 11.6, tor[k][0], tor[k][1], 3.7, t1, P.zTot);
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    // lengüeta de 1,6 mm donde se engancha el contacto Keystone 209
    h = append(h, caja(context, idp + "h1", P.cx - 4.4, P.cx + 4.4, -6.4, 4.4, 113.2, 114.3));
    h = append(h, caja(context, idp + "h2", P.cx - 4.4, P.cx + 4.4, 4, 6.2, 90, 114.3));
    for (var k = 0; k < 2; k += 1)
    {
        h = append(h, cilZ(context, idp + ("t" ~ toString(k)), tor[k][0], tor[k][1], P.dTor / 2, 90, 120));
        h = append(h, cono(context, idp + ("c" ~ toString(k)), tor[k][0], tor[k][1], P.zTot - 1.75, 1.55, P.zTot + 0.01, 3.2));
    }
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Tapita de la celda", idp, true);

    // ======================= 4. Base del conducto: rejilla, fundas de las varillas, laberinto, puntales y soporte del anillo =======================
    idp = id + "base";
    // suelo con la rejilla de entrada de aire; los nervios son algo más altos que el suelo
    q = idp + "s";
    cilZ(context, q + "a", 0, 0, P.Re, 0, P.zBase);
    cilZ(context, q + "b", 0, 0, P.rRej + 0.2, P.zBase - 0.5, P.gNervio);
    unirTodo(context, q + "u", q);
    base = captura(context, q);
    h = [];
    for (var k = -3; k <= 3; k += 1)
    {
        var yMax = abs(k * P.pasoRej) + P.ranRej / 2;
        if (yMax < P.rRej)
        {
            var semi = sqrt(P.rRej * P.rRej - yMax * yMax);
            h = append(h, caja(context, q + ("g" ~ toString(k + 3)), -semi, semi, k * P.pasoRej - P.ranRej / 2, k * P.pasoRej + P.ranRej / 2, -1, 4));
        }
    }
    restar(context, q + "z", base, qUnion(h));
    anillo(context, idp + "b", 0, 0, P.Rlid, P.Rlid - 1.6, P.zBase - 0.5, 7);
    for (var k = 0; k < 4; k += 1)      // apoyos de las cuatro varillas de nailon
        cilZ(context, idp + ("n" ~ toString(k)), P.rNylon * cos(P.angNylon[k] * degree), P.rNylon * sin(P.angNylon[k] * degree), 3.2, P.zBase - 0.5, 6);
    // laberinto: seis pantallas detrás de las salidas de aire
    var ri = P.rDef - P.gDef;
    var zL = P.zSalida + P.altoSalida + 2;
    for (var k = 0; k < size(P.angSalidas); k += 1)
    {
        trozoTubo(context, idp + ("la" ~ toString(k)), P.Rlid, ri, P.angSalidas[k], P.anchoSalida + 2 * P.margenDef, 5, 10);
        trozoTubo(context, idp + ("lb" ~ toString(k)), P.rDef, ri, P.angSalidas[k], P.anchoSalida + 2 * P.margenDef, 5, zL);
    }
    trozoTubo(context, idp + "r0", P.Rlid, P.Rlid - 1.6, 90, 15.2, 6, 13);                    // refuerzo del aro junto a las varillas de acero
    trozoTubo(context, idp + "r1", P.Rlid, P.Rlid - 1.6, 270, 15.2, 6, 13);
    for (var k = 0; k < 4; k += 1)      // cuatro puntales que sujetan el borde del separador
        trozoTubo(context, idp + ("pu" ~ toString(k)), P.Rlid, P.Rlid - P.gPuntal, P.angNylon[k], P.aPuntal, 5, P.zSep0);
    for (var k = 0; k < 3; k += 1)      // apoyo de los tres postes del anillo
        trozoTubo(context, idp + ("ba" ~ toString(k)), 25.2, 20.6, 120 * k, 13, 0.5, P.zBase + 1);
    for (var k = 0; k < 3; k += 1)
        cilZ(context, idp + ("po" ~ toString(k)), P.rAnillo * cos(120 * k * degree), P.rAnillo * sin(120 * k * degree), 3, P.zBase - 0.5, P.zAnillo);
    unirTodo(context, idp + "v", idp);
    // columnas: 3 mm de PLA alrededor de cada varilla de acero
    q = idp + "c1";
    cilZ(context, q + "a", 0, P.rv, P.rFundaV, 0.5, P.zCubo);
    recortarCilindro(context, q, P.Rlid);
    q = idp + "c2";
    envoltura(context, q + "a", 0, -P.rv, P.rFundaV, P.xW46, -P.rv, P.dW46 / 2 + 3, 0.5, P.zCubo);
    recortarCilindro(context, q, P.Rlid);
    unirTodo(context, idp + "w", idp);
    base = captura(context, idp);
    h = [];
    // sitio del anillo (sin tocar los tres postes) y rebaje para meterlo inclinado
    q = idp + "ha";
    anillo(context, q + "a", 0, 0, P.rAnillo + 2.45, P.rAnillo - 2.45, P.zAnillo - 2.45, P.zAnillo + 2.9);
    base = captura(context, q);
    for (var k = 0; k < 3; k += 1)
        h = append(h, cilZ(context, q + ("p" ~ toString(k)), P.rAnillo * cos(120 * k * degree), P.rAnillo * sin(120 * k * degree), 3.2, 0, P.zAnillo));
    restar(context, q + "z", base, qUnion(h));
    h = [captura(context, q)];
    h = append(h, anillo(context, idp + "hb", 0, 0, 24.3, 23, P.zAnillo + 2.8, 15));
    for (var k = 0; k < 3; k += 1)
    {
        var px = P.rAnillo * cos(120 * k * degree);
        var py = P.rAnillo * sin(120 * k * degree);
        var tx = 8 * cos((120 * k - 90) * degree);
        var ty = 8 * sin((120 * k - 90) * degree);
        h = append(h, cilEje(context, idp + ("hc" ~ toString(k)), px + tx, py + ty, P.zAnillo, px - tx, py - ty, P.zAnillo, P.dTuboAnillo / 2 + 0.3));
    }
    for (var s = -1; s <= 1; s += 2)
    {
        h = append(h, cilZ(context, idp + ("hd" ~ toString(s + 1)), 0, s * P.rv, P.dagv / 2, -1, 60));
        h = append(h, hexagono(context, idp + ("he" ~ toString(s + 1)), 0, s * P.rv, P.afT + 0.3, 30, -1, P.zVar0 + P.hT + 0.2));
    }
    for (var k = 0; k < 4; k += 1)
        h = append(h, cilZ(context, idp + ("hf" ~ toString(k)), P.rNylon * cos(P.angNylon[k] * degree), P.rNylon * sin(P.angNylon[k] * degree), 1.6, -1, 60));
    h = append(h, cilZ(context, idp + "hg", P.xW46, -P.rv, P.dW46 / 2, 4.2, 60));                // canal del cable del anillo
    h = append(h, cilEje(context, idp + "hh", P.xW46, -P.rv, 5, P.xW46 * 0.75, -P.rAnillo + 1.2, 5, P.dW46 / 2));
    // la base es todo lo que hay bajo su identificador menos las herramientas que acabamos de crear
    restar(context, idp + "z", qSubtraction(captura(context, idp), qUnion(h)), qUnion(h));
    piezas = registrar(context, piezas, "Base del conducto", idp, true);

    // ======================= 5. Soporte del hilo =======================
    idp = id + "hilo";
    var ap = P.lado * cos(30 * degree);
    var zF1 = P.zHilo - P.altoClavija / 2;
    var zF0 = zF1 - P.grosorMarco;
    var lb = P.lado + P.anchoMarco * tan(30 * degree);
    for (var k = 0; k < 6; k += 1)
    {
        q = idp + ("m" ~ toString(k));
        caja(context, q + "a", -lb / 2, lb / 2, ap - P.anchoMarco / 2, ap + P.anchoMarco / 2, zF0, zF1);
        girarZ(context, q + "g", captura(context, q + "a"), 60 * k, 0, 0);
        cilZ(context, idp + ("c" ~ toString(k)), P.lado * cos(60 * k * degree), P.lado * sin(60 * k * degree), P.dClavija / 2, zF1 - 0.5, zF1 + P.altoClavija);
    }
    for (var k = 0; k < 4; k += 1)
        ventanaRadial(context, idp + ("o" ~ toString(k)), P.angNylon[k], ap, 29, 7.2, zF0, zF1);
    q = idp + "e";       // columnita del enchufe del cable de alta tensión (W44)
    cilZ(context, q + "a", P.xHV, 0, 2.2, zF0, P.zHilo + 5);
    caja(context, q + "b", P.xHV - 3, -P.lado, -3, 3, 0, 60);
    intersecar(context, q + "i", captura(context, q));
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    for (var k = 0; k < 4; k += 1)
        h = append(h, cilZ(context, idp + ("h" ~ toString(k)), P.rNylon * cos(P.angNylon[k] * degree), P.rNylon * sin(P.angNylon[k] * degree), 1.6, 0, 60));
    h = append(h, cilZ(context, idp + "x1", P.xHV, 0, P.dEnchufe / 2 + 0.05, P.zHilo - 0.1, 60));
    h = append(h, caja(context, idp + "x2", P.xHV - 0.2, P.xHV + 2, -3, 3, P.zHilo - 0.2, P.zHilo + 0.9));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Soporte del hilo", idp, true);

    // ======================= 6. Separador =======================
    idp = id + "separador";
    cilZ(context, idp + "a", 0, 0, P.Rlid, P.zSep0, P.zSep1);
    for (var s = -1; s <= 1; s += 2)       // refuerzos cónicos alrededor de las varillas, por debajo
    {
        q = idp + ("b" ~ toString(s + 1));
        cono(context, q + "a", 0, s * P.rv, P.zCubo, P.rCubo - 1.5, P.zSep0 + 0.1, P.rCubo + 2);
        recortarCilindro(context, q, P.Rlid);
    }
    unirTodo(context, idp + "v", idp);
    // ranura de 1 mm donde encaja y se sella el núcleo
    var zR = P.zSep1 - P.ranura;
    q = idp + "g";
    caja(context, q + "a", -40, P.xBox1 + 0.2, -P.yBox - 0.2, P.yBox + 0.2, zR, 50);
    recortarCilindro(context, q, P.Resq + 0.2);
    base = captura(context, q);
    h = [];
    caja(context, q + "h1" + "a", -40, P.xCanal1 - 0.2, -P.yCam + 0.2, P.yCam - 0.2, zR - 1, 60);
    recortarCilindro(context, q + "h1", P.rCanal - 0.2);
    h = append(h, captura(context, q + "h1"));
    h = append(h, caja(context, q + "h2", P.xCanal1 - 0.3, P.xCam1 - 0.2, -6.8, 6.8, zR - 1, 60));
    h = append(h, caja(context, q + "h3", P.xCam0 + 0.2, P.xCam1 - 0.2, -P.yCam + 0.2, P.yCam - 0.2, zR - 1, 60));
    restar(context, q + "z", base, qUnion(h));
    h = [captura(context, q)];
    h = append(h, cilZ(context, idp + "h1", P.xHV, 0, P.dHV / 2, 0, 60));
    for (var s = -1; s <= 1; s += 2)
        h = append(h, cilZ(context, idp + ("r" ~ toString(s + 1)), 0, s * P.rv, P.dagv / 2, 0, 60));
    h = append(h, cilZ(context, idp + "h2", P.xW46, -P.rv, P.dW46 / 2 + 0.1, 0, 60));
    restar(context, idp + "z", qSubtraction(captura(context, idp), qUnion(h)), qUnion(h));
    piezas = registrar(context, piezas, "Separador", idp, true);

    // ======================= 7. Núcleo: caja de alta tensión, cuna de la celda, carriles y soporte de U1 y del BME280 =======================
    idp = id + "nucleo";
    var zt = P.zTapa0;
    q = idp + "c";
    caja(context, q + "a", -40, P.xBox1, -P.yBox, P.yBox, zR, P.zBox1);
    caja(context, q + "b", -40, P.xCam0, -P.yBox, P.yBox, zR, P.zChim);
    unirTodo(context, q + "u", q);
    recortarCilindro(context, q, P.Resq);
    base = captura(context, q);
    h = [];
    caja(context, q + "h1" + "a", -40, P.xCanal1, -P.yCam, P.yCam, zR - 1, 120);                                   // canal de R30 y R31
    recortarCilindro(context, q + "h1", P.rCanal);
    h = append(h, captura(context, q + "h1"));
    h = append(h, caja(context, q + "h2", P.xCam0, P.xCam1, -P.yCam, P.yCam, zR - 1, P.zComp1));                    // sitio de R33, R34 y R35
    h = append(h, caja(context, q + "h3", P.xCanal1 - 1, P.xCam0 + 1, -7, 7, zR - 1, P.zComp1));                    // paso del nudo de alta tensión al canal
    h = append(h, caja(context, q + "h4", P.xCam0, P.xCam1, -P.yCam, P.yCam, P.zGen0, 120));                        // generador
    h = append(h, caja(context, q + "h5", -4, 3.2, -7.6, 7.6, P.zComp1 - 1, P.zGen0 + 1));                          // salida de alta tensión del generador
    h = append(h, caja(context, q + "h6", P.xCam1 - 1, P.xBox1 + 1, -9.6, -2.6, P.zGen1 - 4, 120));                 // cables de 12 V
    h = append(h, caja(context, q + "h7", -27.6, -24.9, -40, 0, P.zChim - 3.2, 120));                               // cable del divisor de tensión
    restar(context, q + "z", base, qUnion(h));
    // cuna de la celda: dos medias cañas de 38 a 168 grados
    var rc = P.rCelda + P.hCelda;
    for (var s = -1; s <= 1; s += 2)
    {
        q = idp + ("k" ~ toString(s + 1));
        anillo(context, q + "a", P.cx, 0, rc + P.pCuna, rc, P.zSep1, P.zCelda1 - 1.5);
        var abanico = [[P.cx, 0]];
        for (var a = 38; a <= 168; a += 13)
            abanico = append(abanico, [P.cx + 20 * cos(a * degree), s * 20 * sin(a * degree)]);
        prisma(context, q + "p", abanico, 0, 120);
        intersecar(context, q + "i", captura(context, q));
        base = captura(context, q);
        h = [];
        h = append(h, caja(context, q + "h1", -40, P.xBox1 - 0.5, -40, 40, 0, 120));
        h = append(h, caja(context, q + "h2", -40, P.xBox1 + 0.15, -40, 40, P.zBox1, 121));
        restar(context, q + "z", base, qUnion(h));
    }
    // cuatro carriles donde entran las placas por arriba
    var e = P.wPl / 2;
    for (var sx = -1; sx <= 1; sx += 2)
    {
        for (var sy = -1; sy <= 1; sy += 2)
        {
            q = idp + ("r" ~ toString(sx + 1) ~ toString(sy + 1));
            caja(context, q + "a", sx * (e - 0.9), sx * 29.5, sy * 13.2, sy * 20.6, P.zSep1, zt);
            base = captura(context, q);
            h = [];
            h = append(h, caja(context, q + "h1", 0, sx * (e + 0.25), sy * P.yRan0, sy * P.yRan1, P.zSep1 - 1, zt + 1));
            h = append(h, caja(context, q + "h2", 0, sx * (e - 0.45), 0, sy * (P.yRan0 + 0.15), P.zSep1 - 1, zt + 1));
            if (sx > 0 && sy < 0)
                h = append(h, caja(context, q + "h3", 20, 32, -22, -12, 104.6, 120));                              // ahí va J1
            restar(context, q + "z", base, qUnion(h));
            recortarCilindro(context, q, P.Resq);
        }
    }
    for (var s = -1; s <= 1; s += 2)
    {
        // aleta de la cuna al carril, pared del hueco de U1 y BME280, y pestañas que los abrazan
        envoltura(context, idp + ("e" ~ toString(s + 1)), P.cx + 10.1 * cos(40 * degree), s * 10.1 * sin(40 * degree), 0.7, 26.6, s * 13.6, 0.7, P.zSep1, zt - 21);
        caja(context, idp + ("f" ~ toString(s + 1)), 24.4, P.xPlaca1, s * 5.6, s * 7, P.zSep1, zt - 21);
        caja(context, idp + ("g" ~ toString(s + 1)), P.xPlaca1 - 0.5, 28.7, s * (P.u1W / 2 + 0.2), s * (P.u1W / 2 + 1.4), P.zU1 + 5.5, P.zU1 + 16.5);
        caja(context, idp + ("h" ~ toString(s + 1)), P.xPlaca1 - 0.5, 29.9, s * (P.bmeW / 2 + 0.2), s * (P.bmeW / 2 + 1.2), P.zBme - 1.2, P.zBme + P.bmeL + 0.4);
    }
    caja(context, idp + "p1", P.xPlaca0, P.xPlaca1, -7, 7, P.zSep1, zt - 21);
    caja(context, idp + "p2", P.xPlaca1 - 0.5, 28.7, 0.2, 5.4, P.zU1 - 2, P.zU1 - 0.3);
    caja(context, idp + "p3", P.xPlaca1 - 0.5, 29.9, -7, 7, P.zBme - 1.6, P.zBme - 0.3);
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    h = append(h, cilZ(context, idp + "x1", P.cx, 0, rc, P.zSep1 - 2, 121));
    h = append(h, caja(context, idp + "x2", 24, 32, -4.5, -0.1, P.zSep1 - 1, P.zSep1 + 1.8));                       // por aquí sale la tira del negativo
    restar(context, idp + "z", base, qUnion(h));
    recortarCilindro(context, idp, P.Resq);
    piezas = registrar(context, piezas, "Nucleo", idp, true);

    // ======================= 8. Tapa de la caja de alta tensión =======================
    idp = id + "tapacaja";
    caja(context, idp + "a", P.xCam0 + 0.2, P.xBox1, -P.yBox, P.yBox, P.zBox1, P.zTapaCaja);
    caja(context, idp + "b", P.xCam0 + 0.2, P.xCam1 - 0.2, -P.yCam + 0.2, P.yCam - 0.2, P.zGen1, P.zBox1 + 0.1);
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    h = append(h, caja(context, idp + "h1", P.xCam1 + 0.6, P.xBox1 + 1, -9.6, -2.6, P.zBox1 - 3, P.zTapaCaja + 0.1));
    h = append(h, caja(context, idp + "h2", -3, P.xCam1 + 1, -9.5, 9.5, 90, P.zBox1));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Tapa de la caja de alta tension", idp, true);

    // ======================= Referencias: no se imprimen, solo sirven para ver si algo choca =======================
    if (ver.referencias)
    {
        // las dos PCB: A en +y y B en -y
        for (var s = 1; s >= -1; s -= 2)
        {
            var letra = s > 0 ? "A" : "B";
            idp = id + ("refp" ~ letra);
            if (ver.agujeros)
                placaTaladrada(context, idp, P.wPl, P.zPl0, zPl1, P.yIn, P.gPl, s, TALADROS[letra]);
            else
                caja(context, idp + "e", -P.wPl / 2, P.wPl / 2, s * P.yIn, s * yOut, P.zPl0, zPl1);
            refs = registrar(context, refs, "REF placa " ~ letra, idp, false);
        }
        for (var s = -1; s <= 1; s += 2)
        {
            var y = s * P.rv;
            var lado = s > 0 ? " +y" : " -y";
            idp = id + ("refv" ~ toString(s + 1));
            cilZ(context, idp, 0, y, P.dv / 2, P.zVar0, P.zVar1);
            refs = registrar(context, refs, "REF varilla M3 de acero" ~ lado, idp, false);
            idp = id + ("refta" ~ toString(s + 1));
            tuerca(context, idp, 0, y, P.afT, 30, P.dv / 2 + 0.01, P.zVar0, P.zVar0 + P.hT);
            refs = registrar(context, refs, "REF tuerca M3 de abajo" ~ lado, idp, false);
            idp = id + ("reftb" ~ toString(s + 1));
            tuerca(context, idp, 0, y, P.afT, 30, P.dv / 2 + 0.01, P.zSep1 + 0.6, P.zSep1 + 0.6 + P.hT);
            refs = registrar(context, refs, "REF tuerca M3 del separador" ~ lado, idp, false);
            // tuerca de ojo: aro de 13 mm sobre una base de 7,5 mm
            idp = id + ("refo" ~ toString(s + 1));
            cilEje(context, idp + "a", 0, y - 1.5, P.zTot + 9.2, 0, y + 1.5, P.zTot + 9.2, 6.5);
            base = captura(context, idp + "a");
            h = [cilEje(context, idp + "b", 0, y - 4, P.zTot + 9.2, 0, y + 4, P.zTot + 9.2, 3.5)];
            h = append(h, cilZ(context, idp + "c", 0, y, 1.6, P.zTot - 5, P.zVar1 + 0.4));
            restar(context, idp + "d", base, qUnion(h));
            anillo(context, idp + "e", 0, y, 3.75, P.dv / 2 + 0.01, P.zTot, P.zTot + 3);
            unirTodo(context, idp + "u", idp);
            refs = registrar(context, refs, "REF tuerca de ojo M3" ~ lado, idp, false);
        }
        idp = id + "refcelda";
        cilZ(context, idp, P.cx, 0, P.rCelda, P.zCelda0 + 0.3, P.zCelda1 - 0.3);
        refs = registrar(context, refs, "REF celda 18650", idp, false);
        idp = id + "refgen";
        caja(context, idp, (P.xCam0 + P.xCam1) / 2 - P.genA / 2, (P.xCam0 + P.xCam1) / 2 + P.genA / 2, -P.genF / 2, P.genF / 2, P.zGen0 + 0.3, P.zGen0 + 0.3 + P.genL);
        refs = registrar(context, refs, "REF generador de alta tension", idp, false);
        idp = id + "refgps";
        caja(context, idp, gx0, gx1, -gy, gy, t0 - P.gpsH - 0.05, t0 - 0.1);
        refs = registrar(context, refs, "REF GPS", idp, false);
        idp = id + "refsd";
        caja(context, idp + "a", P.sdX - P.sdL / 2, xt, -ys, ys, P.zSd, P.zSd + 1.6);
        caja(context, idp + "b", P.sdX - P.sdL / 2 + 0.6, P.sdX + 3, -7.2, 7.2, P.zSd + 1.5, P.zSd + 3.45);
        unirTodo(context, idp + "u", idp);
        refs = registrar(context, refs, "REF lector microSD", idp, false);
        idp = id + "refbme";
        caja(context, idp, P.xPlaca1 + 0.05, P.xPlaca1 + 2.55, -P.bmeW / 2, P.bmeW / 2, P.zBme, P.zBme + P.bmeL);
        refs = registrar(context, refs, "REF BME280", idp, false);
        idp = id + "refu1";
        caja(context, idp, P.xPlaca1 + 0.05, P.xPlaca1 + 2.45, -P.u1W / 2, P.u1W / 2, P.zU1, P.zU1 + 22);
        refs = registrar(context, refs, "REF proteccion U1", idp, false);
        // resistencias de alta tension: R30 y R31 de pie en su canal, R33 a R35 tumbadas debajo del generador
        var xr = (P.xCanal1 - 28) / 2 - 0.02;
        var zr = P.zSep1 + 2.35;
        idp = id + "refr30";
        caja(context, idp, xr - 1.27, xr + 1.27, -3, 5, P.zSep1 + 0.5, P.zSep1 + 27.93);
        refs = registrar(context, refs, "REF R30", idp, false);
        idp = id + "refr31";
        caja(context, idp, xr - 1.27, xr + 1.27, -3, 5, P.zSep1 + 28.3, P.zSep1 + 55.73);
        refs = registrar(context, refs, "REF R31", idp, false);
        for (var k = 0; k < 3; k += 1)
        {
            idp = id + ("refrr" ~ toString(k));
            cilEje(context, idp, -13.1, 7.2 * (1 - k), zr, -4.1, 7.2 * (1 - k), zr, 2);
            refs = registrar(context, refs, "REF R" ~ toString(33 + k), idp, false);
        }
        idp = id + "refw44";
        cilZ(context, idp, P.xHV, 0, 2, P.zHilo + 5.5, P.zSep1 + 0.3);
        refs = registrar(context, refs, "REF cable de alta tension W44", idp, false);
        idp = id + "refani";
        toro(context, idp, P.rAnillo, P.dTuboAnillo / 2, P.zAnillo);
        refs = registrar(context, refs, "REF anillo", idp, false);
        for (var k = 0; k < 4; k += 1)
        {
            // varilla de nailon con sus dos tuercas, una por debajo y otra por encima del marco
            var nx = P.rNylon * cos(P.angNylon[k] * degree);
            var ny = P.rNylon * sin(P.angNylon[k] * degree);
            var zM1 = P.zHilo - P.altoClavija / 2;
            idp = id + ("refny" ~ toString(k));
            cilZ(context, idp + "a", nx, ny, 1.5, 0.2, 21.5);
            hexagono(context, idp + "b", nx, ny, 5.5, 30, zM1 - P.grosorMarco - 2.6, zM1 - P.grosorMarco - 0.1);
            hexagono(context, idp + "c", nx, ny, 5.5, 30, zM1 + 0.1, zM1 + 2.5);
            unirTodo(context, idp + "u", idp);
            refs = registrar(context, refs, "REF varilla de nailon " ~ toString(k + 1), idp, false);
        }
        // lo que asoma por la tapa superior
        for (var k = 0; k < 2; k += 1)
        {
            idp = id + ("refs" ~ toString(k));
            var sx = k == 0 ? P.s1X : P.s2X;
            var sy = k == 0 ? P.s1Y : P.s2Y;
            caja(context, idp + "a", sx - P.swL / 2, sx + P.swL / 2, sy - P.swA / 2, sy + P.swA / 2, t1 - 6.2, t1 - 0.2);
            caja(context, idp + "b", sx - 2.2, sx + 0.2, sy - 1, sy + 1, t1 - 0.3, P.zTot - 0.1);
            unirTodo(context, idp + "u", idp);
            if (k == 1)
                girarZ(context, idp + "g", captura(context, idp), 90, sx, sy);
            refs = registrar(context, refs, "REF interruptor S" ~ toString(k + 1), idp, false);
        }
        var leds = [["D2", P.d2X, P.d2Y], ["D3", P.d3X, P.d3Y], ["D10", P.d10X, P.d10Y]];
        for (var k = 0; k < 3; k += 1)
        {
            idp = id + ("refl" ~ toString(k));
            cilZ(context, idp + "a", leds[k][1], leds[k][2], P.rLed, t0 - 4, P.zTot - 0.3);
            cilZ(context, idp + "b", leds[k][1], leds[k][2], P.rLed + 0.4, t0 - 4.8, t0 - 3.8);
            unirTodo(context, idp + "u", idp);
            refs = registrar(context, refs, "REF LED " ~ leds[k][0], idp, false);
        }
        idp = id + "refbz";
        cilZ(context, idp, P.bzX, P.bzY, P.rBz, t0 - 6, P.zTot - 0.5);
        refs = registrar(context, refs, "REF zumbador", idp, false);
        idp = id + "refj1";
        caja(context, idp + "a", P.j1X - 2.54, P.j1X + 2.54, P.j1Y - 1.25, P.j1Y + 1.25, t0 - 3.9, P.zTot - 0.1);
        girarZ(context, idp + "g", captura(context, idp + "a"), P.j1ang, P.j1X, P.j1Y);
        refs = registrar(context, refs, "REF tapon J1", idp, false);
        for (var k = 0; k < 2; k += 1)
        {
            idp = id + ("refto" ~ toString(k));
            cilZ(context, idp + "a", tor[k][0], tor[k][1], 1.5, t0 - 4, P.zTot - 1.6);
            cono(context, idp + "b", tor[k][0], tor[k][1], P.zTot - 1.7, 1.5, P.zTot - 0.02, 3);
            unirTodo(context, idp + "u", idp);
            refs = registrar(context, refs, "REF tornillo de la tapita " ~ toString(k + 1), idp, false);
            idp = id + ("reftt" ~ toString(k));
            tuerca(context, idp, tor[k][0], tor[k][1], P.afT, 0, 1.51, t0 - 2.9, t0 - 0.5);
            refs = registrar(context, refs, "REF tuerca de la tapita " ~ toString(k + 1), idp, false);
        }
        if (ver.componentes)
        {
            for (var k = 0; k < size(BLOQUES); k += 1)
            {
                var b = BLOQUES[k];
                var m = b[1] == "A" ? 1 : -1;       // la placa A mira a +y y la B a -y
                idp = id + ("refc" ~ toString(k));
                for (var j = 0; j < size(b[2]); j += 1)
                {
                    var c = b[2][j];
                    caja(context, idp + ("a" ~ toString(j)), -m * c[0], -m * c[1], m * (yOut + c[4]), m * (yOut + c[5]), zPl1 + c[2], zPl1 + c[3]);
                }
                unirTodo(context, idp + "u", idp);
                refs = registrar(context, refs, "REF " ~ b[0], idp, false);
            }
        }
    }

    ponerPropiedades(context, concatenateArrays([piezas, refs]));
    return analizar(context, piezas, refs, avisos);
}

// ============================================================================
//  Interfaz: cada parámetro lleva su intervalo [mínimo, por defecto, máximo].
// ============================================================================

annotation { "Feature Type Name" : "CanSatPiezasV4" }
export const cansatPiezasV4 = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        // <INTERFAZ> lo escribe render/v4/fs_v4.py
        annotation { "Group Name" : "Cuerpo y tapas", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Radio exterior del cuerpo" }
            isLength(definition.Re, { (millimeter) : [0, 33, 200] } as LengthBoundSpec);
            annotation { "Name" : "Radio interior del cuerpo" }
            isLength(definition.Ri, { (millimeter) : [0, 31.8, 200] } as LengthBoundSpec);
            annotation { "Name" : "Radio de las piezas que entran en el cuerpo [supuesto]" }
            isLength(definition.Rlid, { (millimeter) : [0, 31.6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Radio del nucleo [supuesto]" }
            isLength(definition.Resq, { (millimeter) : [0, 31.4, 200] } as LengthBoundSpec);
            annotation { "Name" : "Grosor del suelo" }
            isLength(definition.zBase, { (millimeter) : [0, 2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Separador: cara de abajo" }
            isLength(definition.zSep0, { (millimeter) : [0, 40, 200] } as LengthBoundSpec);
            annotation { "Name" : "Separador: cara de arriba" }
            isLength(definition.zSep1, { (millimeter) : [0, 43, 200] } as LengthBoundSpec);
            annotation { "Name" : "Tapa superior: cara de abajo" }
            isLength(definition.zTapa0, { (millimeter) : [0, 111, 200] } as LengthBoundSpec);
            annotation { "Name" : "Tapa superior: cara de arriba" }
            isLength(definition.zTapa1, { (millimeter) : [0, 113, 200] } as LengthBoundSpec);
            annotation { "Name" : "Altura total del cuerpo" }
            isLength(definition.zTot, { (millimeter) : [0, 115, 200] } as LengthBoundSpec);
            annotation { "Name" : "Radio interior del labio del cuerpo [supuesto]" }
            isLength(definition.rLabio, { (millimeter) : [0, 30.4, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Varillas de acero M3", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Distancia de las varillas al eje [supuesto]" }
            isLength(definition.rv, { (millimeter) : [0, 28.7, 200] } as LengthBoundSpec);
            annotation { "Name" : "Diametro de la varilla (solo referencia)" }
            isLength(definition.dv, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            annotation { "Name" : "Diametro del agujero de la varilla [supuesto]" }
            isLength(definition.dagv, { (millimeter) : [0, 3.4, 200] } as LengthBoundSpec);
            annotation { "Name" : "Tuerca M3: distancia entre caras" }
            isLength(definition.afT, { (millimeter) : [0, 5.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Tuerca M3: altura" }
            isLength(definition.hT, { (millimeter) : [0, 2.4, 200] } as LengthBoundSpec);
            annotation { "Name" : "Extremo de abajo de la varilla [supuesto]" }
            isLength(definition.zVar0, { (millimeter) : [0, 0.2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Extremo de arriba de la varilla (solo referencia) [supuesto]" }
            isLength(definition.zVar1, { (millimeter) : [0, 119, 200] } as LengthBoundSpec);
            annotation { "Name" : "Radio de la columna aislante de la varilla [supuesto]" }
            isLength(definition.rFundaV, { (millimeter) : [0, 4.75, 200] } as LengthBoundSpec);
            annotation { "Name" : "Altura de la columna aislante [supuesto]" }
            isLength(definition.zCubo, { (millimeter) : [0, 37, 200] } as LengthBoundSpec);
            annotation { "Name" : "Radio medio del refuerzo conico del separador [supuesto]" }
            isLength(definition.rCubo, { (millimeter) : [0, 8.5, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Conducto y propulsor", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Altura del hilo" }
            isLength(definition.zHilo, { (millimeter) : [0, 20, 200] } as LengthBoundSpec);
            annotation { "Name" : "Altura del centro del anillo" }
            isLength(definition.zAnillo, { (millimeter) : [0, 8, 200] } as LengthBoundSpec);
            annotation { "Name" : "Lado del hexagono del hilo" }
            isLength(definition.lado, { (millimeter) : [0, 21, 200] } as LengthBoundSpec);
            annotation { "Name" : "Marco del hilo: ancho [supuesto]" }
            isLength(definition.anchoMarco, { (millimeter) : [0, 5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Marco del hilo: grosor [supuesto]" }
            isLength(definition.grosorMarco, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            annotation { "Name" : "Clavijas del hilo: altura [supuesto]" }
            isLength(definition.altoClavija, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            annotation { "Name" : "Clavijas del hilo: diametro [supuesto]" }
            isLength(definition.dClavija, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            annotation { "Name" : "Varillas de nailon: distancia al eje [supuesto]" }
            isLength(definition.rNylon, { (millimeter) : [0, 26.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Varilla de nailon 1: angulo [supuesto]" }
            isAngle(definition.angNylon1, { (degree) : [-360, 31, 360] } as AngleBoundSpec);
            annotation { "Name" : "Varilla de nailon 2: angulo [supuesto]" }
            isAngle(definition.angNylon2, { (degree) : [-360, 149, 360] } as AngleBoundSpec);
            annotation { "Name" : "Varilla de nailon 3: angulo [supuesto]" }
            isAngle(definition.angNylon3, { (degree) : [-360, 211, 360] } as AngleBoundSpec);
            annotation { "Name" : "Varilla de nailon 4: angulo [supuesto]" }
            isAngle(definition.angNylon4, { (degree) : [-360, 332, 360] } as AngleBoundSpec);
            annotation { "Name" : "Radio medio del anillo" }
            isLength(definition.rAnillo, { (millimeter) : [0, 22.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Diametro del tubo del anillo" }
            isLength(definition.dTuboAnillo, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            annotation { "Name" : "Salida de aire 1: angulo [supuesto]" }
            isAngle(definition.angSalida1, { (degree) : [-360, 0, 360] } as AngleBoundSpec);
            annotation { "Name" : "Salida de aire 2: angulo [supuesto]" }
            isAngle(definition.angSalida2, { (degree) : [-360, 58, 360] } as AngleBoundSpec);
            annotation { "Name" : "Salida de aire 3: angulo [supuesto]" }
            isAngle(definition.angSalida3, { (degree) : [-360, 122, 360] } as AngleBoundSpec);
            annotation { "Name" : "Salida de aire 4: angulo [supuesto]" }
            isAngle(definition.angSalida4, { (degree) : [-360, 180, 360] } as AngleBoundSpec);
            annotation { "Name" : "Salida de aire 5: angulo [supuesto]" }
            isAngle(definition.angSalida5, { (degree) : [-360, 238, 360] } as AngleBoundSpec);
            annotation { "Name" : "Salida de aire 6: angulo [supuesto]" }
            isAngle(definition.angSalida6, { (degree) : [-360, 304, 360] } as AngleBoundSpec);
            annotation { "Name" : "Salidas de aire: ancho" }
            isLength(definition.anchoSalida, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            annotation { "Name" : "Salidas de aire: alto" }
            isLength(definition.altoSalida, { (millimeter) : [0, 14, 200] } as LengthBoundSpec);
            annotation { "Name" : "Salidas de aire: altura" }
            isLength(definition.zSalida, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            annotation { "Name" : "Laberinto: margen a cada lado [supuesto]" }
            isLength(definition.margenDef, { (millimeter) : [0, 3.2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Rejilla: radio [supuesto]" }
            isLength(definition.rRej, { (millimeter) : [0, 25, 200] } as LengthBoundSpec);
            annotation { "Name" : "Rejilla: distancia entre ranuras [supuesto]" }
            isLength(definition.pasoRej, { (millimeter) : [0, 6.75, 200] } as LengthBoundSpec);
            annotation { "Name" : "Rejilla: ancho de las ranuras [supuesto]" }
            isLength(definition.ranRej, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            annotation { "Name" : "Rejilla: altura de los nervios [supuesto]" }
            isLength(definition.gNervio, { (millimeter) : [0, 2.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Laberinto: radio exterior [supuesto]" }
            isLength(definition.rDef, { (millimeter) : [0, 29.3, 200] } as LengthBoundSpec);
            annotation { "Name" : "Laberinto: grosor [supuesto]" }
            isLength(definition.gDef, { (millimeter) : [0, 1.2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Puntales del separador: grosor [supuesto]" }
            isLength(definition.gPuntal, { (millimeter) : [0, 1.7, 200] } as LengthBoundSpec);
            annotation { "Name" : "Puntales del separador: ancho [supuesto]" }
            isLength(definition.aPuntal, { (millimeter) : [0, 9, 200] } as LengthBoundSpec);
            annotation { "Name" : "Canal del cable del anillo: x [supuesto]" }
            isLength(definition.xW46, { (millimeter) : [-100, 3.6, 100] } as LengthBoundSpec);
            annotation { "Name" : "Canal del cable del anillo: diametro [PENDIENTE DE MEDIR]" }
            isLength(definition.dW46, { (millimeter) : [0, 1.6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Bajada del cable de alta tension: x [supuesto]" }
            isLength(definition.xHV, { (millimeter) : [-100, -23.2, 100] } as LengthBoundSpec);
            annotation { "Name" : "Bajada del cable de alta tension: diametro [PENDIENTE DE MEDIR]" }
            isLength(definition.dHV, { (millimeter) : [0, 4.6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Enchufe torneado del hilo: diametro [PENDIENTE DE MEDIR]" }
            isLength(definition.dEnchufe, { (millimeter) : [0, 1.8, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Caja de alta tension", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Caja: cara hacia la celda (x) [supuesto]" }
            isLength(definition.xBox1, { (millimeter) : [-100, 7.2, 100] } as LengthBoundSpec);
            annotation { "Name" : "Caja: semiancho exterior [supuesto]" }
            isLength(definition.yBox, { (millimeter) : [0, 13.8, 200] } as LengthBoundSpec);
            annotation { "Name" : "Hueco del generador: x menor [supuesto]" }
            isLength(definition.xCam0, { (millimeter) : [-100, -21.4, 100] } as LengthBoundSpec);
            annotation { "Name" : "Hueco del generador: x mayor [supuesto]" }
            isLength(definition.xCam1, { (millimeter) : [-100, 4.2, 100] } as LengthBoundSpec);
            annotation { "Name" : "Hueco del generador: semiancho [supuesto]" }
            isLength(definition.yCam, { (millimeter) : [0, 10.8, 200] } as LengthBoundSpec);
            annotation { "Name" : "Canal de R30 y R31: x mayor [supuesto]" }
            isLength(definition.xCanal1, { (millimeter) : [-100, -24.4, 100] } as LengthBoundSpec);
            annotation { "Name" : "Canal de R30 y R31: radio exterior [supuesto]" }
            isLength(definition.rCanal, { (millimeter) : [0, 28.4, 200] } as LengthBoundSpec);
            annotation { "Name" : "Techo del hueco de R33 a R35 [supuesto]" }
            isLength(definition.zComp1, { (millimeter) : [0, 47.6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Suelo del generador [supuesto]" }
            isLength(definition.zGen0, { (millimeter) : [0, 50.6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Techo del hueco del generador [supuesto]" }
            isLength(definition.zGen1, { (millimeter) : [0, 93.2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Borde de la caja [supuesto]" }
            isLength(definition.zBox1, { (millimeter) : [0, 94.7, 200] } as LengthBoundSpec);
            annotation { "Name" : "Cara de arriba de la tapa de la caja [supuesto]" }
            isLength(definition.zTapaCaja, { (millimeter) : [0, 96.2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Borde del canal de R30 y R31 [supuesto]" }
            isLength(definition.zChim, { (millimeter) : [0, 99, 200] } as LengthBoundSpec);
            annotation { "Name" : "Profundidad de la ranura del separador [supuesto]" }
            isLength(definition.ranura, { (millimeter) : [0, 1, 200] } as LengthBoundSpec);
            annotation { "Name" : "Generador: largo (solo referencia) [PENDIENTE DE MEDIR]" }
            isLength(definition.genL, { (millimeter) : [0, 42, 200] } as LengthBoundSpec);
            annotation { "Name" : "Generador: ancho (solo referencia) [PENDIENTE DE MEDIR]" }
            isLength(definition.genA, { (millimeter) : [0, 25, 200] } as LengthBoundSpec);
            annotation { "Name" : "Generador: fondo (solo referencia) [PENDIENTE DE MEDIR]" }
            isLength(definition.genF, { (millimeter) : [0, 21, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Celda y placas", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Celda: posicion x [supuesto]" }
            isLength(definition.cx, { (millimeter) : [0, 16.7, 200] } as LengthBoundSpec);
            annotation { "Name" : "Celda: radio con su funda [PENDIENTE DE MEDIR]" }
            isLength(definition.rCelda, { (millimeter) : [0, 9.2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Celda: holgura [supuesto]" }
            isLength(definition.hCelda, { (millimeter) : [0, 0.3, 200] } as LengthBoundSpec);
            annotation { "Name" : "Celda: pared de la cuna [supuesto]" }
            isLength(definition.pCuna, { (millimeter) : [0, 1.2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Celda: altura de abajo (solo referencia) [supuesto]" }
            isLength(definition.zCelda0, { (millimeter) : [0, 43.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Celda: altura de arriba [PENDIENTE DE MEDIR]" }
            isLength(definition.zCelda1, { (millimeter) : [0, 108.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Pared de U1 y BME280: x menor [supuesto]" }
            isLength(definition.xPlaca0, { (millimeter) : [-100, 26.2, 100] } as LengthBoundSpec);
            annotation { "Name" : "Pared de U1 y BME280: x mayor [supuesto]" }
            isLength(definition.xPlaca1, { (millimeter) : [-100, 27.2, 100] } as LengthBoundSpec);
            annotation { "Name" : "Placas: cara de las soldaduras (y) [supuesto]" }
            isLength(definition.yIn, { (millimeter) : [0, 16.65, 200] } as LengthBoundSpec);
            annotation { "Name" : "Placas: grosor [PENDIENTE DE MEDIR]" }
            isLength(definition.gPl, { (millimeter) : [0, 1, 200] } as LengthBoundSpec);
            annotation { "Name" : "Ranura de los carriles: cara de dentro (y) [supuesto]" }
            isLength(definition.yRan0, { (millimeter) : [0, 16.3, 200] } as LengthBoundSpec);
            annotation { "Name" : "Ranura de los carriles: cara de fuera (y) [supuesto]" }
            isLength(definition.yRan1, { (millimeter) : [0, 17.7, 200] } as LengthBoundSpec);
            annotation { "Name" : "Placas: ancho [supuesto]" }
            isLength(definition.wPl, { (millimeter) : [0, 50.8, 200] } as LengthBoundSpec);
            annotation { "Name" : "Placas: alto [supuesto]" }
            isLength(definition.altoPl, { (millimeter) : [0, 60.96, 200] } as LengthBoundSpec);
            annotation { "Name" : "Placas: borde de abajo [supuesto]" }
            isLength(definition.zPl0, { (millimeter) : [0, 43.1, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Modulos", "Collapsed By Default" : true }
        {
            annotation { "Name" : "GPS: posicion x [supuesto]" }
            isLength(definition.gpsX, { (millimeter) : [-100, -12.5, 100] } as LengthBoundSpec);
            annotation { "Name" : "GPS: largo" }
            isLength(definition.gpsL, { (millimeter) : [0, 22, 200] } as LengthBoundSpec);
            annotation { "Name" : "GPS: ancho" }
            isLength(definition.gpsW, { (millimeter) : [0, 20, 200] } as LengthBoundSpec);
            annotation { "Name" : "GPS: alto" }
            isLength(definition.gpsH, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
            annotation { "Name" : "microSD: posicion x [supuesto]" }
            isLength(definition.sdX, { (millimeter) : [-100, -9.57, 100] } as LengthBoundSpec);
            annotation { "Name" : "microSD: largo [PENDIENTE DE MEDIR]" }
            isLength(definition.sdL, { (millimeter) : [0, 22.86, 200] } as LengthBoundSpec);
            annotation { "Name" : "microSD: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.sdW, { (millimeter) : [0, 25.4, 200] } as LengthBoundSpec);
            annotation { "Name" : "microSD: altura [supuesto]" }
            isLength(definition.zSd, { (millimeter) : [0, 97.4, 200] } as LengthBoundSpec);
            annotation { "Name" : "BME280: altura [supuesto]" }
            isLength(definition.zBme, { (millimeter) : [0, 72, 200] } as LengthBoundSpec);
            annotation { "Name" : "BME280: largo [PENDIENTE DE MEDIR]" }
            isLength(definition.bmeL, { (millimeter) : [0, 15.4, 200] } as LengthBoundSpec);
            annotation { "Name" : "BME280: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.bmeW, { (millimeter) : [0, 11.6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Proteccion U1: altura [supuesto]" }
            isLength(definition.zU1, { (millimeter) : [0, 45.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Proteccion U1: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.u1W, { (millimeter) : [0, 8, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Agujeros de la tapa superior", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Interruptor S1: x [supuesto]" }
            isLength(definition.s1X, { (millimeter) : [-100, -12, 100] } as LengthBoundSpec);
            annotation { "Name" : "Interruptor S1: y [supuesto]" }
            isLength(definition.s1Y, { (millimeter) : [-100, -23.6, 100] } as LengthBoundSpec);
            annotation { "Name" : "Interruptor S2: x [supuesto]" }
            isLength(definition.s2X, { (millimeter) : [-100, -28.4, 100] } as LengthBoundSpec);
            annotation { "Name" : "Interruptor S2: y [supuesto]" }
            isLength(definition.s2Y, { (millimeter) : [-100, 0, 100] } as LengthBoundSpec);
            annotation { "Name" : "LED D2: x [supuesto]" }
            isLength(definition.d2X, { (millimeter) : [-100, 8.8, 100] } as LengthBoundSpec);
            annotation { "Name" : "LED D2: y [supuesto]" }
            isLength(definition.d2Y, { (millimeter) : [-100, -25, 100] } as LengthBoundSpec);
            annotation { "Name" : "LED D3: x [supuesto]" }
            isLength(definition.d3X, { (millimeter) : [-100, 15.4, 100] } as LengthBoundSpec);
            annotation { "Name" : "LED D3: y [supuesto]" }
            isLength(definition.d3Y, { (millimeter) : [-100, -21.4, 100] } as LengthBoundSpec);
            annotation { "Name" : "LED D10: x [supuesto]" }
            isLength(definition.d10X, { (millimeter) : [-100, -20.2, 100] } as LengthBoundSpec);
            annotation { "Name" : "LED D10: y [supuesto]" }
            isLength(definition.d10Y, { (millimeter) : [-100, 20.2, 100] } as LengthBoundSpec);
            annotation { "Name" : "Zumbador: x [supuesto]" }
            isLength(definition.bzX, { (millimeter) : [-100, 11.9, 100] } as LengthBoundSpec);
            annotation { "Name" : "Zumbador: y [supuesto]" }
            isLength(definition.bzY, { (millimeter) : [-100, 22.2, 100] } as LengthBoundSpec);
            annotation { "Name" : "Tapon J1: x [supuesto]" }
            isLength(definition.j1X, { (millimeter) : [-100, 22.5, 100] } as LengthBoundSpec);
            annotation { "Name" : "Tapon J1: y [supuesto]" }
            isLength(definition.j1Y, { (millimeter) : [-100, -17.6, 100] } as LengthBoundSpec);
            annotation { "Name" : "Antena: x [supuesto]" }
            isLength(definition.antX, { (millimeter) : [-100, 21.6, 100] } as LengthBoundSpec);
            annotation { "Name" : "Antena: y [supuesto]" }
            isLength(definition.antY, { (millimeter) : [-100, 19, 100] } as LengthBoundSpec);
            annotation { "Name" : "USB: x [supuesto]" }
            isLength(definition.usbX, { (millimeter) : [-100, -10.16, 100] } as LengthBoundSpec);
            annotation { "Name" : "USB: y [supuesto]" }
            isLength(definition.usbY, { (millimeter) : [-100, 21.6, 100] } as LengthBoundSpec);
            annotation { "Name" : "Interruptores: largo [PENDIENTE DE MEDIR]" }
            isLength(definition.swL, { (millimeter) : [0, 10, 200] } as LengthBoundSpec);
            annotation { "Name" : "Interruptores: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.swA, { (millimeter) : [0, 2.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "LED: radio" }
            isLength(definition.rLed, { (millimeter) : [0, 2.5, 200] } as LengthBoundSpec);
            annotation { "Name" : "Zumbador: radio" }
            isLength(definition.rBz, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Tapon J1: giro [supuesto]" }
            isAngle(definition.j1ang, { (degree) : [-360, 52, 360] } as AngleBoundSpec);
            annotation { "Name" : "Paso del USB: largo [PENDIENTE DE MEDIR]" }
            isLength(definition.usbL, { (millimeter) : [0, 12.6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Paso del USB: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.usbA, { (millimeter) : [0, 9, 200] } as LengthBoundSpec);
            annotation { "Name" : "Tornillo 1 de la tapita: angulo [supuesto]" }
            isAngle(definition.angTor1, { (degree) : [-360, 75, 360] } as AngleBoundSpec);
            annotation { "Name" : "Tornillo 2 de la tapita: angulo [supuesto]" }
            isAngle(definition.angTor2, { (degree) : [-360, -105, 360] } as AngleBoundSpec);
            annotation { "Name" : "Tornillos de la tapita: distancia al eje de la celda [supuesto]" }
            isLength(definition.rTor, { (millimeter) : [0, 14.2, 200] } as LengthBoundSpec);
            annotation { "Name" : "Tornillos de la tapita: diametro del agujero [supuesto]" }
            isLength(definition.dTor, { (millimeter) : [0, 3.4, 200] } as LengthBoundSpec);
        }
        // </INTERFAZ>
        annotation { "Name" : "Mostrar componentes de referencia y comprobar interferencias", "Default" : false }
        definition.mostrarReferencias is boolean;
        if (definition.mostrarReferencias)
        {
            annotation { "Name" : "Con los componentes de las placas", "Default" : true }
            definition.conComponentes is boolean;
            annotation { "Name" : "Con los agujeros de las PCB (mas lento)", "Default" : false }
            definition.conAgujeros is boolean;
        }
    }
    {
        var ver = { "referencias" : definition.mostrarReferencias, "componentes" : definition.conComponentes, "agujeros" : definition.conAgujeros };
        var informe = crearPiezas(context, id, aNumeros(definition), ver);
        reportFeatureInfo(context, id, informe);
    }, DEFECTOS);
