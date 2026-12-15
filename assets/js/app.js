/* Química Magna — comportamiento del sitio. Sin dependencias externas. */
(function () {
  "use strict";
  var QM = window.QM;
  var CLAVE = "qm-cotizacion-v1";

  function esc(t) {
    return String(t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function $(s, r) { return (r || document).querySelector(s); }
  function norm(t) { return String(t).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
  function producto(id) { return QM.productos.find(function (p) { return p.id === id; }); }
  function urlProducto(id) { return "producto-" + id + ".html"; }
  function porDefecto(p) { return p.presentaciones[Math.min(1, p.presentaciones.length - 1)]; }
  function whats(texto) { return "https://wa.me/" + QM.empresa.whatsapp + "?text=" + encodeURIComponent(texto); }
  function etiquetas(p) {
    return '<span class="etqs">' + p.industrias.map(function (k) {
      return '<span class="etq c-' + k + '"><i></i>' + esc(QM.industrias[k].nombre) + "</span>";
    }).join("") + "</span>";
  }

  /* ---------- Aviso de confirmación (visible y leído por lectores de pantalla) ---------- */
  var cajaAviso, relojAviso;
  function aviso(html) {
    if (!cajaAviso) {
      cajaAviso = document.createElement("div");
      cajaAviso.className = "aviso"; cajaAviso.setAttribute("role", "status"); cajaAviso.hidden = true;
      document.body.appendChild(cajaAviso);
    }
    cajaAviso.innerHTML = "<span>" + html + '</span><button type="button" aria-label="Cerrar aviso">×</button>';
    cajaAviso.querySelector("button").onclick = function () { cajaAviso.hidden = true; };
    cajaAviso.hidden = false;
    clearTimeout(relojAviso);
    relojAviso = setTimeout(function () { cajaAviso.hidden = true; }, 8000);
  }
  function avisoAgregado(p) {
    aviso("<strong>" + esc(p.nombre) + '</strong> se agregó a su cotización. <a href="cotizacion.html">Ver mi cotización</a>');
  }

  /* ---------- Lista de cotización (se guarda solo en este navegador) ---------- */
  var memoria = [];
  function leer() {
    var v;
    try { v = JSON.parse(localStorage.getItem(CLAVE) || "null"); } catch (e) { v = null; }
    if (!Array.isArray(v)) v = memoria;
    return v.filter(function (x) { return x && producto(x.id); });
  }
  function guardar(lista) {
    memoria = lista;
    try { localStorage.setItem(CLAVE, JSON.stringify(lista)); } catch (e) { /* sin almacenamiento: queda en memoria */ }
    contador();
  }
  function agregar(id, presentacion, cantidad) {
    var lista = leer();
    var item = lista.find(function (x) { return x.id === id && x.presentacion === presentacion; });
    if (item) item.cantidad += cantidad; else lista.push({ id: id, presentacion: presentacion, cantidad: cantidad });
    guardar(lista);
  }
  function contador() {
    var n = leer().length;
    document.querySelectorAll("[data-contador]").forEach(function (el) { el.textContent = n; el.hidden = n === 0; });
    document.querySelectorAll("[data-contador-sr]").forEach(function (el) {
      el.textContent = n === 0 ? "" : n === 1 ? ", 1 producto" : ", " + n + " productos";
    });
  }
  function textoLista() {
    return leer().map(function (x) { return "- " + producto(x.id).nombre + " · " + x.presentacion + " · " + x.cantidad; }).join("\n");
  }

  /* ---------- Catálogo: primero categorías, luego sus productos ---------- */
  function irA(el) {
    var suave = !(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    try { el.scrollIntoView({ behavior: suave ? "smooth" : "auto", block: "start" }); } catch (e) { el.scrollIntoView(); }
    el.setAttribute("tabindex", "-1");
    try { el.focus({ preventScroll: true }); } catch (e) { /* navegadores viejos */ }
  }
  function catalogo() {
    var cats = $("#categorias"), res = $("#resultados");
    if (!cats || !res) return;
    var params = new URLSearchParams(location.search);
    var f = { q: params.get("q") || "", ind: params.get("industria") || "", pro: params.get("problema") || "", lin: params.get("linea") || "", todos: params.get("todos") === "1" };
    if (!QM.lineas[f.lin]) f.lin = "";
    if (!QM.industrias[f.ind]) f.ind = "";
    if (!QM.problemas[f.pro]) f.pro = "";
    var q = $("#q-catalogo"); q.value = f.q;
    var nombres = Object.keys(QM.lineas);

    function tarjeta(p, enLista) {
      var ya = enLista.indexOf(p.id) >= 0, href = urlProducto(p.id);
      var img = p.foto || (QM.opciones.fotoDeCategoriaEnTarjetas ? QM.lineas[p.linea].img : "");
      return '<article class="prod">' + (img ? '<a class="prod-foto" href="' + href + '" tabindex="-1" aria-hidden="true"><img src="' + esc(img) + '" alt="" loading="lazy" width="400" height="300"></a>' : "") +
        '<div class="prod-txt"><h3><a class="nombre" href="' + href + '">' + esc(p.nombre) + "</a></h3><p>" + esc(p.descripcion) + "</p>" + etiquetas(p) +
        '<div class="prod-acc">' + (ya ? enLaLista : '<button class="btn btn-sec btn-chico" type="button" data-agregar="' + p.id + '">Agregar<span class="sr"> ' + esc(p.nombre) + " a mi cotización</span></button>") +
        '<a class="ver" href="' + href + '">Ver ficha<span class="sr"> de ' + esc(p.nombre) + '</span> <span aria-hidden="true">→</span></a></div></div></article>';
    }
    var enLaLista = '<a class="btn btn-chico btn-lista" href="cotizacion.html"><span aria-hidden="true">✓</span> En su lista</a>';

    function pintarCategorias() {
      cats.innerHTML = nombres.map(function (n) {
        var c = QM.lineas[n], num = QM.productos.filter(function (p) { return p.linea === n; }).length;
        return '<button type="button" class="cat" data-linea="' + esc(n) + '" aria-pressed="' + (f.lin === n ? "true" : "false") + '">' +
          '<img src="' + esc(c.img) + '" alt="" loading="lazy" width="400" height="300"><span class="cat-nombre">' + esc(n) + '</span><span class="cat-texto">' + esc(c.texto) + '</span><span class="cat-num">' + num + (num === 1 ? " producto" : " productos") + ' <span aria-hidden="true">→</span></span></button>';
      }).join("");
    }
    function pintar(mover) {
      var hay = f.q || f.ind || f.pro || f.lin || f.todos;
      cats.querySelectorAll(".cat").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.linea === f.lin ? "true" : "false"); });
      var u = new URLSearchParams();
      if (f.q) u.set("q", f.q);
      if (f.ind) u.set("industria", f.ind);
      if (f.pro) u.set("problema", f.pro);
      if (f.lin) u.set("linea", f.lin);
      if (f.todos && !f.q && !f.ind && !f.pro && !f.lin) u.set("todos", "1");
      try { history.replaceState(null, "", location.pathname + (u.toString() ? "?" + u : "")); } catch (e) { /* vista previa */ }
      if (!hay) {
        res.innerHTML = '<p class="vacio">Elija una categoría para ver sus productos, o <button type="button" class="enlace" data-todos>vea los ' + QM.productos.length + " productos juntos</button>.</p>";
        return;
      }
      var lista = QM.productos.filter(function (p) {
        if (f.ind && p.industrias.indexOf(f.ind) < 0) return false;
        if (f.pro && p.problemas.indexOf(f.pro) < 0) return false;
        if (f.lin && p.linea !== f.lin) return false;
        if (f.q && norm(p.nombre + " " + p.descripcion + " " + p.linea).indexOf(norm(f.q)) < 0) return false;
        return true;
      });
      var partes = [];
      if (f.lin) partes.push(f.lin);
      if (f.ind) partes.push("Industria " + QM.industrias[f.ind].nombre.toLowerCase());
      if (f.pro) partes.push(QM.problemas[f.pro]);
      if (f.q) partes.push("Búsqueda: “" + f.q + "”");
      var titulo = partes.join(" · ") || "Todos los productos";
      var enLista = leer().map(function (x) { return x.id; });
      res.innerHTML = '<div class="cabeza res-cabeza"><div><h2 id="t-res">' + esc(titulo) + '</h2><p class="nota" id="conteo">' + (lista.length === 1 ? "1 producto" : lista.length + " productos") +
        (f.lin ? ". " + esc(QM.lineas[f.lin].texto) : "") + '</p></div><button type="button" class="btn btn-sec btn-chico" id="limpiar">Ver todas las categorías</button></div>' +
        (lista.length ? '<div class="prods">' + lista.map(function (p) { return tarjeta(p, enLista); }).join("") + "</div>"
          : '<p class="vacio">No encontramos productos. Pruebe con otra palabra o escríbanos por <a href="' + whats("Hola, busco un producto para: " + (f.q || "")) + '">WhatsApp</a> y le ayudamos a encontrarlo.</p>') +
        '<a class="arriba" href="#categorias">↑ Volver a las categorías</a>';
      if (mover) irA($("#t-res"));
    }
    cats.addEventListener("click", function (e) {
      var b = e.target.closest(".cat"); if (!b) return;
      f = { q: "", ind: "", pro: "", lin: b.dataset.linea, todos: false }; q.value = "";
      pintar(true);
    });
    res.addEventListener("click", function (e) {
      if (e.target.closest("#limpiar")) { f = { q: "", ind: "", pro: "", lin: "", todos: false }; q.value = ""; pintar(false); irA($("#t-cat")); return; }
      if (e.target.closest("[data-todos]")) { f.todos = true; pintar(true); return; }
      var b = e.target.closest("[data-agregar]");
      if (b) { var p = producto(b.dataset.agregar); agregar(p.id, porDefecto(p), 1); b.outerHTML = enLaLista; avisoAgregado(p); return; }
      /* Clic en cualquier parte de la tarjeta abre la ficha */
      var art = e.target.closest(".prod"), enlace = art && art.querySelector("a.nombre");
      if (enlace && !e.target.closest("a, button") && !String(window.getSelection && window.getSelection()).length) location.href = enlace.href;
    });
    q.addEventListener("input", function () { f.q = q.value.trim(); pintar(false); });
    $("#form-catalogo").addEventListener("submit", function (e) { e.preventDefault(); f.q = q.value.trim(); pintar(true); });
    pintarCategorias();
    pintar(false);
    if ((f.q || f.ind || f.pro || f.lin) && $("#t-res")) setTimeout(function () { irA($("#t-res")); }, 60);
  }

  /* ---------- Ficha de producto (el contenido ya viene en el HTML) ---------- */
  function ficha() {
    var raiz = $("#ficha");
    if (!raiz) return;
    var p = producto(raiz.dataset.id);
    if (!p) return;
    $("#f-form").addEventListener("submit", function (e) {
      e.preventDefault();
      var pres = (raiz.querySelector("input[name=presentacion]:checked") || {}).value || porDefecto(p);
      var cant = Math.max(1, parseInt($("#f-cant").value, 10) || 1);
      agregar(p.id, pres, cant);
      $("#f-ok").hidden = false;
      avisoAgregado(p);
    });
  }
  /* Enlaces viejos del tipo producto.html?id=... */
  function redirigir() {
    if (!$("#redir-producto")) return;
    var p = null;
    try { p = producto(new URLSearchParams(location.search).get("id")); } catch (e) { p = null; }
    location.replace(p ? urlProducto(p.id) : "productos.html");
  }

  /* ---------- Página Mi cotización ---------- */
  function cotizacion() {
    var cont = $("#lista-cotizacion");
    if (!cont) return;
    function pintar() {
      var lista = leer();
      if (!lista.length) {
        cont.innerHTML = '<p class="vacio">Su lista está vacía. Agregue productos desde el <a href="productos.html">catálogo</a> o describa lo que necesita en el formulario.</p>';
        return;
      }
      cont.innerHTML = lista.map(function (x, i) {
        var p = producto(x.id);
        var ops = p.presentaciones.indexOf(x.presentacion) < 0 ? [x.presentacion].concat(p.presentaciones) : p.presentaciones;
        return '<div class="renglon"><div><strong>' + esc(p.nombre) + '</strong><br><span class="etq">' + esc(p.linea) + "</span></div>" +
          '<label><span class="sr">Presentación de ' + esc(p.nombre) + '</span><select data-i="' + i + '" data-campo="presentacion">' +
          ops.map(function (o) { return "<option" + (o === x.presentacion ? " selected" : "") + ">" + esc(o) + "</option>"; }).join("") + "</select></label>" +
          '<label><span class="sr">Cantidad de ' + esc(p.nombre) + '</span><input type="number" min="1" inputmode="numeric" value="' + x.cantidad + '" data-i="' + i + '" data-campo="cantidad"></label>' +
          '<button type="button" data-quitar="' + i + '">Quitar<span class="sr"> ' + esc(p.nombre) + "</span></button></div>";
      }).join("");
    }
    cont.addEventListener("change", function (e) {
      var t = e.target, i = t.dataset.i; if (i === undefined) return;
      var lista = leer(); if (!lista[i]) return;
      if (t.dataset.campo === "cantidad") { lista[i].cantidad = Math.max(1, parseInt(t.value, 10) || 1); t.value = lista[i].cantidad; }
      else lista[i].presentacion = t.value;
      guardar(lista);
    });
    cont.addEventListener("click", function (e) {
      var b = e.target.closest("[data-quitar]"); if (!b) return;
      var lista = leer(); lista.splice(+b.dataset.quitar, 1); guardar(lista); pintar();
    });
    pintar();
  }

  /* ---------- Formularios ----------
     El sitio es estático: todavía no hay un servidor que reciba el formulario.
     Por eso cada botón dice exactamente lo que hace: abre WhatsApp o el correo con la solicitud ya escrita. */
  function formularios() {
    document.querySelectorAll("form[data-solicitud]").forEach(function (form) {
      var msg = form.querySelector("[data-mensaje]");
      function texto() {
        var d = new FormData(form), lista = textoLista();
        return "Solicitud de cotización\nNombre: " + d.get("nombre") + "\nEmpresa: " + (d.get("empresa") || "") +
          "\nCorreo: " + d.get("correo") + "\nTeléfono: " + (d.get("telefono") || "") + "\nNecesita: " + (d.get("necesidad") || "") +
          "\nDetalles: " + (d.get("detalles") || "") + (lista ? "\nProductos:\n" + lista : "");
      }
      function enviar(canal) {
        if (!form.checkValidity()) {
          form.reportValidity();
          msg.hidden = false; msg.className = "mensaje error completo";
          msg.textContent = "Falta su nombre o un correo válido. Son los dos datos obligatorios.";
          return;
        }
        var t = texto();
        if (canal === "correo") {
          location.href = "mailto:" + QM.empresa.correo + "?subject=" + encodeURIComponent("Solicitud de cotización") + "&body=" + encodeURIComponent(t);
        } else {
          var w = window.open(whats(t), "_blank");
          if (w) { try { w.opener = null; } catch (e) { /* otro origen */ } } else { location.href = whats(t); }
        }
        msg.hidden = false; msg.className = "mensaje completo";
        msg.textContent = canal === "correo"
          ? "Se abrió su correo con la solicitud ya escrita. Solo falta presionar Enviar ahí."
          : "Se abrió WhatsApp con la solicitud ya escrita. Solo falta presionar Enviar ahí.";
      }
      form.addEventListener("submit", function (e) { e.preventDefault(); enviar("whatsapp"); });
      form.querySelectorAll("[data-canal]").forEach(function (b) {
        b.addEventListener("click", function (e) { e.preventDefault(); enviar(b.dataset.canal); });
      });
    });
  }

  /* ---------- Servicios: primero categorías, luego sus tratamientos ---------- */
  function servicios() {
    var cats = document.querySelectorAll("[data-servicio]"), paneles = document.querySelectorAll(".panel-servicio");
    if (!cats.length) return;
    var pista = $("#pista-servicios");
    function abrir(id, mover) {
      var hay = false;
      paneles.forEach(function (p) { p.hidden = p.id !== id; if (p.id === id) hay = true; });
      cats.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.servicio === id && hay ? "true" : "false"); });
      if (pista) pista.hidden = hay;
      if (hay) {
        try { history.replaceState(null, "", "#" + id); } catch (e) { /* vista previa */ }
        if (mover) irA(document.getElementById(id).querySelector("h2"));
      }
    }
    cats.forEach(function (b) { b.addEventListener("click", function () { abrir(b.dataset.servicio, true); }); });
    var inicial = location.hash.replace("#", "");
    abrir(inicial, false);
    if (inicial && document.getElementById(inicial)) setTimeout(function () { irA(document.getElementById(inicial).querySelector("h2")); }, 60);
    window.addEventListener("hashchange", function () { abrir(location.hash.replace("#", ""), true); });
  }

  /* ---------- Formulario prellenado desde un servicio ---------- */
  function prellenar() {
    var p = new URLSearchParams(location.search), serv = p.get("servicio"), tipo = p.get("tipo");
    if (!serv) return;
    document.querySelectorAll("form[data-solicitud]").forEach(function (form) {
      var sel = form.querySelector("[name=necesidad]"), det = form.querySelector("[name=detalles]");
      if (sel && tipo) Array.prototype.forEach.call(sel.options, function (o) { if (o.textContent === tipo) sel.value = o.value; });
      if (det && !det.value) det.value = "Servicio: " + serv + "\n";
    });
  }

  /* ---------- Portada: fotos de fondo que cambian ----------
     El texto no se mueve; solo cambia la foto. Se puede pausar y respeta "reducir movimiento". */
  function portada() {
    var fotos = document.querySelectorAll(".hero-fotos img"), boton = $("#hero-pausa");
    if (fotos.length < 2 || !boton) return;
    var i = 0, reloj = null, pausado = false;
    try { pausado = window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) { pausado = false; }
    function cargar() { fotos.forEach(function (f) { if (f.dataset.src) { f.src = f.dataset.src; f.removeAttribute("data-src"); } }); }
    function siguiente() {
      var n = (i + 1) % fotos.length;
      if (!fotos[n].complete || !fotos[n].naturalWidth) return;
      fotos[i].classList.remove("activa"); fotos[n].classList.add("activa"); i = n;
    }
    function marcha() { clearInterval(reloj); if (!pausado && !document.hidden) reloj = setInterval(siguiente, 6000); }
    function pintar() { boton.textContent = pausado ? "Reanudar fotos" : "Pausar fotos"; boton.setAttribute("aria-pressed", pausado ? "true" : "false"); }
    boton.hidden = false;
    boton.addEventListener("click", function () { pausado = !pausado; pintar(); marcha(); });
    document.addEventListener("visibilitychange", marcha);
    if (document.readyState === "complete") cargar(); else window.addEventListener("load", cargar);
    pintar(); marcha();
  }

  /* ---------- Buscador del encabezado ---------- */
  function buscador() {
    document.querySelectorAll("form.buscador").forEach(function (f) {
      f.addEventListener("submit", function (e) {
        e.preventDefault();
        var v = f.querySelector("input").value.trim();
        location.href = "productos.html" + (v ? "?q=" + encodeURIComponent(v) : "");
      });
    });
  }

  /* ---------- Versiones de color (solo en la versión de prueba) ---------- */
  function temas() {
    var botones = document.querySelectorAll(".temas-sel button");
    if (!botones.length) return;
    var guarda = true;
    function actual() { return document.documentElement.getAttribute("data-tema") || "blanco"; }
    function marcar() { botones.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.tema === actual() ? "true" : "false"); }); }
    function enlaces() {
      /* Si el navegador no deja guardar la elección, se lleva en la dirección de cada enlace interno */
      document.querySelectorAll('a[href]').forEach(function (a) {
        var h = a.getAttribute("href");
        if (!/^[a-z0-9-]+\.html/.test(h)) return;
        var partes = h.split("#"), base = partes[0].replace(/([?&])tema=[a-z]*&?/, "$1").replace(/[?&]$/, "");
        a.setAttribute("href", base + (base.indexOf("?") >= 0 ? "&" : "?") + "tema=" + actual() + (partes[1] ? "#" + partes[1] : ""));
      });
    }
    botones.forEach(function (b) {
      b.addEventListener("click", function () {
        var t = b.dataset.tema;
        if (t === "blanco") document.documentElement.removeAttribute("data-tema"); else document.documentElement.setAttribute("data-tema", t);
        try { localStorage.setItem("qm-tema", t); } catch (e) { guarda = false; }
        if (!guarda) enlaces();
        marcar();
      });
    });
    try { localStorage.setItem("qm-prueba", "1"); localStorage.removeItem("qm-prueba"); } catch (e) { guarda = false; }
    if (!guarda && actual() !== "blanco") enlaces();
    marcar();
  }

  contador(); buscador(); portada(); catalogo(); servicios(); ficha(); redirigir(); cotizacion(); formularios(); prellenar(); temas();
  window.addEventListener("pageshow", contador);
})();
