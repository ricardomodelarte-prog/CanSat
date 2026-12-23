FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// CanSat Newton_CanSat: piezas de PRUEBA de holguras. No vuelan: se imprimen antes que el cuerpo entero.
// Operación personalizada «CanSatPrueba»: 4 cuerpos con nombre, color y material PLA.
//   1. Anillo del cuerpo: diámetro y pared reales, con 4 agujeros para tornillo M3.
//   2. Tapón escalonado: el borde de la tapa con 4 diámetros, uno por holgura.
//   3. Ranuras para la placa perforada: 4 anchos.
//   4. Alojamientos de la celda 18650: 4 diámetros.
// Marcas: 1, 2, 3 o 4 muescas (ranuras en el tapón, puntos en las ranuras de la placa) = holgura 1, 2, 3 o 4.
// La holgura es POR LADO en tapón, placa y celda, igual que en «CanSatPiezas». En el agujero M3 se suma al diámetro.
// Etiquetas solo en ASCII. Cada parámetro lleva su valor por defecto en su intervalo y tiene que coincidir con DEFECTOS.

const DEFECTOS = {
    "hol1" : 0.1 * millimeter,
    "hol2" : 0.2 * millimeter,
    "hol3" : 0.3 * millimeter,
    "hol4" : 0.4 * millimeter,
    "diamExt" : 66 * millimeter,
    "diamInt" : 63.6 * millimeter,
    "altoAnillo" : 10 * millimeter,
    "diamM3" : 3 * millimeter,
    "altoEscalon" : 3 * millimeter,
    "paredTapon" : 1.2 * millimeter,
    "grosorPlaca" : 1.6 * millimeter,
    "altoGuia" : 6 * millimeter,
    "grosorGuia" : 1.6 * millimeter,
    "largoGuia" : 12 * millimeter,
    "celdaD" : 18 * millimeter,
    "paredCelda" : 1.2 * millimeter,
    "altoCelda" : 5 * millimeter
};

function V(x is number, y is number, z is number) returns Vector
{
    return vector(x, y, z) * millimeter;
}

function cuerpos(id is Id) returns Query
{
    return qCreatedBy(id, EntityType.BODY);
}

function caja(context is Context, id is Id, x0 is number, x1 is number, y0 is number, y1 is number, z0 is number, z1 is number)
{
    fCuboid(context, id, { "corner1" : V(x0, y0, z0), "corner2" : V(x1, y1, z1) });
}

function cil(context is Context, id is Id, cx is number, cy is number, r is number, z0 is number, z1 is number)
{
    fCylinder(context, id, { "bottomCenter" : V(cx, cy, z0), "topCenter" : V(cx, cy, z1), "radius" : r * millimeter });
}

function unir(context is Context, id is Id, q is Query)
{
    opBoolean(context, id, { "tools" : q, "operationType" : BooleanOperationType.UNION });
}

function restar(context is Context, id is Id, objetivo is Query, herramientas is Query)
{
    opBoolean(context, id, { "tools" : herramientas, "targets" : objetivo, "operationType" : BooleanOperationType.SUBTRACTION });
}

// Caja con el eje x en dirección radial, girada un ángulo (en grados) alrededor de un eje vertical en (cx, cy).
function cajaRadial(context is Context, id is Id, cx is number, cy is number, ang is number, r0 is number, r1 is number, ancho is number, z0 is number, z1 is number)
{
    caja(context, id + "c", cx + r0, cx + r1, cy - ancho / 2, cy + ancho / 2, z0, z1);
    opTransform(context, id + "g", { "bodies" : cuerpos(id + "c"), "transform" : rotationAround(line(V(cx, cy, 0), vector(0, 0, 1)), ang * degree) });
}

function n2(x is number) returns string
{
    return toString(roundToPrecision(x, 2));
}

