/* Versión de color elegida en la franja de prueba. Se carga en <head> para que la página no parpadee.
   También acepta ?tema=hielo | arena | marino | blanco en la dirección, para compartir una versión concreta. */
(function () {
  var validos = ["hielo", "arena", "marino"], t = null, u = null;
  try { u = new URLSearchParams(location.search).get("tema"); } catch (e) { u = null; }
  try {
    if (u !== null) localStorage.setItem("qm-tema", u);
    t = localStorage.getItem("qm-tema");
  } catch (e) { t = u; }
  if (validos.indexOf(t) >= 0) document.documentElement.setAttribute("data-tema", t);
})();
