FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// ============================================================================
//  CanSatPiezas: piezas impresas en 3D del CanSat del equipo Newton_CanSat
//  (concurso CanSat Spain). Cada pieza sale como un cuerpo con su nombre y
//  material PLA. Todas las medidas son parámetros con valor por defecto.
//
//  Etiquetas de los parámetros:
//    (sin etiqueta)         medida de la especificación o de la guía de montaje
//    [supuesto]             valor razonable puesto por nosotros, sin medir
//    [PENDIENTE DE MEDIR]   medida real que falta; hay que cambiarla al medir
//
//  Ejes: z va de abajo (cara inferior del cuerpo, z = 0) hacia arriba; la
//  placa A está en y > 0 y la placa B en y < 0; la celda va en x > 0 y la
//  caja de alta tensión en x < 0 (planta propuesta en docs/img/planta.png).
//
//  Uso: Part Studio nueva -> Insertar operación personalizada -> «CanSatPiezas».
//  Con «Mostrar componentes de referencia» se crean cuerpos «REF ...» que no
//  se imprimen y se comprueban las interferencias (informe en la operación).
// ============================================================================

// Cada parametro lleva su propio intervalo [minimo, por defecto, maximo]. La interfaz de Onshape toma
// el valor por defecto de ese intervalo (o de "Default" en los booleanos), no del mapa DEFECTOS, que solo
// rellena parametros que falten en operaciones antiguas. Los dos tienen que coincidir.

// Un color por pieza impresa, en el orden en que se crean (rojo, verde, azul de 0 a 1).
const COLORES = [[0.85, 0.85, 0.85], [0.9, 0.2, 0.2], [0.95, 0.55, 0.1], [0.95, 0.85, 0.2], [0.55, 0.8, 0.2], [0.1, 0.6, 0.3], [0.1, 0.7, 0.7],
[0.2, 0.5, 0.95], [0.15, 0.2, 0.6], [0.55, 0.3, 0.85], [0.9, 0.4, 0.75], [0.55, 0.35, 0.2], [0.6, 0.75, 0.95], [0.4, 0.4, 0.1]];
const DEFECTOS = {
    "diamExt" : 66 * millimeter,
    "diamInt" : 63.6 * millimeter,
    "altoTotal" : 113 * millimeter,
    "altoConducto" : 40 * millimeter,
    "grosorTapaSup" : 2 * millimeter,
    "grosorTapaInf" : 2 * millimeter,
    "grosorSeparador" : 3 * millimeter,
    "holguraDeslizante" : 0.2 * millimeter,
    "holguraAlojamiento" : 0.3 * millimeter,
    "diamTornillo" : 3.2 * millimeter,
    "anchoResalteApoyo" : 1.5 * millimeter,
    "altoResalteApoyo" : 2 * millimeter,
    "grosorBordeTapa" : 2 * millimeter,
    "altoBordeTapaSup" : 6 * millimeter,
    "altoBordeTapaInf" : 5 * millimeter,
    "anchoPestana" : 14 * millimeter,
    "angTornillo1" : 0 * degree,
    "angTornillo2" : 180 * degree,
    "angTornillo3" : 270 * degree,
    "diamAnillo" : 45 * millimeter,
    "diamTuboAnillo" : 4 * millimeter,
    "separacionHiloAnillo" : 12 * millimeter,
    "espacioLibreSobreHilo" : 20 * millimeter,
    "ladoHexagono" : 21 * millimeter,
    "anchoMarcoHilo" : 5 * millimeter,
    "grosorMarcoHilo" : 3 * millimeter,
    "diamClavijaHilo" : 3 * millimeter,
    "altoClavijaHilo" : 4 * millimeter,
    "diamVarilla" : 3 * millimeter,
    "angVarilla0" : 0 * degree,
    "radioVarillas" : 26.5 * millimeter,
    "anchoOrejeta" : 8 * millimeter,
    "radioExtOrejeta" : 29.5 * millimeter,
    "largoVarilla" : 26 * millimeter,
    "diamBosVarilla" : 7 * millimeter,
    "altoBosVarilla" : 4 * millimeter,
    "diamPosteAnillo" : 6 * millimeter,
    "radioBaseAnilloInt" : 18 * millimeter,
    "radioBaseAnilloExt" : 22 * millimeter,
    "grosorBaseAnillo" : 1.2 * millimeter,
    "pasoRejilla" : 8 * millimeter,
    "aberturaRejilla" : 0.5,
    "radioRejilla" : 28.6 * millimeter,
    "nSalidas" : 6,
    "angSalida0" : 30 * degree,
    "anchoSalida" : 12 * millimeter,
    "altoSalida" : 14 * millimeter,
    "zSalida" : 12 * millimeter,
    "margenDeflector" : 4 * millimeter,
    "grosorDeflector" : 1.2 * millimeter,
    "huecoDeflector" : 2 * millimeter,
    "altoAnilloLaberinto" : 3 * millimeter,
    "anchoPlaca" : 57 * millimeter,
    "altoPlaca" : 67 * millimeter,
    "grosorPlaca" : 1.6 * millimeter,
    "separacionPlacas" : 30 * millimeter,
    "altoGuiaPlaca" : 6 * millimeter,
    "grosorGuiaPlaca" : 1.6 * millimeter,
    "guiaDerX0" : 4 * millimeter,
    "guiaDerX1" : 24 * millimeter,
    "guiaIzqX0" : -25 * millimeter,
    "guiaIzqX1" : -4 * millimeter,
    "celdaD" : 18 * millimeter,
    "celdaAlto" : 65 * millimeter,
    "celdaX" : 14.3 * millimeter,
    "celdaY" : 0 * millimeter,
    "paredSoporte" : 1.2 * millimeter,
    "sueloCelda" : 1.5 * millimeter,
    "altoParedCelda" : 40 * millimeter,
    "anchoHuecoCelda" : 12 * millimeter,
    "diamAgujeroContacto" : 6 * millimeter,
    "genLargo" : 42 * millimeter,
    "genAncho" : 25 * millimeter,
    "genAlto" : 21 * millimeter,
    "paredAT" : 3 * millimeter,
    "cajaX" : -12.5 * millimeter,
    "cajaY" : 0 * millimeter,
    "extraCajaAlto" : 0 * millimeter,
    "pasoCableAT" : 6 * millimeter,
    "pasoCableAnillo" : 5 * millimeter,
    "pasoAnilloX" : 0 * millimeter,
    "pasoAnilloY" : -24 * millimeter,
    "anchoSalidaCablesCaja" : 6 * millimeter,
    "altoSalidaCablesCaja" : 4 * millimeter,
    "grosorTapaCaja" : 3 * millimeter,
    "enchufeTapaCaja" : 1.5 * millimeter,
    "gpsL" : 22 * millimeter,
    "gpsW" : 20 * millimeter,
    "gpsH" : 6 * millimeter,
    "gpsX" : -15 * millimeter,
    "gpsY" : 0 * millimeter,
    "labioGPS" : 1.5 * millimeter,
    "bmeL" : 15 * millimeter,
    "bmeW" : 11 * millimeter,
    "bmeH" : 3 * millimeter,
    "bmeX" : 28.3 * millimeter,
    "bmeZ" : 43 * millimeter,
    "bmeAngulo" : 0 * degree,
    "bmeAireDiam" : 3 * millimeter,
    "bmePasoAire" : 5 * millimeter,
    "sueloSoporte" : 1 * millimeter,
    "apilarU1SobreBME" : true,
    "u1L" : 22 * millimeter,
    "u1W" : 8 * millimeter,
    "u1H" : 3 * millimeter,
    "u1X" : 28.3 * millimeter,
    "u1Z" : 60 * millimeter,
    "sdL" : 25 * millimeter,
    "sdW" : 18 * millimeter,
    "sdH" : 4 * millimeter,
    "sdX" : -12.5 * millimeter,
    "sdY" : 0 * millimeter,
    "sdSuelo" : 1 * millimeter,
    "sdVentanaAncho" : 16 * millimeter,
    "sdVentanaAlto" : 8 * millimeter,
    "sdAngulo" : 180 * degree,
    "usbAncho" : 12 * millimeter,
    "usbAlto" : 7 * millimeter,
    "usbZ" : 77 * millimeter,
    "usbAngulo" : 30 * degree,
    "j1Ancho" : 12 * millimeter,
    "j1Alto" : 8 * millimeter,
    "j1Z" : 100 * millimeter,
    "j1Angulo" : -30 * degree,
    "buzD" : 12 * millimeter,
    "buzAlto" : 9.5 * millimeter,
    "buzX" : 0 * millimeter,
    "buzY" : 23.8 * millimeter,
    "buzAltoSoporte" : 5 * millimeter,
    "buzSonido" : 3 * millimeter,
    "s1X" : -13 * millimeter,
    "s1Y" : -21 * millimeter,
    "s2X" : -3 * millimeter,
    "s2Y" : -21 * millimeter,
    "swAncho" : 9 * millimeter,
    "swAlto" : 4 * millimeter,
    "ledD" : 5 * millimeter,
    "ledX0" : 4 * millimeter,
    "ledPaso" : 7 * millimeter,
    "ledY" : -20 * millimeter,
    "antenaX" : -12 * millimeter,
    "antenaY" : 22 * millimeter,
    "antenaDiam" : 3 * millimeter,
    "cuerdaX" : 12 * millimeter,
    "cuerdaY" : 22 * millimeter,
    "cuerdaDiam" : 4 * millimeter,
    "ojalAncho" : 16 * millimeter,
    "ojalFondo" : 8 * millimeter,
    "ojalAlto" : 10 * millimeter,
    "ojalDiam" : 5.5 * millimeter,
    "bosContactoCelda" : 10 * millimeter,
    "mostrarReferencias" : false
};