annotation { "Feature Type Name" : "CanSatPrueba" }
export const cansatPrueba = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Group Name" : "Holguras que se prueban", "Collapsed By Default" : false }
        {
            annotation { "Name" : "Holgura 1 (1 marca)" }
            isLength(definition.hol1, { (millimeter) : [0, 0.1, 2] } as LengthBoundSpec);
            annotation { "Name" : "Holgura 2 (2 marcas)" }
            isLength(definition.hol2, { (millimeter) : [0, 0.2, 2] } as LengthBoundSpec);
            annotation { "Name" : "Holgura 3 (3 marcas)" }
            isLength(definition.hol3, { (millimeter) : [0, 0.3, 2] } as LengthBoundSpec);
            annotation { "Name" : "Holgura 4 (4 marcas)" }
            isLength(definition.hol4, { (millimeter) : [0, 0.4, 2] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Medidas del CanSat", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Diametro exterior del cuerpo" }
            isLength(definition.diamExt, { (millimeter) : [20, 66, 200] } as LengthBoundSpec);
            annotation { "Name" : "Diametro interior del cuerpo" }
            isLength(definition.diamInt, { (millimeter) : [20, 63.6, 200] } as LengthBoundSpec);
            annotation { "Name" : "Diametro nominal del tornillo M3" }
            isLength(definition.diamM3, { (millimeter) : [1, 3, 10] } as LengthBoundSpec);
            annotation { "Name" : "Grosor de la placa perforada" }
            isLength(definition.grosorPlaca, { (millimeter) : [0.5, 1.6, 5] } as LengthBoundSpec);
            annotation { "Name" : "Altura de las guias de la placa" }
            isLength(definition.altoGuia, { (millimeter) : [1, 6, 30] } as LengthBoundSpec);
            annotation { "Name" : "Grosor de los labios de las guias" }
            isLength(definition.grosorGuia, { (millimeter) : [0.4, 1.6, 10] } as LengthBoundSpec);
            annotation { "Name" : "Diametro de la celda 18650 [PENDIENTE DE MEDIR]" }
            isLength(definition.celdaD, { (millimeter) : [5, 18, 40] } as LengthBoundSpec);
            annotation { "Name" : "Pared del alojamiento de la celda" }
            isLength(definition.paredCelda, { (millimeter) : [0.4, 1.2, 5] } as LengthBoundSpec);
        }
        annotation { "Group Name" : "Tamano de las piezas de prueba", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Altura del anillo del cuerpo" }
            isLength(definition.altoAnillo, { (millimeter) : [8, 10, 50] } as LengthBoundSpec);
            annotation { "Name" : "Altura de cada escalon del tapon" }
            isLength(definition.altoEscalon, { (millimeter) : [2, 3, 20] } as LengthBoundSpec);
            annotation { "Name" : "Pared del tapon" }
            isLength(definition.paredTapon, { (millimeter) : [0.8, 1.2, 5] } as LengthBoundSpec);
            annotation { "Name" : "Largo de las guias de la placa" }
            isLength(definition.largoGuia, { (millimeter) : [5, 12, 40] } as LengthBoundSpec);
            annotation { "Name" : "Altura de los alojamientos de la celda" }
            isLength(definition.altoCelda, { (millimeter) : [3, 5, 65] } as LengthBoundSpec);
        }
    }
    {
        var hol = [definition.hol1 / millimeter, definition.hol2 / millimeter, definition.hol3 / millimeter, definition.hol4 / millimeter];
        for (var k = 0; k < 3; k += 1)
        {
            if (hol[k + 1] < hol[k])
                throw regenError("Las holguras tienen que ir de menor a mayor");
        }
        var Re = definition.diamExt / 2 / millimeter;
        var Ri = definition.diamInt / 2 / millimeter;
        if (Ri >= Re)
            throw regenError("El diametro interior tiene que ser menor que el exterior");
        var hA = definition.altoAnillo / millimeter;

        // ---- 1. Anillo del cuerpo, con 4 agujeros M3 y sus muescas en el borde de arriba ----
        var a = id + "anillo";
        cil(context, a + "e", 0, 0, Re, 0, hA);
        cil(context, a + "i", 0, 0, Ri, -1, hA + 1);
        for (var k = 0; k < 4; k += 1)
        {
            var ang = 90 * k;
            var c = cos(ang * degree);
            var s = sin(ang * degree);
            fCylinder(context, a + ("t" ~ toString(k)), { "bottomCenter" : V((Ri - 2) * c, (Ri - 2) * s, hA / 2), "topCenter" : V((Re + 2) * c, (Re + 2) * s, hA / 2),
                        "radius" : (definition.diamM3 / millimeter + hol[k]) / 2 * millimeter });
            for (var m = 0; m <= k; m += 1)
                cajaRadial(context, a + ("m" ~ toString(k) ~ toString(m)), 0, 0, ang + (m - k / 2) * 5, Ri - 2, Re + 2, 1.2, hA - 1, hA + 1);
        }
        restar(context, a + "z", cuerpos(a + "e"), qSubtraction(cuerpos(a), cuerpos(a + "e")));

        // ---- 2. Tapón escalonado: abajo la holgura menor, arriba la mayor ----
        var b = id + "tapon";
        var xb = 2 * Re + 4;
        var hE = definition.altoEscalon / millimeter;
        var pT = definition.paredTapon / millimeter;
        var zB = 0.6;    // base 0,4 mm más estrecha: la primera capa aplastada no estropea la medida
        cil(context, b + "b", xb, 0, Ri - hol[0] - 0.4, 0, zB + 0.1);
        for (var k = 0; k < 4; k += 1)
            cil(context, b + ("e" ~ toString(k)), xb, 0, Ri - hol[k], zB + k * hE, zB + (k + 1) * hE);
        unir(context, b + "u", cuerpos(b));
        var tapon = qUnion(evaluateQuery(context, cuerpos(b)));
        cil(context, b + "i", xb, 0, Ri - hol[3] - pT, -1, zB + 4 * hE + 1);
        for (var k = 0; k < 4; k += 1)
        {
            for (var m = 0; m <= k; m += 1)
                cajaRadial(context, b + ("m" ~ toString(k) ~ toString(m)), xb, 0, m * 7, Ri - 4, Ri + 2, 2, zB + (k + 0.5) * hE - 0.6, zB + (k + 0.5) * hE + 0.6);
        }
        restar(context, b + "z", tapon, qSubtraction(cuerpos(b), tapon));

        // ---- 3. Ranuras de la placa, con puntos en relieve delante de cada una ----
        var g = id + "ranuras";
        var gG = definition.grosorGuia / millimeter;
        var gP = definition.grosorPlaca / millimeter;
        var hG = definition.altoGuia / millimeter;
        var lG = definition.largoGuia / millimeter;
        var zG = 1.2;
        var ancho = 5 * gG + 4 * gP + 2 * (hol[0] + hol[1] + hol[2] + hol[3]);
        var x0 = xb - ancho / 2;
        var y0 = -(lG + 9) / 2;
        caja(context, g + "b", x0, x0 + ancho, y0, y0 + lG + 9, 0, zG);
        var x = x0;
        for (var k = 0; k < 5; k += 1)
        {
            caja(context, g + ("l" ~ toString(k)), x, x + gG, y0 + 9, y0 + 9 + lG, zG - 0.2, zG + hG);
            if (k < 4)
            {
                var w = gP + 2 * hol[k];
                for (var m = 0; m <= k; m += 1)
                    caja(context, g + ("p" ~ toString(k) ~ toString(m)), x + gG + w / 2 - 0.6, x + gG + w / 2 + 0.6, y0 + 0.8 + 2.1 * m, y0 + 2 + 2.1 * m, zG - 0.2, zG + 0.8);
                x += gG + w;
            }
        }
        unir(context, g + "u", cuerpos(g));

        // ---- 4. Alojamientos de la celda, en cuadro, con muescas en el borde de arriba ----
        var d = id + "celda";
        var rC = definition.celdaD / 2 / millimeter;
        var pC = definition.paredCelda / millimeter;
        var hC = definition.altoCelda / millimeter;
        var paso = 2 * (rC + hol[3]) + pC;
        var cen = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
        for (var k = 0; k < 4; k += 1)
            cil(context, d + ("e" ~ toString(k)), cen[k][0] * paso / 2, cen[k][1] * paso / 2, rC + hol[k] + pC, 0, hC);
        unir(context, d + "u", cuerpos(d));
        var celda = qUnion(evaluateQuery(context, cuerpos(d)));
        for (var k = 0; k < 4; k += 1)
        {
            var cx = cen[k][0] * paso / 2;
            var cy = cen[k][1] * paso / 2;
            cil(context, d + ("i" ~ toString(k)), cx, cy, rC + hol[k], -1, hC + 1);
            for (var m = 0; m <= k; m += 1)
                cajaRadial(context, d + ("m" ~ toString(k) ~ toString(m)), cx, cy, 225 + 90 * k + (m - k / 2) * 15, rC - 1, rC + hol[k] + pC + 1, 1.2, hC - 1, hC + 1);
        }
        restar(context, d + "z", celda, qSubtraction(cuerpos(d), celda));

        // ---- Nombre, color, material e informe ----
        var piezas = [["Prueba 1 - Anillo del cuerpo y agujeros M3", a, color(0.2, 0.5, 0.95)], ["Prueba 2 - Tapon escalonado de la tapa", b, color(0.95, 0.55, 0.1)],
            ["Prueba 3 - Ranuras de la placa", g, color(0.1, 0.6, 0.3)], ["Prueba 4 - Alojamientos de la celda", d, color(0.9, 0.4, 0.75)]];
        var t = "Holguras (1 a 4 marcas): " ~ n2(hol[0]) ~ " / " ~ n2(hol[1]) ~ " / " ~ n2(hol[2]) ~ " / " ~ n2(hol[3]) ~ " mm\n";
        var total = 0;
        for (var p in piezas)
        {
            var q = cuerpos(p[1]);
            setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : p[0] });
            setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : p[2] });
            setProperty(context, { "entities" : q, "propertyType" : PropertyType.MATERIAL, "value" : material("PLA", 1240 * kilogram / meter ^ 3) });
            var v = evVolume(context, { "entities" : q }) / (millimeter ^ 3) / 1000;
            var bb = evBox3d(context, { "topology" : q, "tight" : true });
            total += v;
            t = t ~ p[0] ~ ": " ~ toString(size(evaluateQuery(context, q))) ~ " cuerpo, " ~ n2(v) ~ " cm3, " ~ n2(v * 1.24) ~ " g, "
                ~ n2((bb.maxCorner[0] - bb.minCorner[0]) / millimeter) ~ " x " ~ n2((bb.maxCorner[1] - bb.minCorner[1]) / millimeter) ~ " x " ~ n2((bb.maxCorner[2] - bb.minCorner[2]) / millimeter) ~ " mm\n";
        }
        t = t ~ "TOTAL: " ~ n2(total) ~ " cm3, " ~ n2(total * 1.24) ~ " g de PLA macizo";
        println(t);
        reportFeatureInfo(context, id, t);
    }, DEFECTOS);
