FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// ============================================================================
//  CanSatPiezasV4: PROPUESTA de piezas impresas del CanSat del equipo Newton_CanSat
//  («esqueleto y funda», con dos varillas de acero M3 de arriba a abajo).
//
//  *** ESTE ARCHIVO NO SE HA COMPILADO EN ONSHAPE. ***
//  Es una propuesta: no sustituye a cansat_piezas.fs hasta que Ricardo la apruebe.
//  Lo que se ha hecho: ejecutarlo en el ordenador con una imitación de Onshape
//  (render/v4/fs_v4.py) y ver que da las mismas piezas que el modelo comprobado.
//
//  Los cuerpos «REF ...» no se imprimen: placas, componentes, varillas, tuercas, celda, generador y módulos. Se ven con
//  «Mostrar componentes de referencia». No están las patillas, las soldaduras, los puentes, los cables finos,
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

const PASO = 2.54;      // separacion de los agujeros de la placa perforada
const AGUJERO = 1.0;    // diametro de esos agujeros [supuesto]

// Componentes de las placas perforadas, como cajas: [nombre, placa, [[u0, u1, v0, v1, h0, h1], ...]] en mm. Solo son referencias.
// u va a la derecha mirando la cara de los componentes, v sube desde el borde de arriba de la placa (negativo = hacia abajo)
// y h sale de la cara. La escribe render/v4/fs_v4.py a partir de posiciones-v4.csv: no la cambies aqui a mano.
const BLOQUES = [
    // <BLOQUES>
    ["C7", "A", [[-11.39, -6.39, -58.38, -53.38, 0.4, 11.45]]],
    ["C8", "A", [[-20.2, -17.9, -41.57, -37.17, 1.8, 5.6]]],
    ["C9", "A", [[-10.12, -5.12, -52.03, -47.03, 0.4, 11.45]]],
    ["C10", "A", [[-18.71, -14.31, -55.76, -53.46, 1.8, 5.6]]],
    ["C11", "A", [[-18.71, -14.31, -48.14, -45.84, 1.8, 5.6]]],
    ["C13", "A", [[3.85, 8.85, -58.38, -53.38, 0.4, 11.45]]],
    ["C14", "A", [[-3.47, 0.93, -58.3, -56, 1.8, 5.6]]],
    ["Q5", "A", [[-15.22, -11.67, -44.21, -39.61, 3, 7.6]]],
    ["R4", "A", [[13.26, 19.76, -58.39, -55.91, 0.11, 2.59]]],
    ["R7", "A", [[-7.59, -5.11, -43.15, -40.67, 0.7, 7.2]]],
    ["R8", "A", [[-10.13, -7.65, -45.69, -43.21, 0.7, 7.2]]],
    ["R9", "A", [[13.26, 19.76, -55.85, -53.37, 0.11, 2.59]]],
    ["R28", "A", [[-7.59, -5.11, -38.07, -35.59, 0.7, 7.2]]],
    ["R29", "A", [[-12.67, -10.19, -38.07, -35.59, 0.7, 7.2]]],
    ["U4", "A", [[-2.84, 23.16, -53.21, -5.21, 1.5, 3.1], [2.16, 18.16, -46.21, -28.71, 3.85, 6.2], [1.16, 19.16, -53.16, -27.71, 3.1, 3.9], [6.41, 13.91, -10.81, -4.71, 3.1, 5.8], [3.96, 8.96, -19.71, -14.71, 3.1, 4.1], [-0.54, 2.86, -10.21, -6.01, 3.1, 5], [12.16, 17.66, -19.01, -15.41, 3.1, 4.8], [17.46, 20.86, -10.21, -6.01, 3.1, 5]]],
    ["U5", "A", [[-23.04, -4.34, -33.47, -7.17, 1.5, 3.1], [-20.19, -4.69, -28.72, -11.92, 3.1, 3.9], [-18.99, -6.59, -27.32, -14.12, 3.85, 6]]],
    ["C1", "B", [[-9.5, -3.2, -31.09, -24.79, 0.4, 11.45]]],
    ["C2", "B", [[-2.42, -0.12, -23.79, -19.39, 1.8, 5.6]]],
    ["C3", "B", [[-9.5, -3.2, -38.71, -32.41, 0.4, 11.45]]],
    ["C4", "B", [[0.12, 2.42, -23.79, -19.39, 1.8, 5.6]]],
    ["C5", "B", [[-2.42, -0.12, -13.63, -9.23, 1.8, 5.6]]],
    ["C6", "B", [[-18.71, -14.31, -15.12, -12.82, 1.8, 5.6]]],
    ["C12", "B", [[-18.71, -14.31, -17.66, -15.36, 1.8, 5.6]]],
    ["C15", "B", [[4.47, 10.77, -32.36, -26.06, 0.4, 11.45]]],
    ["C16", "B", [[4.47, 10.77, -24.74, -18.44, 0.4, 11.45]]],
    ["C17", "B", [[17.9, 20.2, -41.57, -37.17, 1.8, 5.6]]],
    ["C18", "B", [[6.69, 11.09, -17.66, -15.36, 1.8, 5.6]]],
    ["C19", "B", [[-7.58, -2.58, -13.93, -8.93, 0.4, 11.45]]],
    ["C20", "B", [[17.9, 20.2, -49.19, -44.79, 1.8, 5.6]]],
    ["C21", "B", [[-2.42, -0.12, -39.63, -34.03, 1.8, 5.6]]],
    ["C22", "B", [[-20.2, -17.9, -11.09, -6.69, 1.8, 5.6]]],
    ["C23", "B", [[-17.66, -15.36, -23.79, -19.39, 1.8, 5.6]]],
    ["C24", "B", [[17.9, 20.2, -56.81, -52.41, 1.8, 5.6]]],
    ["D1", "B", [[12.58, 15.36, -17.9, -15.12, 0.7, 5.4]]],
    ["D4", "B", [[7.35, 10.43, -48.53, -45.45, 0.7, 7.1]]],
    ["D5", "B", [[0.28, 2.26, -12.42, -10.44, 0.7, 4.3]]],
    ["D6", "B", [[0.28, 2.26, -7.34, -5.36, 0.7, 4.3]]],
    ["D7", "B", [[-2.81, 0.27, -18.05, -14.97, 0.7, 7.1]]],
    ["D8", "B", [[-17.5, -15.52, -7.34, -5.36, 0.7, 4.3]]],
    ["D9", "B", [[-14.96, -12.98, -20.04, -18.06, 0.7, 4.3]]],
    ["F1", "B", [[-22.51, -10.51, -40.57, -28.57, 0.25, 3.25]]],
    ["F2", "B", [[7.39, 10.39, -58.56, -50.66, 1.4, 9.3]]],
    ["FB1", "B", [[12.12, 15.82, -56.46, -52.76, 0.7, 7.3]]],
    ["FB2", "B", [[-8.2, -4.5, -18.36, -14.66, 0.7, 7.3]]],
    ["Q1", "B", [[5.59, 12.19, -37.95, -35.68, 1.8, 8.9]]],
    ["Q2", "B", [[12.85, 15.12, -40.13, -33.53, 1.8, 8.9]]],
    ["Q3", "B", [[-8.65, -4.05, -23.89, -20.34, 3, 7.6]]],
    ["Q4", "B", [[12.72, 16.27, -49.29, -44.69, 3, 7.6]]],
    ["R1", "B", [[-2.51, -0.03, -7.59, -5.11, 0.7, 7.2]]],
    ["R2", "B", [[-10.13, -7.65, -10.13, -7.65, 0.7, 7.2]]],
    ["R3", "B", [[-7.59, -5.11, -7.59, -5.11, 0.7, 7.2]]],
    ["R5", "B", [[-12.67, -10.19, -17.75, -15.27, 0.7, 7.2]]],
    ["R6", "B", [[-15.21, -12.73, -7.59, -5.11, 0.7, 7.2]]],
    ["R10", "B", [[0.03, 2.51, -40.61, -38.13, 0.7, 7.2]]],
    ["R11", "B", [[-12.67, -10.19, -12.67, -10.19, 0.7, 7.2]]],
    ["R12", "B", [[-15.21, -12.73, -10.13, -7.65, 0.7, 7.2]]],
    ["R13", "B", [[7.65, 10.13, -43.15, -40.67, 0.7, 7.2]]],
    ["R14", "B", [[2.57, 5.05, -38.07, -35.59, 0.7, 7.2]]],
    ["R15", "B", [[2.57, 5.05, -7.59, -5.11, 0.7, 7.2]]],
    ["R16", "B", [[2.57, 5.05, -35.53, -33.05, 0.7, 7.2]]],
    ["R17", "B", [[20.35, 22.83, -45.16, -38.66, 0.11, 2.59]]],
    ["R18", "B", [[0.03, 2.51, -30.45, -27.97, 0.7, 7.2]]],
    ["R19", "B", [[12.73, 15.21, -43.15, -40.67, 0.7, 7.2]]],
    ["R20", "B", [[2.57, 5.05, -17.75, -15.27, 0.7, 7.2]]],
    ["R21", "B", [[2.57, 5.05, -12.67, -10.19, 0.7, 7.2]]],
    ["R22", "B", [[-2.51, -0.03, -32.99, -30.51, 0.7, 7.2]]],
    ["R23", "B", [[-12.67, -10.19, -25.37, -22.89, 0.7, 7.2]]],
    ["R24", "B", [[20.35, 22.83, -24.84, -18.34, 0.11, 2.59]]],
    ["R25", "B", [[-2.51, -0.03, -27.91, -25.43, 0.7, 7.2]]],
    ["R26", "B", [[-12.67, -10.19, -20.29, -17.81, 0.7, 7.2]]],
    ["R32", "B", [[-22.83, -20.35, -22.3, -15.8, 0.11, 2.59]]],
    ["U2", "B", [[7.42, 20.52, -15.02, -6.92, 1.5, 4.45]]],
    ["U3", "B", [[12, 20.1, -33.22, -20.12, 1.5, 4.45]]],
    ["U7", "B", [[-21.62, 6.38, -58.5, -42.05, 1.5, 4.1]]]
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
    "yIn" : 16.1 * millimeter,
    "gPl" : 1.5 * millimeter,
    "wPl" : 50.8 * millimeter,
    "altoPl" : 60.96 * millimeter,
    "zPl0" : 43.1 * millimeter,
    "gpsX" : -12.5 * millimeter,
    "gpsL" : 22 * millimeter,
    "gpsW" : 20 * millimeter,
    "gpsH" : 6 * millimeter,
    "sdX" : -8.3 * millimeter,
    "sdL" : 25.4 * millimeter,
    "sdW" : 22.8 * millimeter,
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
    "swA" : 4 * millimeter,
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

// Los cuerpos que existen ahora de una consulta (los consumidos por una operación desaparecen).
function capturaQ(context is Context, q is Query) returns Query
{
    return qUnion(evaluateQuery(context, q));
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

// Placa perforada en y0..y1 con todos sus agujeros. Van dibujados en un solo croquis y salen de una sola extrusion:
// cortar 480 cilindros uno a uno seria mucho mas lento.
function placaPerforada(context is Context, id is Id, ancho is number, z0 is number, z1 is number, y0 is number, y1 is number) returns Query
{
    var croquis = newSketchOnPlane(context, id + "s", { "sketchPlane" : plane(V(0, y0, 0), vector(0, 1, 0), vector(-1, 0, 0)) });
    skRectangle(croquis, "borde", { "firstCorner" : vector(-ancho / 2, z0) * millimeter, "secondCorner" : vector(ancho / 2, z1) * millimeter });
    var columnas = floor(ancho / PASO + 0.001);
    var filas = floor((z1 - z0) / PASO + 0.001);
    for (var c = 0; c < columnas; c += 1)
    {
        var u = (c - (columnas - 1) / 2) * PASO;
        for (var f = 0; f < filas; f += 1)
        {
            var v = z1 - (f + 0.5) * PASO;
            skCircle(croquis, "a" ~ toString(c) ~ "_" ~ toString(f), { "center" : vector(u, v) * millimeter, "radius" : AGUJERO / 2 * millimeter });
        }
    }
    skSolve(croquis);
    // de todas las regiones del croquis, la mayor es la placa; las demas son los agujeros
    opExtrude(context, id + "e", { "entities" : qLargest(qSketchRegion(id + "s")), "direction" : vector(0, 1, 0), "endBound" : BoundingType.BLIND, "endDepth" : (y1 - y0) * millimeter });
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
        caja(context, idp + ("s" ~ toString(s + 1)), -2.6, 2.6, s * (P.yIn + 0.1), s * (yOut + 1.2), zPl1 + 0.3, t0 + 0.1);     // topes de las placas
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
            caja(context, q + "a", sx * (e - 0.9), sx * 29.5, sy * (P.yIn - 2.9), sy * 20.6, P.zSep1, zt);
            base = captura(context, q);
            h = [];
            h = append(h, caja(context, q + "h1", 0, sx * (e + 0.25), sy * (P.yIn - 0.15), sy * (yOut + 0.15), P.zSep1 - 1, zt + 1));
            h = append(h, caja(context, q + "h2", 0, sx * (e - 0.45), 0, sy * P.yIn, P.zSep1 - 1, zt + 1));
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
        // las dos placas: B es una copia de A, para no dibujar los agujeros dos veces
        idp = id + "refpA";
        if (ver.agujeros)
            placaPerforada(context, idp, P.wPl, P.zPl0, zPl1, P.yIn, yOut);
        else
            caja(context, idp + "e", -P.wPl / 2, P.wPl / 2, P.yIn, yOut, P.zPl0, zPl1);
        refs = registrar(context, refs, "REF placa A", idp, false);
        idp = id + "refpB";
        opPattern(context, idp, { "entities" : captura(context, id + "refpA"), "transforms" : [transform(V(0, -P.yIn - yOut, 0))], "instanceNames" : ["b"] });
        refs = registrar(context, refs, "REF placa B", idp, false);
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
            annotation { "Name" : "Placas: cara interior (y) [supuesto]" }
            isLength(definition.yIn, { (millimeter) : [0, 16.1, 200] } as LengthBoundSpec);
            annotation { "Name" : "Placas: grosor [PENDIENTE DE MEDIR]" }
            isLength(definition.gPl, { (millimeter) : [0, 1.5, 200] } as LengthBoundSpec);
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
            isLength(definition.sdX, { (millimeter) : [-100, -8.3, 100] } as LengthBoundSpec);
            annotation { "Name" : "microSD: largo [PENDIENTE DE MEDIR]" }
            isLength(definition.sdL, { (millimeter) : [0, 25.4, 200] } as LengthBoundSpec);
            annotation { "Name" : "microSD: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.sdW, { (millimeter) : [0, 22.8, 200] } as LengthBoundSpec);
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
            isLength(definition.swA, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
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
            annotation { "Name" : "Con los 960 agujeros de las placas (mas lento)", "Default" : false }
            definition.conAgujeros is boolean;
        }
    }
    {
        var ver = { "referencias" : definition.mostrarReferencias, "componentes" : definition.conComponentes, "agujeros" : definition.conAgujeros };
        var informe = crearPiezas(context, id, aNumeros(definition), ver);
        reportFeatureInfo(context, id, informe);
    }, DEFECTOS);
