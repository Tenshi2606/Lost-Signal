// Las piezas de una libreria (ADR-130) son bloques aparte en el juego: las pruebas la ven entera, como un solo bloque.
module.exports = function (proj) {
  const PIEZA = '// [pieza de ';
  (function w(l) { let ant = null; for (let i = 0; i < l.length; i++) { const e = l[i]; if (e.events) w(e.events); if (!e.inlineCode) continue;
    if (e.inlineCode[0].startsWith(PIEZA)) { if (!ant) throw Error('pieza sin su libreria delante: ' + e.inlineCode[0]); ant.inlineCode = ant.inlineCode.concat(e.inlineCode); l.splice(i--, 1); } else ant = e; } })(proj.externalEvents.flatMap(function (x) { return [{ events: x.events }]; }));
  return proj;
};