// Pasa los parámetros de Onshape (con unidades) a números en mm y grados.
function aNumeros(d is map) returns map
{
    return {
        "diamExt" : d.diamExt / millimeter,
        "diamInt" : d.diamInt / millimeter,
        "altoTotal" : d.altoTotal / millimeter,
        "altoConducto" : d.altoConducto / millimeter,
        "grosorTapaSup" : d.grosorTapaSup / millimeter,
        "grosorTapaInf" : d.grosorTapaInf / millimeter,
        "grosorSeparador" : d.grosorSeparador / millimeter,
        "holguraDeslizante" : d.holguraDeslizante / millimeter,
        "holguraAlojamiento" : d.holguraAlojamiento / millimeter,
        "diamTornillo" : d.diamTornillo / millimeter,
        "anchoResalteApoyo" : d.anchoResalteApoyo / millimeter,
        "altoResalteApoyo" : d.altoResalteApoyo / millimeter,
        "grosorBordeTapa" : d.grosorBordeTapa / millimeter,
        "altoBordeTapaSup" : d.altoBordeTapaSup / millimeter,
        "altoBordeTapaInf" : d.altoBordeTapaInf / millimeter,
        "anchoPestana" : d.anchoPestana / millimeter,
        "angTornillo1" : d.angTornillo1 / degree,
        "angTornillo2" : d.angTornillo2 / degree,
        "angTornillo3" : d.angTornillo3 / degree,
        "diamAnillo" : d.diamAnillo / millimeter,
        "diamTuboAnillo" : d.diamTuboAnillo / millimeter,
        "separacionHiloAnillo" : d.separacionHiloAnillo / millimeter,
        "espacioLibreSobreHilo" : d.espacioLibreSobreHilo / millimeter,
        "ladoHexagono" : d.ladoHexagono / millimeter,
        "anchoMarcoHilo" : d.anchoMarcoHilo / millimeter,
        "grosorMarcoHilo" : d.grosorMarcoHilo / millimeter,
        "diamClavijaHilo" : d.diamClavijaHilo / millimeter,
        "altoClavijaHilo" : d.altoClavijaHilo / millimeter,
        "diamVarilla" : d.diamVarilla / millimeter,
        "angVarilla0" : d.angVarilla0 / degree,
        "radioVarillas" : d.radioVarillas / millimeter,
        "anchoOrejeta" : d.anchoOrejeta / millimeter,
        "radioExtOrejeta" : d.radioExtOrejeta / millimeter,
        "largoVarilla" : d.largoVarilla / millimeter,
        "diamBosVarilla" : d.diamBosVarilla / millimeter,
        "altoBosVarilla" : d.altoBosVarilla / millimeter,
        "diamPosteAnillo" : d.diamPosteAnillo / millimeter,
        "radioBaseAnilloInt" : d.radioBaseAnilloInt / millimeter,
        "radioBaseAnilloExt" : d.radioBaseAnilloExt / millimeter,
        "grosorBaseAnillo" : d.grosorBaseAnillo / millimeter,
        "pasoRejilla" : d.pasoRejilla / millimeter,
        "aberturaRejilla" : d.aberturaRejilla,
        "radioRejilla" : d.radioRejilla / millimeter,
        "nSalidas" : d.nSalidas,
        "angSalida0" : d.angSalida0 / degree,
        "anchoSalida" : d.anchoSalida / millimeter,
        "altoSalida" : d.altoSalida / millimeter,
        "zSalida" : d.zSalida / millimeter,
        "margenDeflector" : d.margenDeflector / millimeter,
        "grosorDeflector" : d.grosorDeflector / millimeter,
        "huecoDeflector" : d.huecoDeflector / millimeter,
        "altoAnilloLaberinto" : d.altoAnilloLaberinto / millimeter,
        "anchoPlaca" : d.anchoPlaca / millimeter,
        "altoPlaca" : d.altoPlaca / millimeter,
        "grosorPlaca" : d.grosorPlaca / millimeter,
        "separacionPlacas" : d.separacionPlacas / millimeter,
        "altoGuiaPlaca" : d.altoGuiaPlaca / millimeter,
        "grosorGuiaPlaca" : d.grosorGuiaPlaca / millimeter,
        "guiaDerX0" : d.guiaDerX0 / millimeter,
        "guiaDerX1" : d.guiaDerX1 / millimeter,
        "guiaIzqX0" : d.guiaIzqX0 / millimeter,
        "guiaIzqX1" : d.guiaIzqX1 / millimeter,
        "celdaD" : d.celdaD / millimeter,
        "celdaAlto" : d.celdaAlto / millimeter,
        "celdaX" : d.celdaX / millimeter,
        "celdaY" : d.celdaY / millimeter,
        "paredSoporte" : d.paredSoporte / millimeter,
        "sueloCelda" : d.sueloCelda / millimeter,
        "altoParedCelda" : d.altoParedCelda / millimeter,
        "anchoHuecoCelda" : d.anchoHuecoCelda / millimeter,
        "diamAgujeroContacto" : d.diamAgujeroContacto / millimeter,
        "genLargo" : d.genLargo / millimeter,
        "genAncho" : d.genAncho / millimeter,
        "genAlto" : d.genAlto / millimeter,
        "paredAT" : d.paredAT / millimeter,
        "cajaX" : d.cajaX / millimeter,
        "cajaY" : d.cajaY / millimeter,
        "extraCajaAlto" : d.extraCajaAlto / millimeter,
        "pasoCableAT" : d.pasoCableAT / millimeter,
        "pasoCableAnillo" : d.pasoCableAnillo / millimeter,
        "pasoAnilloX" : d.pasoAnilloX / millimeter,
        "pasoAnilloY" : d.pasoAnilloY / millimeter,
        "anchoSalidaCablesCaja" : d.anchoSalidaCablesCaja / millimeter,
        "altoSalidaCablesCaja" : d.altoSalidaCablesCaja / millimeter,
        "grosorTapaCaja" : d.grosorTapaCaja / millimeter,
        "enchufeTapaCaja" : d.enchufeTapaCaja / millimeter,
        "gpsL" : d.gpsL / millimeter,
        "gpsW" : d.gpsW / millimeter,
        "gpsH" : d.gpsH / millimeter,
        "gpsX" : d.gpsX / millimeter,
        "gpsY" : d.gpsY / millimeter,
        "labioGPS" : d.labioGPS / millimeter,
        "bmeL" : d.bmeL / millimeter,
        "bmeW" : d.bmeW / millimeter,
        "bmeH" : d.bmeH / millimeter,
        "bmeX" : d.bmeX / millimeter,
        "bmeZ" : d.bmeZ / millimeter,
        "bmeAngulo" : d.bmeAngulo / degree,
        "bmeAireDiam" : d.bmeAireDiam / millimeter,
        "bmePasoAire" : d.bmePasoAire / millimeter,
        "sueloSoporte" : d.sueloSoporte / millimeter,
        "apilarU1SobreBME" : d.apilarU1SobreBME,
        "u1L" : d.u1L / millimeter,
        "u1W" : d.u1W / millimeter,
        "u1H" : d.u1H / millimeter,
        "u1X" : d.u1X / millimeter,
        "u1Z" : d.u1Z / millimeter,
        "sdL" : d.sdL / millimeter,
        "sdW" : d.sdW / millimeter,
        "sdH" : d.sdH / millimeter,
        "sdX" : d.sdX / millimeter,
        "sdY" : d.sdY / millimeter,
        "sdSuelo" : d.sdSuelo / millimeter,
        "sdVentanaAncho" : d.sdVentanaAncho / millimeter,
        "sdVentanaAlto" : d.sdVentanaAlto / millimeter,
        "sdAngulo" : d.sdAngulo / degree,
        "usbAncho" : d.usbAncho / millimeter,
        "usbAlto" : d.usbAlto / millimeter,
        "usbZ" : d.usbZ / millimeter,
        "usbAngulo" : d.usbAngulo / degree,
        "j1Ancho" : d.j1Ancho / millimeter,
        "j1Alto" : d.j1Alto / millimeter,
        "j1Z" : d.j1Z / millimeter,
        "j1Angulo" : d.j1Angulo / degree,
        "buzD" : d.buzD / millimeter,
        "buzAlto" : d.buzAlto / millimeter,
        "buzX" : d.buzX / millimeter,
        "buzY" : d.buzY / millimeter,
        "buzAltoSoporte" : d.buzAltoSoporte / millimeter,
        "buzSonido" : d.buzSonido / millimeter,
        "s1X" : d.s1X / millimeter,
        "s1Y" : d.s1Y / millimeter,
        "s2X" : d.s2X / millimeter,
        "s2Y" : d.s2Y / millimeter,
        "swAncho" : d.swAncho / millimeter,
        "swAlto" : d.swAlto / millimeter,
        "ledD" : d.ledD / millimeter,
        "ledX0" : d.ledX0 / millimeter,
        "ledPaso" : d.ledPaso / millimeter,
        "ledY" : d.ledY / millimeter,
        "antenaX" : d.antenaX / millimeter,
        "antenaY" : d.antenaY / millimeter,
        "antenaDiam" : d.antenaDiam / millimeter,
        "cuerdaX" : d.cuerdaX / millimeter,
        "cuerdaY" : d.cuerdaY / millimeter,
        "cuerdaDiam" : d.cuerdaDiam / millimeter,
        "ojalAncho" : d.ojalAncho / millimeter,
        "ojalFondo" : d.ojalFondo / millimeter,
        "ojalAlto" : d.ojalAlto / millimeter,
        "ojalDiam" : d.ojalDiam / millimeter,
        "bosContactoCelda" : d.bosContactoCelda / millimeter,
        "mostrarReferencias" : d.mostrarReferencias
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

// Cuna de pie para un módulo pequeño (BME280, U1): suelo, pared interior y dos labios laterales.
function cuna(context is Context, id is Id, xc is number, z0 is number, grosor is number, ancho is number, largo is number, suelo is number, pared is number, holgura is number, rInt is number)
{
    var yi = ancho / 2 + holgura;
    var yo = yi + pared;
    var xi = xc - grosor / 2 - holgura - pared;
    var xo = sqrt(rInt * rInt - yo * yo) - 0.1;
    var alto = suelo + largo;
    caja(context, id + "a", xi, xo, -yo, yo, z0, z0 + suelo);
    caja(context, id + "b", xi, xi + pared, -yo, yo, z0, z0 + alto);
    caja(context, id + "c", xi, xo, yi, yo, z0, z0 + alto);
    caja(context, id + "d", xi, xo, -yo, -yi, z0, z0 + alto);
    unirTodo(context, id + "u", id);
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

    // Interferencias: cada pieza contra las siguientes y contra las referencias.
    var nInt = 0;
    for (var i = 0; i < size(piezas); i += 1)
    {
        var objetivos = [];
        for (var j = i + 1; j < size(piezas); j += 1)
            objetivos = append(objetivos, piezas[j].q);
        for (var r in refs)
            objetivos = append(objetivos, r.q);
        if (size(objetivos) == 0)
            continue;
        var cols = evCollision(context, { "tools" : piezas[i].q, "targets" : qUnion(objetivos) });
        for (var c in cols)
        {
            if (c["type"] == ClashType.INTERFERE || c["type"] == ClashType.TOOL_IN_TARGET || c["type"] == ClashType.TARGET_IN_TOOL)
            {
                var nt = piezas[i].nombre;
                var ng = nombreDe(context, concatenateArrays([piezas, refs]), c.targetBody);
                t = t ~ "INTERFERENCIA: " ~ nt ~ " <-> " ~ ng ~ " | " ~ toString(c["type"]) ~ "\n";
                nInt += 1;
            }
        }
    }
    t = t ~ "INTERFERENCIAS: " ~ toString(nInt) ~ " (con " ~ toString(size(refs)) ~ " referencias)\n";
    for (var a in avisos)
        t = t ~ "AVISO: " ~ a ~ "\n";
    return t;
}

// ============================================================================
//  Construcción de todas las piezas.
// ============================================================================

function crearPiezas(context is Context, id is Id, P is map) returns string
{
    // ---- Medidas derivadas (mm). El eje z va de abajo (0) a arriba. ----
    var Re = P.diamExt / 2;
    var Ri = P.diamInt / 2;
    var H = P.altoTotal;
    var gh = P.holguraAlojamiento;
    var gd = P.holguraDeslizante;
    var pd = P.paredSoporte;
    var rIns = Ri - gd;                            // radio de las piezas que entran en el cuerpo
    var zSep0 = P.altoConducto;                    // cara inferior del separador
    var zSep1 = zSep0 + P.grosorSeparador;         // cara superior del separador
    var zTapa0 = H - P.grosorTapaSup;              // cara inferior de la tapa superior
    var gTI = P.grosorTapaInf;
    var zRim = gTI + P.altoBordeTapaInf;           // parte alta del aro de la tapa inferior
    var zHilo = zSep0 - P.espacioLibreSobreHilo;   // altura del hilo
    var zAnillo = zHilo - P.separacionHiloAnillo;  // altura del centro del tubo del anillo
    var rAnillo = P.diamAnillo / 2;
    var angT = [P.angTornillo1, P.angTornillo2, P.angTornillo3];
    var ix = P.genAncho + 2 * gh;
    var iy = P.genAlto + 2 * gh;
    var iz = P.genLargo + 2 * gh + P.extraCajaAlto + P.enchufeTapaCaja;   // incluye el hueco del encaje de la tapa
    var ox = ix + 2 * P.paredAT;
    var oy = iy + 2 * P.paredAT;
    var zInt0 = zSep1 + P.paredAT;                 // suelo interior de la caja de alta tensión
    var zInt1 = zInt0 + iz;                        // borde superior de la caja
    var zLid = zInt1 + P.grosorTapaCaja;           // cara superior de la tapa de la caja
    var zCeldaTop = zSep1 + P.sueloCelda + P.celdaAlto;
    var yPl = P.separacionPlacas / 2;
    var ranuraPlaca = P.grosorPlaca + 2 * gd;
    var piezas = [];
    var refs = [];
    var avisos = [];

    if (P.separacionHiloAnillo < 8 || P.separacionHiloAnillo > 14)
        avisos = append(avisos, "La separación hilo-anillo debe estar entre 8 y 14 mm para mantener 20 mm libres sobre el hilo");
    if (zAnillo - P.diamTuboAnillo / 2 < gTI)
        avisos = append(avisos, "El anillo queda por debajo de la tapa inferior");
    var anchoUtil = 2 * sqrt(Ri * Ri - (yPl + P.grosorPlaca / 2) * (yPl + P.grosorPlaca / 2));
    avisos = append(avisos, "Ancho de cuerda disponible a la altura de la cara exterior de una placa = " ~ n2(anchoUtil) ~ " mm; la placa mide " ~ n2(P.anchoPlaca) ~ " mm"
        ~ (anchoUtil < P.anchoPlaca ? " (NO CABE: recortar la placa o acercar las placas)" : " (cabe)"));
    avisos = append(avisos, "Espacio sobre el separador hasta la tapa = " ~ n2(zTapa0 - zSep1) ~ " mm; placa = " ~ n2(P.altoPlaca) ~ " mm; margen " ~ n2(zTapa0 - zSep1 - P.altoPlaca) ~ " mm");
    avisos = append(avisos, "Margen sobre la celda para los contactos = " ~ n2(zTapa0 - zCeldaTop) ~ " mm (altura de la celda " ~ n2(P.celdaAlto) ~ " mm)");
    avisos = append(avisos, "Espacio libre sobre el hilo = " ~ n2(P.espacioLibreSobreHilo) ~ " mm; hilo a z = " ~ n2(zHilo) ~ "; anillo a z = " ~ n2(zAnillo));
    avisos = append(avisos, "Altura del cuerpo + tapas = " ~ n2(H) ~ " mm (límite 115); el ojal del enganche llega a z = " ~ n2(H + P.ojalAlto) ~ " mm (R1 permite 45 mm más por arriba)");

    var idp = id;
    var base = qNothing();
    var h = [];
    var zU1 = P.apilarU1SobreBME ? (P.bmeZ + P.sueloSoporte + P.bmeL) : P.u1Z;

    // ======================= 1. Cuerpo =======================
    idp = id + "cuerpo";
    anillo(context, idp + "a", 0, 0, Re, Ri, 0, H);
    anillo(context, idp + "b", 0, 0, Ri + 0.5, Ri - P.anchoResalteApoyo, zSep0 - P.altoResalteApoyo, zSep0);
    unirTodo(context, idp + "c", idp);
    base = captura(context, idp);
    h = [];
    var n = 0;
    var zT = [gTI + P.altoBordeTapaInf / 2, zSep0 + P.grosorSeparador / 2, zTapa0 - P.altoBordeTapaSup / 2];
    for (var a in angT)
    {
        for (var z in zT)
        {
            h = append(h, orificioRadial(context, idp + ("t" ~ toString(n)), a, Ri - 0.5, Re + 0.5, z, P.diamTornillo / 2, 0));
            n += 1;
        }
    }
    h = append(h, ventanaRadial(context, idp + "wu", P.usbAngulo, Ri - 1, Re + 1, P.usbAncho, P.usbZ - P.usbAlto / 2, P.usbZ + P.usbAlto / 2));
    h = append(h, ventanaRadial(context, idp + "wj", P.j1Angulo, Ri - 1, Re + 1, P.j1Ancho, P.j1Z - P.j1Alto / 2, P.j1Z + P.j1Alto / 2));
    var zSdVent = zLid + P.sdSuelo + P.sdH / 2;
    h = append(h, ventanaRadial(context, idp + "ws", P.sdAngulo, Ri - 1, Re + 1, P.sdVentanaAncho, zSdVent - P.sdVentanaAlto / 2, zSdVent + P.sdVentanaAlto / 2));
    var zBme = P.bmeZ + P.sueloSoporte + P.bmeL / 2;
    for (var fi = 0; fi < 3; fi += 1)
    {
        for (var co = 0; co < 2; co += 1)
            h = append(h, orificioRadial(context, idp + ("b" ~ toString(fi) ~ toString(co)), P.bmeAngulo, Ri - 0.5, Re + 0.5, zBme + (fi - 1) * P.bmePasoAire, P.bmeAireDiam / 2, (co - 0.5) * P.bmePasoAire));
    }
    for (var k = 0; k < P.nSalidas; k += 1)
        h = append(h, ventanaRadial(context, idp + ("x" ~ toString(k)), P.angSalida0 + 360 * k / P.nSalidas, Ri - 1, Re + 1, P.anchoSalida, P.zSalida, P.zSalida + P.altoSalida));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Cuerpo", idp, true);

    // ======================= 2. Tapa superior (S1, S2, LED, enganche, antena, cuerda, zumbador) =======================
    idp = id + "tapasup";
    cilZ(context, idp + "a", 0, 0, rIns, zTapa0, H);
    anillo(context, idp + "b", 0, 0, rIns, rIns - P.grosorBordeTapa, zTapa0 - P.altoBordeTapaSup, zTapa0 + 0.5);
    var lam = [];
    for (var k = 0; k < 3; k += 1)
        lam = append(lam, caja(context, idp + ("s" ~ toString(k)), -8, rIns + 2, -P.anchoPestana / 2, P.anchoPestana / 2, zTapa0 - P.altoBordeTapaSup - 1, zTapa0 + 1));
    for (var k = 0; k < 3; k += 1)
        girarZ(context, idp + ("r" ~ toString(k)), lam[k], angT[k], 0, 0);
    unir(context, idp + "su", qUnion(lam));
    intersecar(context, idp + "i", qUnion([captura(context, idp + "b"), capturaQ(context, qUnion(lam))]));
    caja(context, idp + "o", -P.ojalAncho / 2, P.ojalAncho / 2, -P.ojalFondo / 2, P.ojalFondo / 2, H - 0.5, H + P.ojalAlto);
    if (zCeldaTop < zTapa0)
        cilZ(context, idp + "c", P.celdaX, P.celdaY, P.bosContactoCelda / 2, zCeldaTop, zTapa0 + 0.5);
    anillo(context, idp + "d", P.buzX, P.buzY, P.buzD / 2 + gh + pd, P.buzD / 2 + gh, zTapa0 - P.buzAltoSoporte, zTapa0 + 0.5);
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    h = append(h, caja(context, idp + "h1", P.s1X - P.swAncho / 2 - gd, P.s1X + P.swAncho / 2 + gd, P.s1Y - P.swAlto / 2 - gd, P.s1Y + P.swAlto / 2 + gd, zTapa0 - 1, H + 1));
    h = append(h, caja(context, idp + "h2", P.s2X - P.swAncho / 2 - gd, P.s2X + P.swAncho / 2 + gd, P.s2Y - P.swAlto / 2 - gd, P.s2Y + P.swAlto / 2 + gd, zTapa0 - 1, H + 1));
    for (var k = 0; k < 3; k += 1)
        h = append(h, cilZ(context, idp + ("l" ~ toString(k)), P.ledX0 + k * P.ledPaso, P.ledY, P.ledD / 2 + gd, zTapa0 - 1, H + 1));
    h = append(h, cilZ(context, idp + "an", P.antenaX, P.antenaY, P.antenaDiam / 2 + gd, zTapa0 - 1, H + 1));
    h = append(h, cilZ(context, idp + "cu", P.cuerdaX, P.cuerdaY, P.cuerdaDiam / 2 + gd, zTapa0 - 1, H + 1));
    h = append(h, cilZ(context, idp + "so", P.buzX, P.buzY, P.buzSonido / 2, zTapa0 - 1, H + 1));
    h = append(h, cilEje(context, idp + "oj", 0, -P.ojalFondo / 2 - 1, H + P.ojalAlto * 0.55, 0, P.ojalFondo / 2 + 1, H + P.ojalAlto * 0.55, P.ojalDiam / 2));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Tapa superior", idp, true);

    // ======================= 3. Tapa inferior con rejilla =======================
    idp = id + "tapainf";
    cilZ(context, idp + "a", 0, 0, rIns, 0, gTI);
    anillo(context, idp + "b", 0, 0, rIns, rIns - P.grosorBordeTapa, gTI - 0.5, zRim);
    for (var k = 0; k < 3; k += 1)
    {
        var av = (P.angVarilla0 + 120 * k) * degree;
        cilZ(context, idp + ("c" ~ toString(k)), P.radioVarillas * cos(av), P.radioVarillas * sin(av), P.diamBosVarilla / 2, gTI - 0.5, gTI + P.altoBosVarilla);
    }
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    for (var k = 0; k < 3; k += 1)
    {
        var av = (P.angVarilla0 + 120 * k) * degree;
        h = append(h, cilZ(context, idp + ("d" ~ toString(k)), P.radioVarillas * cos(av), P.radioVarillas * sin(av), (P.diamVarilla + gd) / 2, -1, gTI + P.altoBosVarilla + 1));
    }
    var ranura = P.pasoRejilla * P.aberturaRejilla;
    var m = floor((P.radioRejilla - ranura / 2) / P.pasoRejilla);
    for (var k = -m; k <= m; k += 1)
    {
        var yc = k * P.pasoRejilla;
        var yMax = abs(yc) + ranura / 2;
        var semi = sqrt(P.radioRejilla * P.radioRejilla - yMax * yMax);
        h = append(h, caja(context, idp + ("g" ~ toString(k + m)), -semi, semi, yc - ranura / 2, yc + ranura / 2, -1, gTI));
    }
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Tapa inferior con rejilla", idp, true);

    // ======================= 4. Placa separadora con las ranuras (guías) de las placas A y B =======================
    idp = id + "separador";
    cilZ(context, idp + "a", 0, 0, rIns, zSep0, zSep1);
    var gl = P.grosorGuiaPlaca;
    for (var s = -1; s <= 1; s += 2)
    {
        var yc2 = s * yPl;
        var idg = idp + ("g" ~ toString(s + 1));
        caja(context, idg + "e", P.guiaDerX0, P.guiaDerX1, yc2 + s * ranuraPlaca / 2, yc2 + s * (ranuraPlaca / 2 + gl), zSep1 - 0.5, zSep1 + P.altoGuiaPlaca);
        caja(context, idg + "i", P.guiaDerX0, P.guiaDerX1, yc2 - s * ranuraPlaca / 2, yc2 - s * (ranuraPlaca / 2 + gl), zSep1 - 0.5, zSep1 + P.altoGuiaPlaca);
        caja(context, idg + "l", P.guiaIzqX0, P.guiaIzqX1, yc2 + s * ranuraPlaca / 2, yc2 + s * (ranuraPlaca / 2 + gl), zSep1 - 0.5, zSep1 + P.altoGuiaPlaca);
    }
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    h = append(h, cilZ(context, idp + "p1", P.cajaX, P.cajaY, P.pasoCableAT / 2, zSep0 - 1, zSep1 + 1));
    h = append(h, cilZ(context, idp + "p2", P.pasoAnilloX, P.pasoAnilloY, P.pasoCableAnillo / 2, zSep0 - 1, zSep1 + 1));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Placa separadora con ranuras de placas", idp, true);

    // ======================= 5. Laberinto de las salidas laterales =======================
    idp = id + "laberinto";
    var rDefFuera = Ri - P.huecoDeflector;
    var rDefDentro = rDefFuera - P.grosorDeflector;
    var zDef0 = zRim + P.altoAnilloLaberinto - 0.5;
    var zDef1 = P.zSalida + P.altoSalida + 2;
    anillo(context, idp + "a", 0, 0, rIns, rDefDentro, zRim, zRim + P.altoAnilloLaberinto);
    anillo(context, idp + "b", 0, 0, rDefFuera, rDefDentro, zDef0, zDef1);
    var lab = [];
    for (var k = 0; k < P.nSalidas; k += 1)
        lab = append(lab, caja(context, idp + ("s" ~ toString(k)), -8, Ri + 2, -(P.anchoSalida / 2 + P.margenDeflector), P.anchoSalida / 2 + P.margenDeflector, zDef0 - 1, zDef1 + 1));
    for (var k = 0; k < P.nSalidas; k += 1)
        girarZ(context, idp + ("r" ~ toString(k)), lab[k], P.angSalida0 + 360 * k / P.nSalidas, 0, 0);
    unir(context, idp + "su", qUnion(lab));
    intersecar(context, idp + "i", qUnion([captura(context, idp + "b"), capturaQ(context, qUnion(lab))]));
    unirTodo(context, idp + "v", idp);
    piezas = registrar(context, piezas, "Laberinto de salidas", idp, true);

    // ======================= 6. Soporte del hilo (marco hexagonal) =======================
    idp = id + "hilo";
    var zF1 = zHilo - P.altoClavijaHilo / 2;
    var zF0 = zF1 - P.grosorMarcoHilo;
    var apo = P.ladoHexagono * cos(30 * degree);
    var largoBarra = P.ladoHexagono + P.anchoMarcoHilo * tan(30 * degree);
    var barras = [];
    for (var k = 0; k < 6; k += 1)
        barras = append(barras, caja(context, idp + ("b" ~ toString(k)), -largoBarra / 2, largoBarra / 2, apo - P.anchoMarcoHilo / 2, apo + P.anchoMarcoHilo / 2, zF0, zF1));
    for (var k = 0; k < 6; k += 1)
        girarZ(context, idp + ("q" ~ toString(k)), barras[k], 30 + 60 * k - 90, 0, 0);
    for (var k = 0; k < 6; k += 1)
    {
        var av6 = 60 * k * degree;
        cilZ(context, idp + ("c" ~ toString(k)), P.ladoHexagono * cos(av6), P.ladoHexagono * sin(av6), P.diamClavijaHilo / 2, zF1 - 0.5, zF1 + P.altoClavijaHilo);
    }
    var orejas = [];
    for (var k = 0; k < 3; k += 1)
        orejas = append(orejas, caja(context, idp + ("o" ~ toString(k)), P.ladoHexagono - 1, P.radioExtOrejeta, -P.anchoOrejeta / 2, P.anchoOrejeta / 2, zF0, zF1));
    for (var k = 0; k < 3; k += 1)
        girarZ(context, idp + ("w" ~ toString(k)), orejas[k], P.angVarilla0 + 120 * k, 0, 0);
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    for (var k = 0; k < 3; k += 1)
    {
        var av = (P.angVarilla0 + 120 * k) * degree;
        h = append(h, cilZ(context, idp + ("d" ~ toString(k)), P.radioVarillas * cos(av), P.radioVarillas * sin(av), (P.diamVarilla + gd) / 2, zF0 - 1, zF1 + 1));
    }
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Soporte del hilo", idp, true);

    // ======================= 7. Soporte del anillo =======================
    idp = id + "anillo";
    anillo(context, idp + "a", 0, 0, P.radioBaseAnilloExt, P.radioBaseAnilloInt, gTI, gTI + P.grosorBaseAnillo);
    for (var k = 0; k < 3; k += 1)
    {
        var av7 = (P.angVarilla0 + 60 + 120 * k) * degree;
        cilZ(context, idp + ("c" ~ toString(k)), rAnillo * cos(av7), rAnillo * sin(av7), P.diamPosteAnillo / 2, gTI, zAnillo);
    }
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    for (var k = 0; k < 3; k += 1)
    {
        var av7 = (P.angVarilla0 + 60 + 120 * k) * degree;
        var px = rAnillo * cos(av7);
        var py = rAnillo * sin(av7);
        h = append(h, cilEje(context, idp + ("g" ~ toString(k)), px + 8 * sin(av7), py - 8 * cos(av7), zAnillo, px - 8 * sin(av7), py + 8 * cos(av7), zAnillo, P.diamTuboAnillo / 2 + gh));
    }
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Soporte del anillo", idp, true);

    // ======================= 8. Alojamiento de la celda 18650 (de pie) =======================
    idp = id + "celda";
    var rCeldaInt = P.celdaD / 2 + gh;
    var rCeldaExt = rCeldaInt + pd;
    cilZ(context, idp + "a", P.celdaX, P.celdaY, rCeldaExt, zSep1, zSep1 + P.sueloCelda);
    anillo(context, idp + "b", P.celdaX, P.celdaY, rCeldaExt, rCeldaInt, zSep1, zSep1 + P.altoParedCelda);
    unirTodo(context, idp + "v", idp);
    base = captura(context, idp);
    h = [];
    for (var k = 0; k < 3; k += 1)
    {
        caja(context, idp + ("h" ~ toString(k)), P.celdaX, P.celdaX + rCeldaExt + 2, P.celdaY - P.anchoHuecoCelda / 2, P.celdaY + P.anchoHuecoCelda / 2, zSep1 + P.sueloCelda, zSep1 + P.altoParedCelda + 1);
        girarZ(context, idp + ("r" ~ toString(k)), captura(context, idp + ("h" ~ toString(k))), 90 + 120 * k, P.celdaX, P.celdaY);
        h = append(h, captura(context, idp + ("h" ~ toString(k))));
    }
    h = append(h, cilZ(context, idp + "ct", P.celdaX, P.celdaY, P.diamAgujeroContacto / 2, zSep1 - 1, zSep1 + P.sueloCelda + 1));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Alojamiento de la celda 18650", idp, true);

    // ======================= 9. Caja de alta tensión =======================
    idp = id + "caja";
    caja(context, idp + "a", P.cajaX - ox / 2, P.cajaX + ox / 2, P.cajaY - oy / 2, P.cajaY + oy / 2, zSep1, zInt1);
    base = captura(context, idp);
    h = [];
    h = append(h, caja(context, idp + "h1", P.cajaX - ix / 2, P.cajaX + ix / 2, P.cajaY - iy / 2, P.cajaY + iy / 2, zInt0, zInt1 + 1));
    h = append(h, cilZ(context, idp + "h2", P.cajaX, P.cajaY, P.pasoCableAT / 2, zSep1 - 1, zInt0 + 1));
    h = append(h, caja(context, idp + "h3", P.cajaX + ix / 2 - 0.5, P.cajaX + ox / 2 + 1, P.cajaY - P.anchoSalidaCablesCaja / 2, P.cajaY + P.anchoSalidaCablesCaja / 2, zInt1 - P.altoSalidaCablesCaja, zInt1 + 1));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Caja de alta tensión", idp, true);

    // ======================= 10. Tapa de la caja de alta tensión =======================
    idp = id + "tapacaja";
    caja(context, idp + "a", P.cajaX - ox / 2, P.cajaX + ox / 2, P.cajaY - oy / 2, P.cajaY + oy / 2, zInt1, zLid);
    caja(context, idp + "b", P.cajaX - ix / 2 + gd, P.cajaX + ix / 2 - gd, P.cajaY - iy / 2 + gd, P.cajaY + iy / 2 - gd, zInt1 - P.enchufeTapaCaja, zInt1 + 0.5);
    unirTodo(context, idp + "v", idp);
    piezas = registrar(context, piezas, "Tapa de la caja de alta tensión", idp, true);

    // ======================= 11. Soporte del GPS (colgado de la tapa superior) =======================
    idp = id + "gps";
    var zG0 = zTapa0 - P.gpsH - gh - P.labioGPS;
    caja(context, idp + "a", P.gpsX - P.gpsL / 2 - gh - pd, P.gpsX + P.gpsL / 2 + gh + pd, P.gpsY - P.gpsW / 2 - gh - pd, P.gpsY + P.gpsW / 2 + gh + pd, zG0, zTapa0);
    base = captura(context, idp);
    h = [];
    h = append(h, caja(context, idp + "h1", P.gpsX - P.gpsL / 2 - gh, P.gpsX + P.gpsL / 2 + gh, P.gpsY - P.gpsW / 2 - gh, P.gpsY + P.gpsW / 2 + gh, zG0 + P.labioGPS, zTapa0 + 1));
    h = append(h, caja(context, idp + "h2", P.gpsX - P.gpsL / 2 + 3, P.gpsX + P.gpsL / 2 - 3, P.gpsY - P.gpsW / 2 + 3, P.gpsY + P.gpsW / 2 - 3, zG0 - 1, zG0 + P.labioGPS + 1));
    h = append(h, caja(context, idp + "h3", P.gpsX + P.gpsL / 2, P.gpsX + P.gpsL / 2 + gh + pd + 1, P.gpsY - 3, P.gpsY + 3, zG0 + P.labioGPS, zTapa0 - 1));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Soporte del GPS", idp, true);

    // ======================= 12. Soporte de la microSD (sobre la tapa de la caja) =======================
    idp = id + "sd";
    var zSdTop = zLid + P.sdSuelo + P.sdH;
    caja(context, idp + "a", P.sdX - P.sdL / 2 - gh - pd, P.sdX + P.sdL / 2 + gh + pd, P.sdY - P.sdW / 2 - gh - pd, P.sdY + P.sdW / 2 + gh + pd, zLid, zSdTop);
    base = captura(context, idp);
    h = [];
    h = append(h, caja(context, idp + "h1", P.sdX - P.sdL / 2 - gh, P.sdX + P.sdL / 2 + gh, P.sdY - P.sdW / 2 - gh, P.sdY + P.sdW / 2 + gh, zLid + P.sdSuelo, zSdTop + 1));
    h = append(h, caja(context, idp + "h2", P.sdX - P.sdL / 2 - gh - pd - 1, P.sdX - P.sdL / 2 + 2, P.sdY - P.sdW / 2 + 1.5, P.sdY + P.sdW / 2 - 1.5, zLid + P.sdSuelo, zSdTop + 1));
    restar(context, idp + "z", base, qUnion(h));
    piezas = registrar(context, piezas, "Soporte de la microSD", idp, true);

    // ======================= 13. Soporte del BME280 (con entrada de aire por la pared) =======================
    idp = id + "bme";
    cuna(context, idp, P.bmeX, P.bmeZ, P.bmeH, P.bmeW, P.bmeL, P.sueloSoporte, pd, gh, Ri);
    piezas = registrar(context, piezas, "Soporte del BME280", idp, true);

    // ======================= 14. Soporte de la placa de protección U1 =======================
    idp = id + "u1";
    cuna(context, idp, P.u1X, zU1, P.u1H, P.u1W, P.u1L, P.sueloSoporte, pd, gh, Ri);
    piezas = registrar(context, piezas, "Soporte de la placa de protección U1", idp, true);

    // ======================= Componentes de referencia (no se imprimen) =======================
    if (P.mostrarReferencias)
    {
        for (var s = -1; s <= 1; s += 2)
        {
            idp = id + ("refpl" ~ toString(s + 1));
            caja(context, idp, -P.anchoPlaca / 2, P.anchoPlaca / 2, s * yPl - P.grosorPlaca / 2, s * yPl + P.grosorPlaca / 2, zSep1, zSep1 + P.altoPlaca);
            refs = registrar(context, refs, s > 0 ? "REF Placa A" : "REF Placa B", idp, false);
        }
        idp = id + "refcelda";
        cilZ(context, idp, P.celdaX, P.celdaY, P.celdaD / 2, zSep1 + P.sueloCelda, zCeldaTop);
        refs = registrar(context, refs, "REF Celda 18650", idp, false);
        idp = id + "refgen";
        caja(context, idp, P.cajaX - P.genAncho / 2, P.cajaX + P.genAncho / 2, P.cajaY - P.genAlto / 2, P.cajaY + P.genAlto / 2, zInt0 + gh, zInt0 + gh + P.genLargo);
        refs = registrar(context, refs, "REF Generador", idp, false);
        idp = id + "refgps";
        caja(context, idp, P.gpsX - P.gpsL / 2, P.gpsX + P.gpsL / 2, P.gpsY - P.gpsW / 2, P.gpsY + P.gpsW / 2, zTapa0 - gh - P.gpsH, zTapa0 - gh);
        refs = registrar(context, refs, "REF GPS", idp, false);
        idp = id + "refsd";
        caja(context, idp, P.sdX - P.sdL / 2, P.sdX + P.sdL / 2, P.sdY - P.sdW / 2, P.sdY + P.sdW / 2, zLid + P.sdSuelo, zLid + P.sdSuelo + P.sdH);
        refs = registrar(context, refs, "REF microSD", idp, false);
        idp = id + "refbme";
        caja(context, idp, P.bmeX - P.bmeH / 2, P.bmeX + P.bmeH / 2, -P.bmeW / 2, P.bmeW / 2, P.bmeZ + P.sueloSoporte, P.bmeZ + P.sueloSoporte + P.bmeL);
        refs = registrar(context, refs, "REF BME280", idp, false);
        idp = id + "refu1";
        caja(context, idp, P.u1X - P.u1H / 2, P.u1X + P.u1H / 2, -P.u1W / 2, P.u1W / 2, zU1 + P.sueloSoporte, zU1 + P.sueloSoporte + P.u1L);
        refs = registrar(context, refs, "REF Placa de protección U1", idp, false);
        idp = id + "refbuz";
        cilZ(context, idp, P.buzX, P.buzY, P.buzD / 2, zTapa0 - P.buzAlto, zTapa0 - gh);
        refs = registrar(context, refs, "REF Zumbador", idp, false);
        for (var k = 0; k < 3; k += 1)
        {
            var av7 = (P.angVarilla0 + 60 + 120 * k) * degree;
            var qx = rAnillo * cos(av7);
            var qy = rAnillo * sin(av7);
            idp = id + ("refani" ~ toString(k));
            cilEje(context, idp, qx + 8 * sin(av7), qy - 8 * cos(av7), zAnillo, qx - 8 * sin(av7), qy + 8 * cos(av7), zAnillo, P.diamTuboAnillo / 2);
            refs = registrar(context, refs, "REF Anillo (tramo recto en apoyo " ~ toString(k + 1) ~ ")", idp, false);
        }
        for (var k = 0; k < 3; k += 1)
        {
            var av = (P.angVarilla0 + 120 * k) * degree;
            idp = id + ("refvar" ~ toString(k));
            cilZ(context, idp, P.radioVarillas * cos(av), P.radioVarillas * sin(av), P.diamVarilla / 2, gTI, gTI + P.largoVarilla);
            refs = registrar(context, refs, "REF Varilla de nailon " ~ toString(k + 1), idp, false);
        }
    }

    ponerPropiedades(context, concatenateArrays([piezas, refs]));
    return analizar(context, piezas, refs, avisos);
}

//@@FEATURE@@
// ============================================================================
//  La operación de Onshape.
// ============================================================================

annotation { "Feature Type Name" : "CanSatPiezas" }
export const cansatPiezas = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Group Name" : "Cuerpo y tapas", "Collapsed By Default" : true }
        {
            // Diámetro exterior del cuerpo: 66  (de la especificación o la guía. R1: lata de 66 mm; nada puede pasar de 66 mm)
            annotation { "Name" : "Diametro exterior del cuerpo" }
            isLength(definition.diamExt, { (millimeter) : [0, 66, 200] } as LengthBoundSpec);
            // Diámetro interior del cuerpo: 63.6  (de la especificación o la guía. Pared de 1,2 mm (guía, apartado 11.1))
            annotation { "Name" : "Diametro interior del cuerpo" }
            isLength(definition.diamInt, { (millimeter) : [0, 63.6, 200] } as LengthBoundSpec);
            // Altura total de la parte impresa: 113  (de la especificación o la guía. 40 de conducto + 73 de electrónica; límite 115 mm (sin antena, enganche ni paracaídas))
            annotation { "Name" : "Altura total de la parte impresa" }
            isLength(definition.altoTotal, { (millimeter) : [0, 113, 200] } as LengthBoundSpec);
            // Altura del conducto (hasta la cara inferior del separador): 40  (de la especificación o la guía. Los 40 mm inferiores del cuerpo)
            annotation { "Name" : "Altura del conducto (hasta la cara inferior del separador)" }
            isLength(definition.altoConducto, { (millimeter) : [0, 40, 200] } as LengthBoundSpec);
            // Grosor de la tapa superior: 2  (de la especificación o la guía. masa.py: 2 mm)
            annotation { "Name" : "Grosor de la tapa superior" }
            isLength(definition.grosorTapaSup, { (millimeter) : [0, 2, 200] } as LengthBoundSpec);
            // Grosor de la tapa inferior (rejilla): 2  (de la especificación o la guía. masa.py: 2 mm)
            annotation { "Name" : "Grosor de la tapa inferior (rejilla)" }
            isLength(definition.grosorTapaInf, { (millimeter) : [0, 2, 200] } as LengthBoundSpec);
            // Grosor de la placa separadora: 3  (de la especificación o la guía. Esquema: 3 mm; masa.py supone 2,4 mm: contradicción (guía, apéndice B). Se toma 3 mm)
            annotation { "Name" : "Grosor de la placa separadora" }
            isLength(definition.grosorSeparador, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // Holgura de ajuste deslizante: 0.2  (de la especificación o la guía. Guía, apartado 11: 0,2 mm)
            annotation { "Name" : "Holgura de ajuste deslizante" }
            isLength(definition.holguraDeslizante, { (millimeter) : [0, 0.2, 200] } as LengthBoundSpec);
            // Holgura de alojamientos de piezas: 0.3  (de la especificación o la guía. Guía, apartado 11: 0,3-0,4 mm (se comprueba con una pieza de prueba))
            annotation { "Name" : "Holgura de alojamientos de piezas" }
            isLength(definition.holguraAlojamiento, { (millimeter) : [0, 0.3, 200] } as LengthBoundSpec);
            // Diámetro de los agujeros M3: 3.2  (de la especificación o la guía. Guía, apartado 11: 3,2 mm)
            annotation { "Name" : "Diametro de los agujeros M3" }
            isLength(definition.diamTornillo, { (millimeter) : [0, 3.2, 200] } as LengthBoundSpec);
            // Resalte de apoyo del separador: ancho: 1.5  (SUPUESTO. Anillo interior sobre el que descansa el separador)
            annotation { "Name" : "Resalte de apoyo del separador: ancho [supuesto]" }
            isLength(definition.anchoResalteApoyo, { (millimeter) : [0, 1.5, 200] } as LengthBoundSpec);
            // Resalte de apoyo del separador: alto: 2  (SUPUESTO)
            annotation { "Name" : "Resalte de apoyo del separador: alto [supuesto]" }
            isLength(definition.altoResalteApoyo, { (millimeter) : [0, 2, 200] } as LengthBoundSpec);
            // Grosor del borde de las tapas (pestañas y aro): 2  (SUPUESTO. Donde entra el tornillo M3 radial)
            annotation { "Name" : "Grosor del borde de las tapas (pestanas y aro) [supuesto]" }
            isLength(definition.grosorBordeTapa, { (millimeter) : [0, 2, 200] } as LengthBoundSpec);
            // Altura de las pestañas de la tapa superior: 6  (SUPUESTO)
            annotation { "Name" : "Altura de las pestanas de la tapa superior [supuesto]" }
            isLength(definition.altoBordeTapaSup, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
            // Altura del aro de la tapa inferior: 5  (SUPUESTO)
            annotation { "Name" : "Altura del aro de la tapa inferior [supuesto]" }
            isLength(definition.altoBordeTapaInf, { (millimeter) : [0, 5, 200] } as LengthBoundSpec);
            // Ancho de las pestañas de la tapa superior: 14  (SUPUESTO)
            annotation { "Name" : "Ancho de las pestanas de la tapa superior [supuesto]" }
            isLength(definition.anchoPestana, { (millimeter) : [0, 14, 200] } as LengthBoundSpec);
            // Tornillo radial 1: ángulo: 0  (SUPUESTO. Tres tornillos M3 radiales por pieza (tapas y separador); a 0°, 180° y 270° para esquivar las placas)
            annotation { "Name" : "Tornillo radial 1: angulo [supuesto]" }
            isAngle(definition.angTornillo1, { (degree) : [-360, 0, 360] } as AngleBoundSpec);
            // Tornillo radial 2: ángulo: 180  (SUPUESTO)
            annotation { "Name" : "Tornillo radial 2: angulo [supuesto]" }
            isAngle(definition.angTornillo2, { (degree) : [-360, 180, 360] } as AngleBoundSpec);
            // Tornillo radial 3: ángulo: 270  (SUPUESTO)
            annotation { "Name" : "Tornillo radial 3: angulo [supuesto]" }
            isAngle(definition.angTornillo3, { (degree) : [-360, 270, 360] } as AngleBoundSpec);
        }
        annotation { "Group Name" : "Propulsor y conducto", "Collapsed By Default" : true }
        {
            // Diámetro del anillo (al centro del tubo): 45  (de la especificación o la guía. Especificación, apartado 9)
            annotation { "Name" : "Diametro del anillo (al centro del tubo)" }
            isLength(definition.diamAnillo, { (millimeter) : [0, 45, 200] } as LengthBoundSpec);
            // Diámetro exterior del tubo del anillo: 4  (de la especificación o la guía. Tubo de aluminio de 4 mm)
            annotation { "Name" : "Diametro exterior del tubo del anillo" }
            isLength(definition.diamTuboAnillo, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            // Separación hilo-anillo (8 a 14 mm): 12  (de la especificación o la guía. 12 mm inicial, regulable de 8 a 14 mm con varillas de nailon)
            annotation { "Name" : "Separacion hilo-anillo (8 a 14 mm)" }
            isLength(definition.separacionHiloAnillo, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            // Espacio libre sobre el hilo: 20  (de la especificación o la guía. 20 mm como mínimo hasta la placa separadora)
            annotation { "Name" : "Espacio libre sobre el hilo" }
            isLength(definition.espacioLibreSobreHilo, { (millimeter) : [0, 20, 200] } as LengthBoundSpec);
            // Lado del hexágono del hilo: 21  (de la especificación o la guía. 126 mm de perímetro)
            annotation { "Name" : "Lado del hexagono del hilo" }
            isLength(definition.ladoHexagono, { (millimeter) : [0, 21, 200] } as LengthBoundSpec);
            // Ancho de las barras del marco del hilo: 5  (SUPUESTO. Número y forma de los soportes: PENDIENTE de decidir)
            annotation { "Name" : "Ancho de las barras del marco del hilo [supuesto]" }
            isLength(definition.anchoMarcoHilo, { (millimeter) : [0, 5, 200] } as LengthBoundSpec);
            // Grosor del marco del hilo: 3  (SUPUESTO)
            annotation { "Name" : "Grosor del marco del hilo [supuesto]" }
            isLength(definition.grosorMarcoHilo, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // Diámetro de las clavijas del hilo (6): 3  (SUPUESTO. Una clavija en cada vértice; el hilo va por fuera)
            annotation { "Name" : "Diametro de las clavijas del hilo (6) [supuesto]" }
            isLength(definition.diamClavijaHilo, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // Altura de las clavijas del hilo: 4  (SUPUESTO. El hilo queda a media altura de la clavija)
            annotation { "Name" : "Altura de las clavijas del hilo [supuesto]" }
            isLength(definition.altoClavijaHilo, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            // Diámetro de las varillas de nailon: 3  (de la especificación o la guía. M3 de nailon; el agujero es diámetro + holgura deslizante)
            annotation { "Name" : "Diametro de las varillas de nailon" }
            isLength(definition.diamVarilla, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // Ángulo de la primera varilla: 0  (SUPUESTO. Tres varillas a 120°)
            annotation { "Name" : "Angulo de la primera varilla [supuesto]" }
            isAngle(definition.angVarilla0, { (degree) : [-360, 0, 360] } as AngleBoundSpec);
            // Radio al que van las varillas: 26.5  (SUPUESTO. Entre el anillo (radio 24,5) y los deflectores (28,6))
            annotation { "Name" : "Radio al que van las varillas [supuesto]" }
            isLength(definition.radioVarillas, { (millimeter) : [0, 26.5, 200] } as LengthBoundSpec);
            // Ancho de las orejetas del marco: 8  (SUPUESTO)
            annotation { "Name" : "Ancho de las orejetas del marco [supuesto]" }
            isLength(definition.anchoOrejeta, { (millimeter) : [0, 8, 200] } as LengthBoundSpec);
            // Radio exterior de las orejetas: 29.5  (SUPUESTO)
            annotation { "Name" : "Radio exterior de las orejetas [supuesto]" }
            isLength(definition.radioExtOrejeta, { (millimeter) : [0, 29.5, 200] } as LengthBoundSpec);
            // Largo de las varillas (solo referencia): 26  (SUPUESTO. Desde la tapa inferior; solo para la comprobación)
            annotation { "Name" : "Largo de las varillas (solo referencia) [supuesto]" }
            isLength(definition.largoVarilla, { (millimeter) : [0, 26, 200] } as LengthBoundSpec);
            // Diámetro del taco de las varillas (tapa inferior): 7  (SUPUESTO)
            annotation { "Name" : "Diametro del taco de las varillas (tapa inferior) [supuesto]" }
            isLength(definition.diamBosVarilla, { (millimeter) : [0, 7, 200] } as LengthBoundSpec);
            // Altura del taco de las varillas: 4  (SUPUESTO)
            annotation { "Name" : "Altura del taco de las varillas [supuesto]" }
            isLength(definition.altoBosVarilla, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            // Diámetro de los postes del anillo: 6  (SUPUESTO. Tres postes con cuna para el tubo de 4 mm + holgura)
            annotation { "Name" : "Diametro de los postes del anillo [supuesto]" }
            isLength(definition.diamPosteAnillo, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
            // Base del soporte del anillo: radio interior: 18  (SUPUESTO)
            annotation { "Name" : "Base del soporte del anillo: radio interior [supuesto]" }
            isLength(definition.radioBaseAnilloInt, { (millimeter) : [0, 18, 200] } as LengthBoundSpec);
            // Base del soporte del anillo: radio exterior: 22  (SUPUESTO)
            annotation { "Name" : "Base del soporte del anillo: radio exterior [supuesto]" }
            isLength(definition.radioBaseAnilloExt, { (millimeter) : [0, 22, 200] } as LengthBoundSpec);
            // Base del soporte del anillo: grosor: 1.2  (SUPUESTO)
            annotation { "Name" : "Base del soporte del anillo: grosor [supuesto]" }
            isLength(definition.grosorBaseAnillo, { (millimeter) : [0, 1.2, 200] } as LengthBoundSpec);
            // Paso de la rejilla de la tapa inferior: 8  (SUPUESTO. Barra + hueco)
            annotation { "Name" : "Paso de la rejilla de la tapa inferior [supuesto]" }
            isLength(definition.pasoRejilla, { (millimeter) : [0, 8, 200] } as LengthBoundSpec);
            // Abertura de la rejilla (0 a 1): 0.5  (de la especificación o la guía. 50 % de abertura (masa.py))
            annotation { "Name" : "Abertura de la rejilla (0 a 1)" }
            isReal(definition.aberturaRejilla, { (unitless) : [0, 0.5, 1] } as RealBoundSpec);
            // Radio máximo de la rejilla: 28.6  (SUPUESTO. Deja macizo el borde de la tapa)
            annotation { "Name" : "Radio maximo de la rejilla [supuesto]" }
            isLength(definition.radioRejilla, { (millimeter) : [0, 28.6, 200] } as LengthBoundSpec);
            // Número de salidas laterales en laberinto: 6  (SUPUESTO. Altura y forma de las salidas: PENDIENTE (masa.py supone 4 g de laberinto))
            annotation { "Name" : "Numero de salidas laterales en laberinto [supuesto]" }
            isInteger(definition.nSalidas, { (unitless) : [1, 6, 24] } as IntegerBoundSpec);
            // Ángulo de la primera salida: 30  (SUPUESTO)
            annotation { "Name" : "Angulo de la primera salida [supuesto]" }
            isAngle(definition.angSalida0, { (degree) : [-360, 30, 360] } as AngleBoundSpec);
            // Ancho de cada salida: 12  (SUPUESTO)
            annotation { "Name" : "Ancho de cada salida [supuesto]" }
            isLength(definition.anchoSalida, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            // Alto de cada salida: 14  (SUPUESTO)
            annotation { "Name" : "Alto de cada salida [supuesto]" }
            isLength(definition.altoSalida, { (millimeter) : [0, 14, 200] } as LengthBoundSpec);
            // Altura del borde inferior de las salidas: 12  (SUPUESTO. Medida desde la cara inferior del cuerpo)
            annotation { "Name" : "Altura del borde inferior de las salidas [supuesto]" }
            isLength(definition.zSalida, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            // Margen del deflector a cada lado de la salida: 4  (SUPUESTO)
            annotation { "Name" : "Margen del deflector a cada lado de la salida [supuesto]" }
            isLength(definition.margenDeflector, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            // Grosor de los deflectores: 1.2  (SUPUESTO)
            annotation { "Name" : "Grosor de los deflectores [supuesto]" }
            isLength(definition.grosorDeflector, { (millimeter) : [0, 1.2, 200] } as LengthBoundSpec);
            // Hueco entre deflector y pared: 2  (SUPUESTO)
            annotation { "Name" : "Hueco entre deflector y pared [supuesto]" }
            isLength(definition.huecoDeflector, { (millimeter) : [0, 2, 200] } as LengthBoundSpec);
            // Altura del aro base del laberinto: 3  (SUPUESTO)
            annotation { "Name" : "Altura del aro base del laberinto [supuesto]" }
            isLength(definition.altoAnilloLaberinto, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Placas y celda", "Collapsed By Default" : true }
        {
            // Ancho de las placas A y B: 57  (de la especificación o la guía. 22 × 26 agujeros ≈ 57 × 67 mm (guía, apartado 3))
            annotation { "Name" : "Ancho de las placas A y B" }
            isLength(definition.anchoPlaca, { (millimeter) : [0, 57, 200] } as LengthBoundSpec);
            // Alto de las placas A y B: 67  (de la especificación o la guía)
            annotation { "Name" : "Alto de las placas A y B" }
            isLength(definition.altoPlaca, { (millimeter) : [0, 67, 200] } as LengthBoundSpec);
            // Grosor de las placas: 1.6  (de la especificación o la guía. FR4 de 1,6 mm)
            annotation { "Name" : "Grosor de las placas" }
            isLength(definition.grosorPlaca, { (millimeter) : [0, 1.6, 200] } as LengthBoundSpec);
            // Distancia entre los centros de las placas: 30  (SUPUESTO. Planta: 30 mm entre placas (placas a 15 mm del eje, suposición))
            annotation { "Name" : "Distancia entre los centros de las placas [supuesto]" }
            isLength(definition.separacionPlacas, { (millimeter) : [0, 30, 200] } as LengthBoundSpec);
            // Altura de las guías de las placas: 6  (SUPUESTO)
            annotation { "Name" : "Altura de las guias de las placas [supuesto]" }
            isLength(definition.altoGuiaPlaca, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
            // Grosor de los labios de las guías: 1.6  (SUPUESTO)
            annotation { "Name" : "Grosor de los labios de las guias [supuesto]" }
            isLength(definition.grosorGuiaPlaca, { (millimeter) : [0, 1.6, 200] } as LengthBoundSpec);
            // Guía derecha (dos labios): x inicial: 4  (SUPUESTO)
            annotation { "Name" : "Guia derecha (dos labios): x inicial [supuesto]" }
            isLength(definition.guiaDerX0, { (millimeter) : [-100, 4, 100] } as LengthBoundSpec);
            // Guía derecha (dos labios): x final: 24  (SUPUESTO)
            annotation { "Name" : "Guia derecha (dos labios): x final [supuesto]" }
            isLength(definition.guiaDerX1, { (millimeter) : [-100, 24, 100] } as LengthBoundSpec);
            // Guía izquierda (labio exterior): x inicial: -25  (SUPUESTO. A la izquierda no hay sitio para el labio interior: está la caja de alta tensión)
            annotation { "Name" : "Guia izquierda (labio exterior): x inicial [supuesto]" }
            isLength(definition.guiaIzqX0, { (millimeter) : [-100, -25, 100] } as LengthBoundSpec);
            // Guía izquierda (labio exterior): x final: -4  (SUPUESTO)
            annotation { "Name" : "Guia izquierda (labio exterior): x final [supuesto]" }
            isLength(definition.guiaIzqX1, { (millimeter) : [-100, -4, 100] } as LengthBoundSpec);
            // Diámetro de la celda 18650: 18  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR: diámetro real de la celda (18,0 nominal; las hay de hasta 18,6))
            annotation { "Name" : "Diametro de la celda 18650 [PENDIENTE DE MEDIR]" }
            isLength(definition.celdaD, { (millimeter) : [0, 18, 200] } as LengthBoundSpec);
            // Altura de la celda 18650: 65  (de la especificación o la guía. 18 × 65 mm sin protección)
            annotation { "Name" : "Altura de la celda 18650" }
            isLength(definition.celdaAlto, { (millimeter) : [0, 65, 200] } as LengthBoundSpec);
            // Celda: posición x: 14.3  (SUPUESTO. Planta propuesta (a la derecha de la caja))
            annotation { "Name" : "Celda: posicion x [supuesto]" }
            isLength(definition.celdaX, { (millimeter) : [-100, 14.3, 100] } as LengthBoundSpec);
            // Celda: posición y: 0  (SUPUESTO)
            annotation { "Name" : "Celda: posicion y [supuesto]" }
            isLength(definition.celdaY, { (millimeter) : [-100, 0, 100] } as LengthBoundSpec);
            // Pared de los soportes: 1.2  (de la especificación o la guía. La del cuerpo)
            annotation { "Name" : "Pared de los soportes" }
            isLength(definition.paredSoporte, { (millimeter) : [0, 1.2, 200] } as LengthBoundSpec);
            // Suelo del alojamiento de la celda: 1.5  (SUPUESTO. PENDIENTE: contactos de muelle o lámina (caben en el margen que queda arriba))
            annotation { "Name" : "Suelo del alojamiento de la celda [supuesto]" }
            isLength(definition.sueloCelda, { (millimeter) : [0, 1.5, 200] } as LengthBoundSpec);
            // Altura de las paredes del alojamiento de la celda: 40  (SUPUESTO)
            annotation { "Name" : "Altura de las paredes del alojamiento de la celda [supuesto]" }
            isLength(definition.altoParedCelda, { (millimeter) : [0, 40, 200] } as LengthBoundSpec);
            // Ancho de los 3 huecos de las paredes de la celda: 12  (SUPUESTO. Para sacar la celda y pasar los cables)
            annotation { "Name" : "Ancho de los 3 huecos de las paredes de la celda [supuesto]" }
            isLength(definition.anchoHuecoCelda, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            // Agujero del contacto inferior de la celda: 6  (SUPUESTO)
            annotation { "Name" : "Agujero del contacto inferior de la celda [supuesto]" }
            isLength(definition.diamAgujeroContacto, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Alta tension", "Collapsed By Default" : true }
        {
            // Generador: largo (va de pie, en vertical): 42  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR: la ficha no se ha abierto (guía, apartado 10))
            annotation { "Name" : "Generador: largo (va de pie, en vertical) [PENDIENTE DE MEDIR]" }
            isLength(definition.genLargo, { (millimeter) : [0, 42, 200] } as LengthBoundSpec);
            // Generador: ancho (eje x): 25  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Generador: ancho (eje x) [PENDIENTE DE MEDIR]" }
            isLength(definition.genAncho, { (millimeter) : [0, 25, 200] } as LengthBoundSpec);
            // Generador: fondo (eje y): 21  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR; qué lado es el largo y por dónde salen los cables también)
            annotation { "Name" : "Generador: fondo (eje y) [PENDIENTE DE MEDIR]" }
            isLength(definition.genAlto, { (millimeter) : [0, 21, 200] } as LengthBoundSpec);
            // Pared de la caja de alta tensión: 3  (de la especificación o la guía. 3 mm de PLA macizo)
            annotation { "Name" : "Pared de la caja de alta tension" }
            isLength(definition.paredAT, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // Caja de alta tensión: posición x: -12.5  (SUPUESTO. Planta propuesta)
            annotation { "Name" : "Caja de alta tension: posicion x [supuesto]" }
            isLength(definition.cajaX, { (millimeter) : [-100, -12.5, 100] } as LengthBoundSpec);
            // Caja de alta tensión: posición y: 0  (SUPUESTO)
            annotation { "Name" : "Caja de alta tension: posicion y [supuesto]" }
            isLength(definition.cajaY, { (millimeter) : [-100, 0, 100] } as LengthBoundSpec);
            // Altura extra dentro de la caja (resistencias): 0  (SUPUESTO. R30, R31 y R33-R35 van dentro de la caja: si no caben, aumentar)
            annotation { "Name" : "Altura extra dentro de la caja (resistencias) [supuesto]" }
            isLength(definition.extraCajaAlto, { (millimeter) : [0, 0, 200] } as LengthBoundSpec);
            // Paso del cable de alta tensión (suelo y separador): 6  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR: depende del cable (15 kV + funda))
            annotation { "Name" : "Paso del cable de alta tension (suelo y separador) [PENDIENTE DE MEDIR]" }
            isLength(definition.pasoCableAT, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
            // Paso del cable del anillo (separador): 5  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Paso del cable del anillo (separador) [PENDIENTE DE MEDIR]" }
            isLength(definition.pasoCableAnillo, { (millimeter) : [0, 5, 200] } as LengthBoundSpec);
            // Paso del cable del anillo: x: 0  (SUPUESTO)
            annotation { "Name" : "Paso del cable del anillo: x [supuesto]" }
            isLength(definition.pasoAnilloX, { (millimeter) : [-100, 0, 100] } as LengthBoundSpec);
            // Paso del cable del anillo: y: -24  (SUPUESTO. Fuera de las placas, lejos del cable de alta tensión)
            annotation { "Name" : "Paso del cable del anillo: y [supuesto]" }
            isLength(definition.pasoAnilloY, { (millimeter) : [-100, -24, 100] } as LengthBoundSpec);
            // Salida de cables de baja tensión de la caja: ancho: 6  (SUPUESTO. Muesca en la pared hacia la celda; dónde salen los cables: PENDIENTE)
            annotation { "Name" : "Salida de cables de baja tension de la caja: ancho [supuesto]" }
            isLength(definition.anchoSalidaCablesCaja, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
            // Salida de cables de baja tensión de la caja: alto: 4  (SUPUESTO)
            annotation { "Name" : "Salida de cables de baja tension de la caja: alto [supuesto]" }
            isLength(definition.altoSalidaCablesCaja, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            // Grosor de la tapa de la caja de alta tensión: 3  (de la especificación o la guía. 3 mm de PLA macizo)
            annotation { "Name" : "Grosor de la tapa de la caja de alta tension" }
            isLength(definition.grosorTapaCaja, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // Altura del encaje de la tapa de la caja: 1.5  (SUPUESTO)
            annotation { "Name" : "Altura del encaje de la tapa de la caja [supuesto]" }
            isLength(definition.enchufeTapaCaja, { (millimeter) : [0, 1.5, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Modulos y ventanas", "Collapsed By Default" : true }
        {
            // GPS BN-220: largo: 22  (de la especificación o la guía. 22 × 20 × 6 mm)
            annotation { "Name" : "GPS BN-220: largo" }
            isLength(definition.gpsL, { (millimeter) : [0, 22, 200] } as LengthBoundSpec);
            // GPS BN-220: ancho: 20  (de la especificación o la guía)
            annotation { "Name" : "GPS BN-220: ancho" }
            isLength(definition.gpsW, { (millimeter) : [0, 20, 200] } as LengthBoundSpec);
            // GPS BN-220: alto: 6  (de la especificación o la guía)
            annotation { "Name" : "GPS BN-220: alto" }
            isLength(definition.gpsH, { (millimeter) : [0, 6, 200] } as LengthBoundSpec);
            // GPS: posición x: -15  (SUPUESTO. Arriba, bajo la tapa, con vista al cielo)
            annotation { "Name" : "GPS: posicion x [supuesto]" }
            isLength(definition.gpsX, { (millimeter) : [-100, -15, 100] } as LengthBoundSpec);
            // GPS: posición y: 0  (SUPUESTO)
            annotation { "Name" : "GPS: posicion y [supuesto]" }
            isLength(definition.gpsY, { (millimeter) : [-100, 0, 100] } as LengthBoundSpec);
            // GPS: labio inferior del soporte: 1.5  (SUPUESTO. Cómo sale su cable: PENDIENTE)
            annotation { "Name" : "GPS: labio inferior del soporte [supuesto]" }
            isLength(definition.labioGPS, { (millimeter) : [0, 1.5, 200] } as LengthBoundSpec);
            // BME280: largo: 15  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR (supuesto de un módulo GY-BME280 típico))
            annotation { "Name" : "BME280: largo [PENDIENTE DE MEDIR]" }
            isLength(definition.bmeL, { (millimeter) : [0, 15, 200] } as LengthBoundSpec);
            // BME280: ancho: 11  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "BME280: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.bmeW, { (millimeter) : [0, 11, 200] } as LengthBoundSpec);
            // BME280: grosor: 3  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "BME280: grosor [PENDIENTE DE MEDIR]" }
            isLength(definition.bmeH, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // BME280: posición x: 28.3  (SUPUESTO. En el hueco de la derecha, de pie; entrada de aire por la pared)
            annotation { "Name" : "BME280: posicion x [supuesto]" }
            isLength(definition.bmeX, { (millimeter) : [-100, 28.3, 100] } as LengthBoundSpec);
            // BME280: altura de la base del soporte: 43  (SUPUESTO. Sobre el separador)
            annotation { "Name" : "BME280: altura de la base del soporte [supuesto]" }
            isLength(definition.bmeZ, { (millimeter) : [0, 43, 200] } as LengthBoundSpec);
            // BME280: ángulo de los agujeros de aire: 0  (SUPUESTO)
            annotation { "Name" : "BME280: angulo de los agujeros de aire [supuesto]" }
            isAngle(definition.bmeAngulo, { (degree) : [-360, 0, 360] } as AngleBoundSpec);
            // BME280: diámetro de los agujeros de aire: 3  (SUPUESTO)
            annotation { "Name" : "BME280: diametro de los agujeros de aire [supuesto]" }
            isLength(definition.bmeAireDiam, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // BME280: paso de los agujeros de aire: 5  (SUPUESTO. Rejilla de 3 filas × 2 columnas)
            annotation { "Name" : "BME280: paso de los agujeros de aire [supuesto]" }
            isLength(definition.bmePasoAire, { (millimeter) : [0, 5, 200] } as LengthBoundSpec);
            // Suelo de los soportes de módulos: 1  (SUPUESTO)
            annotation { "Name" : "Suelo de los soportes de modulos [supuesto]" }
            isLength(definition.sueloSoporte, { (millimeter) : [0, 1, 200] } as LengthBoundSpec);
            // U1 apilada sobre el soporte del BME280: True  (SUPUESTO. Si no, se usa la altura u1Z)
            annotation { "Name" : "U1 apilada sobre el soporte del BME280 [supuesto]", "Default" : true }
            definition.apilarU1SobreBME is boolean;
            // Placa de protección U1: largo: 22  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR (4 pads, pequeña))
            annotation { "Name" : "Placa de proteccion U1: largo [PENDIENTE DE MEDIR]" }
            isLength(definition.u1L, { (millimeter) : [0, 22, 200] } as LengthBoundSpec);
            // Placa de protección U1: ancho: 8  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Placa de proteccion U1: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.u1W, { (millimeter) : [0, 8, 200] } as LengthBoundSpec);
            // Placa de protección U1: grosor con componentes: 3  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Placa de proteccion U1: grosor con componentes [PENDIENTE DE MEDIR]" }
            isLength(definition.u1H, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // U1: posición x: 28.3  (SUPUESTO)
            annotation { "Name" : "U1: posicion x [supuesto]" }
            isLength(definition.u1X, { (millimeter) : [-100, 28.3, 100] } as LengthBoundSpec);
            // U1: altura de la base (si no se apila): 60  (SUPUESTO)
            annotation { "Name" : "U1: altura de la base (si no se apila) [supuesto]" }
            isLength(definition.u1Z, { (millimeter) : [0, 60, 200] } as LengthBoundSpec);
            // Lector microSD: largo: 25  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR (Adafruit 4682; medida supuesta))
            annotation { "Name" : "Lector microSD: largo [PENDIENTE DE MEDIR]" }
            isLength(definition.sdL, { (millimeter) : [0, 25, 200] } as LengthBoundSpec);
            // Lector microSD: ancho: 18  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Lector microSD: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.sdW, { (millimeter) : [0, 18, 200] } as LengthBoundSpec);
            // Lector microSD: alto con la tarjeta: 4  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Lector microSD: alto con la tarjeta [PENDIENTE DE MEDIR]" }
            isLength(definition.sdH, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            // microSD: posición x: -12.5  (SUPUESTO. Sobre la tapa de la caja de alta tensión)
            annotation { "Name" : "microSD: posicion x [supuesto]" }
            isLength(definition.sdX, { (millimeter) : [-100, -12.5, 100] } as LengthBoundSpec);
            // microSD: posición y: 0  (SUPUESTO)
            annotation { "Name" : "microSD: posicion y [supuesto]" }
            isLength(definition.sdY, { (millimeter) : [-100, 0, 100] } as LengthBoundSpec);
            // microSD: suelo del soporte: 1  (SUPUESTO)
            annotation { "Name" : "microSD: suelo del soporte [supuesto]" }
            isLength(definition.sdSuelo, { (millimeter) : [0, 1, 200] } as LengthBoundSpec);
            // microSD: ancho de la ventana para sacar la tarjeta: 16  (SUPUESTO)
            annotation { "Name" : "microSD: ancho de la ventana para sacar la tarjeta [supuesto]" }
            isLength(definition.sdVentanaAncho, { (millimeter) : [0, 16, 200] } as LengthBoundSpec);
            // microSD: alto de la ventana para sacar la tarjeta: 8  (SUPUESTO)
            annotation { "Name" : "microSD: alto de la ventana para sacar la tarjeta [supuesto]" }
            isLength(definition.sdVentanaAlto, { (millimeter) : [0, 8, 200] } as LengthBoundSpec);
            // microSD: ángulo de la ventana: 180  (SUPUESTO. La ranura de la tarjeta mira a la pared izquierda)
            annotation { "Name" : "microSD: angulo de la ventana [supuesto]" }
            isAngle(definition.sdAngulo, { (degree) : [-360, 180, 360] } as AngleBoundSpec);
            // Ventana USB del ESP32: ancho: 12  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR: tipo de conector y posición)
            annotation { "Name" : "Ventana USB del ESP32: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.usbAncho, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            // Ventana USB del ESP32: alto: 7  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Ventana USB del ESP32: alto [PENDIENTE DE MEDIR]" }
            isLength(definition.usbAlto, { (millimeter) : [0, 7, 200] } as LengthBoundSpec);
            // Ventana USB: altura del centro: 77  (SUPUESTO. Hacia la mitad de la placa A)
            annotation { "Name" : "Ventana USB: altura del centro [supuesto]" }
            isLength(definition.usbZ, { (millimeter) : [0, 77, 200] } as LengthBoundSpec);
            // Ventana USB: ángulo: 30  (SUPUESTO. Junto al extremo de la placa A)
            annotation { "Name" : "Ventana USB: angulo [supuesto]" }
            isAngle(definition.usbAngulo, { (degree) : [-360, 30, 360] } as AngleBoundSpec);
            // Ventana del tapón J1: ancho: 12  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR: puente (jumper) y cabecera de 2 pines)
            annotation { "Name" : "Ventana del tapon J1: ancho [PENDIENTE DE MEDIR]" }
            isLength(definition.j1Ancho, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            // Ventana del tapón J1: alto: 8  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Ventana del tapon J1: alto [PENDIENTE DE MEDIR]" }
            isLength(definition.j1Alto, { (millimeter) : [0, 8, 200] } as LengthBoundSpec);
            // Ventana J1: altura del centro: 100  (SUPUESTO)
            annotation { "Name" : "Ventana J1: altura del centro [supuesto]" }
            isLength(definition.j1Z, { (millimeter) : [0, 100, 200] } as LengthBoundSpec);
            // Ventana J1: ángulo: -30  (SUPUESTO. Junto a la placa B)
            annotation { "Name" : "Ventana J1: angulo [supuesto]" }
            isAngle(definition.j1Angulo, { (degree) : [-360, -30, 360] } as AngleBoundSpec);
            // Zumbador: diámetro: 12  (de la especificación o la guía. Zumbador activo de 12 mm)
            annotation { "Name" : "Zumbador: diametro" }
            isLength(definition.buzD, { (millimeter) : [0, 12, 200] } as LengthBoundSpec);
            // Zumbador: alto (solo referencia): 9.5  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Zumbador: alto (solo referencia) [PENDIENTE DE MEDIR]" }
            isLength(definition.buzAlto, { (millimeter) : [0, 9.5, 200] } as LengthBoundSpec);
            // Zumbador: posición x: 0  (SUPUESTO. Detrás de la placa A, colgado de la tapa (a comprobar con la placa real))
            annotation { "Name" : "Zumbador: posicion x [supuesto]" }
            isLength(definition.buzX, { (millimeter) : [-100, 0, 100] } as LengthBoundSpec);
            // Zumbador: posición y: 23.8  (SUPUESTO)
            annotation { "Name" : "Zumbador: posicion y [supuesto]" }
            isLength(definition.buzY, { (millimeter) : [-100, 23.8, 100] } as LengthBoundSpec);
            // Zumbador: altura del aro: 5  (SUPUESTO)
            annotation { "Name" : "Zumbador: altura del aro [supuesto]" }
            isLength(definition.buzAltoSoporte, { (millimeter) : [0, 5, 200] } as LengthBoundSpec);
            // Zumbador: agujero del sonido: 3  (SUPUESTO)
            annotation { "Name" : "Zumbador: agujero del sonido [supuesto]" }
            isLength(definition.buzSonido, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // Interruptor S1: x: -13  (SUPUESTO. Agujero rectangular en la tapa)
            annotation { "Name" : "Interruptor S1: x [supuesto]" }
            isLength(definition.s1X, { (millimeter) : [-100, -13, 100] } as LengthBoundSpec);
            // Interruptor S1: y: -21  (SUPUESTO)
            annotation { "Name" : "Interruptor S1: y [supuesto]" }
            isLength(definition.s1Y, { (millimeter) : [-100, -21, 100] } as LengthBoundSpec);
            // Interruptor S2: x: -3  (SUPUESTO)
            annotation { "Name" : "Interruptor S2: x [supuesto]" }
            isLength(definition.s2X, { (millimeter) : [-100, -3, 100] } as LengthBoundSpec);
            // Interruptor S2: y: -21  (SUPUESTO)
            annotation { "Name" : "Interruptor S2: y [supuesto]" }
            isLength(definition.s2Y, { (millimeter) : [-100, -21, 100] } as LengthBoundSpec);
            // Interruptores: ancho del cuerpo: 9  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR (interruptor deslizante SPDT; solo se sabe que es de panel o placa))
            annotation { "Name" : "Interruptores: ancho del cuerpo [PENDIENTE DE MEDIR]" }
            isLength(definition.swAncho, { (millimeter) : [0, 9, 200] } as LengthBoundSpec);
            // Interruptores: alto del cuerpo: 4  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR)
            annotation { "Name" : "Interruptores: alto del cuerpo [PENDIENTE DE MEDIR]" }
            isLength(definition.swAlto, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            // Diámetro de los LED: 5  (SUPUESTO. Se decide entre 3 y 5 mm)
            annotation { "Name" : "Diametro de los LED [supuesto]" }
            isLength(definition.ledD, { (millimeter) : [0, 5, 200] } as LengthBoundSpec);
            // LED: x del primero: 4  (SUPUESTO. Tres LED (D2, D3, D10) en fila)
            annotation { "Name" : "LED: x del primero [supuesto]" }
            isLength(definition.ledX0, { (millimeter) : [-100, 4, 100] } as LengthBoundSpec);
            // LED: separación: 7  (SUPUESTO)
            annotation { "Name" : "LED: separacion [supuesto]" }
            isLength(definition.ledPaso, { (millimeter) : [0, 7, 200] } as LengthBoundSpec);
            // LED: y: -20  (SUPUESTO)
            annotation { "Name" : "LED: y [supuesto]" }
            isLength(definition.ledY, { (millimeter) : [-100, -20, 100] } as LengthBoundSpec);
            // Paso de la antena: x: -12  (SUPUESTO. Hilo de 0,5 mm² aprox.)
            annotation { "Name" : "Paso de la antena: x [supuesto]" }
            isLength(definition.antenaX, { (millimeter) : [-100, -12, 100] } as LengthBoundSpec);
            // Paso de la antena: y: 22  (SUPUESTO)
            annotation { "Name" : "Paso de la antena: y [supuesto]" }
            isLength(definition.antenaY, { (millimeter) : [-100, 22, 100] } as LengthBoundSpec);
            // Paso de la antena: diámetro: 3  (PENDIENTE DE MEDIR (valor supuesto). PENDIENTE DE MEDIR (cable))
            annotation { "Name" : "Paso de la antena: diametro [PENDIENTE DE MEDIR]" }
            isLength(definition.antenaDiam, { (millimeter) : [0, 3, 200] } as LengthBoundSpec);
            // Paso de la cuerda: x: 12  (SUPUESTO. Cuerda del paracaídas a la que se sujeta la antena)
            annotation { "Name" : "Paso de la cuerda: x [supuesto]" }
            isLength(definition.cuerdaX, { (millimeter) : [-100, 12, 100] } as LengthBoundSpec);
            // Paso de la cuerda: y: 22  (SUPUESTO. Anclaje de la cuerda en el cuerpo: PENDIENTE)
            annotation { "Name" : "Paso de la cuerda: y [supuesto]" }
            isLength(definition.cuerdaY, { (millimeter) : [-100, 22, 100] } as LengthBoundSpec);
            // Paso de la cuerda: diámetro: 4  (SUPUESTO. Cuerda de 1,5 a 2 mm)
            annotation { "Name" : "Paso de la cuerda: diametro [supuesto]" }
            isLength(definition.cuerdaDiam, { (millimeter) : [0, 4, 200] } as LengthBoundSpec);
            // Enganche (ojal): ancho: 16  (SUPUESTO. Posición y forma del enganche: PENDIENTE; R7 (50 N) sin calcular)
            annotation { "Name" : "Enganche (ojal): ancho [supuesto]" }
            isLength(definition.ojalAncho, { (millimeter) : [0, 16, 200] } as LengthBoundSpec);
            // Enganche (ojal): fondo: 8  (SUPUESTO)
            annotation { "Name" : "Enganche (ojal): fondo [supuesto]" }
            isLength(definition.ojalFondo, { (millimeter) : [0, 8, 200] } as LengthBoundSpec);
            // Enganche (ojal): altura sobre la tapa: 10  (SUPUESTO. No cuenta para los 115 mm (R1))
            annotation { "Name" : "Enganche (ojal): altura sobre la tapa [supuesto]" }
            isLength(definition.ojalAlto, { (millimeter) : [0, 10, 200] } as LengthBoundSpec);
            // Enganche (ojal): diámetro del agujero: 5.5  (SUPUESTO. Para el mosquetón)
            annotation { "Name" : "Enganche (ojal): diametro del agujero [supuesto]" }
            isLength(definition.ojalDiam, { (millimeter) : [0, 5.5, 200] } as LengthBoundSpec);
            // Tope del contacto superior de la celda: diámetro: 10  (SUPUESTO. Bajo la tapa superior)
            annotation { "Name" : "Tope del contacto superior de la celda: diametro [supuesto]" }
            isLength(definition.bosContactoCelda, { (millimeter) : [0, 10, 200] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Comprobacion", "Collapsed By Default" : true }
        {
            // Mostrar componentes de referencia y comprobar interferencias: False  (SUPUESTO. Crea cuerpos «REF …» (placas, celda, generador, módulos, anillo, varillas) que NO se imprimen)
            annotation { "Name" : "Mostrar componentes de referencia y comprobar interferencias [supuesto]", "Default" : false }
            definition.mostrarReferencias is boolean;
        }
    }
    {
        var P = aNumeros(definition);
        var informe = crearPiezas(context, id, P);
        reportFeatureInfo(context, id, informe);
    }, DEFECTOS);
