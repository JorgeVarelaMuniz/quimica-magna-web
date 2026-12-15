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
    }).join("") + (p.biodegradable ? '<span class="etq bio">Biodegradable</span>' : "") + "</span>";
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
  function avisoAgregado(p, presentacion, cantidad) {
    aviso("<strong>" + esc(p.nombre) + "</strong> (" + esc(presentacion) + " × " + cantidad + ') se agregó a su cotización. <a href="cotizacion.html">Ver mi cotización</a>');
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
    var cats = $("#categorias"), res = $("#resultados"), zona = $("#catalogo"), porInd = $(".por-ind");
    if (!cats || !res) return;
    var params = new URLSearchParams(location.search);
    var f = { q: params.get("q") || "", ind: params.get("industria") || "", lin: params.get("linea") || "", todos: params.get("todos") === "1" };
    if (!QM.lineas[f.lin]) f.lin = "";
    if (!QM.industrias[f.ind]) f.ind = "";
    var q = $(".buscador input"); q.value = f.q;
    var nombres = Object.keys(QM.lineas);
    var enLaLista = '<a class="btn btn-chico btn-lista" href="cotizacion.html"><span aria-hidden="true">✓</span> En su lista</a>';

    /* Búsqueda: todas las palabras deben aparecer, en cualquier orden; sin acentos y aceptando plural o singular */
    var VACIAS = ["de", "del", "la", "el", "los", "las", "para", "con", "en", "y", "o", "un", "una", "que", "por"];
    function palabras(consulta) {
      var t = norm(consulta).split(/\s+/).filter(function (x) { return x && VACIAS.indexOf(x) < 0; });
      return t.length ? t : norm(consulta).split(/\s+/).filter(Boolean);
    }
    function raizDe(t) { return t.length > 4 ? t.replace(/(es|s)$/, "") : t; }
    /* Cada palabra puede aparecer tal cual, en singular, o como alguno de sus sinónimos (datos.json → sinonimos) */
    function variantes(t) {
      var s = (QM.sinonimos || {})[t] || (QM.sinonimos || {})[raizDe(t)] || [];
      return [t, raizDe(t)].concat(s);
    }
    function coincide(p, consulta) {
      var texto = norm(p.nombre + " " + p.descripcion + " " + p.linea + " " + p.industrias.map(function (k) { return QM.industrias[k].nombre; }).join(" "));
      return palabras(consulta).every(function (t) { return variantes(t).some(function (v) { return texto.indexOf(v) >= 0; }); });
    }
    /* Si lo que se busca es un servicio (pavonado, galvanizado, laboratorio…), se ofrece el enlace */
    function serviciosDe(consulta) {
      var t = palabras(consulta);
      return (QM.servicios || []).filter(function (sv) {
        var texto = norm(sv.palabras);
        return t.every(function (x) { return x.length > 3 && (texto.indexOf(x) >= 0 || texto.indexOf(raizDe(x)) >= 0); });
      });
    }
    function fila(p, enLista, h, sinEtiquetas) {
      var ya = enLista.indexOf(p.id) >= 0, href = urlProducto(p.id);
      var img = p.foto || (QM.opciones.fotoDeCategoriaEnTarjetas ? QM.lineas[p.linea].img : "");
      return '<article class="prod' + (img ? " con-foto" : "") + '">' +
        (img ? '<a class="prod-foto" href="' + href + '" tabindex="-1" aria-hidden="true"><img class="entera" src="' + esc(img) + '" alt="" loading="lazy" width="160" height="160"></a>' : '<span class="prod-foto vacia"></span>') +
        '<div class="prod-txt"><' + h + '><a class="nombre" href="' + href + '">' + esc(p.nombre) + "</a></" + h + "><p>" + esc(p.descripcion) + "</p>" + (sinEtiquetas ? "" : etiquetas(p)) + "</div>" +
        '<div class="prod-acc">' + (ya ? enLaLista : '<button class="btn btn-sec btn-chico" type="button" data-agregar="' + p.id + '">Agregar<span class="sr"> ' + esc(p.nombre) + " a mi cotización</span></button>") +
        '<a class="ver" href="' + href + '">Ver detalles<span class="sr"> de ' + esc(p.nombre) + '</span> <span aria-hidden="true">→</span></a></div></article>';
    }
    function listaHtml(lista, enLista, h) {
      /* Los que ya tienen foto propia van primero, para que la lista no quede salteada */
      lista = lista.filter(function (p) { return p.foto; }).concat(lista.filter(function (p) { return !p.foto; }));
      var conFotos = lista.some(function (p) { return p.foto; }) || QM.opciones.fotoDeCategoriaEnTarjetas;
      /* Si todos llevan exactamente la misma etiqueta, repetirla en cada renglón no aporta nada */
      var clave = function (p) { return p.industrias.join(",") + (p.biodegradable ? "+bio" : ""); };
      var iguales = lista.length > 1 && lista.every(function (p) { return clave(p) === clave(lista[0]); });
      return '<div class="prods' + (conFotos ? " fotos" : "") + '">' + lista.map(function (p) { return fila(p, enLista, h, iguales); }).join("") + "</div>";
    }
    function pintarCategorias() {
      cats.innerHTML = nombres.map(function (n) {
        var c = QM.lineas[n], num = QM.productos.filter(function (p) { return p.linea === n; }).length;
        return '<button type="button" class="cat" data-linea="' + esc(n) + '" aria-pressed="' + (f.lin === n ? "true" : "false") + '">' +
          '<img' + (c.ajuste === "entera" ? ' class="entera"' : "") + ' src="' + esc(c.img) + '" alt="" loading="lazy" width="400" height="300"><span class="cat-nombre">' + esc(n) + '</span><span class="cat-texto">' + esc(c.texto) + '</span><span class="cat-num">' + num + (num === 1 ? " producto" : " productos") + ' <span aria-hidden="true">→</span></span></button>';
      }).join("");
    }
    function pintar(mover) {
      var hay = f.q || f.ind || f.lin || f.todos;
      cats.querySelectorAll(".cat").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.linea === f.lin ? "true" : "false"); });
      if (porInd) porInd.querySelectorAll("a[data-ind]").forEach(function (x) { if (x.dataset.ind === f.ind) x.setAttribute("aria-current", "true"); else x.removeAttribute("aria-current"); });
      var u = new URLSearchParams();
      if (f.q) u.set("q", f.q);
      if (f.ind) u.set("industria", f.ind);
      if (f.lin) u.set("linea", f.lin);
      if (f.todos && !f.q && !f.ind && !f.lin) u.set("todos", "1");
      try { history.replaceState(null, "", location.pathname + (u.toString() ? "?" + u : "")); } catch (e) { /* vista previa */ }
      res.hidden = !hay;
      if (zona) { zona.classList.toggle("buscando", !!f.q); zona.classList.remove("sin-resultados"); }
      if (!hay) { res.innerHTML = ""; return; }
      var lista = QM.productos.filter(function (p) {
        if (f.ind && p.industrias.indexOf(f.ind) < 0) return false;
        if (f.lin && p.linea !== f.lin) return false;
        if (f.q && !coincide(p, f.q)) return false;
        return true;
      });
      var enLista = leer().map(function (x) { return x.id; });
      var conteo = lista.length === 1 ? "1 producto" : lista.length + " productos";
      var titulo, cuerpo;
      if (f.q) {
        /* Al buscar, los resultados ocupan el lugar de las categorías: se ven en cuanto se escribe */
        titulo = "Resultados para “" + f.q + "”";
        var sv = serviciosDe(f.q);
        var enServicios = sv.length ? '<p class="tambien">En Servicios: ' + sv.map(function (x) { return '<a href="servicios.html#' + x.id + '">' + esc(x.nombre) + "</a>"; }).join(" · ") + "</p>" : "";
        if (lista.length) cuerpo = enServicios + listaHtml(lista, enLista, "h3");
        else {
          if (zona) zona.classList.add("sin-resultados");
          cuerpo = enServicios + '<p class="vacio">No encontramos productos con esas palabras. Revise la ortografía, pruebe con otra palabra o elija una categoría. También puede <a href="' + whats("Hola, busco un producto para: " + f.q) + '">preguntarnos por WhatsApp</a>.</p>';
        }
        res.innerHTML = '<div class="cabeza res-cabeza"><div><h2 id="t-res">' + esc(titulo) + '</h2><p class="nota" id="conteo">' + conteo + '</p></div><button type="button" class="btn btn-sec btn-chico" id="quitar-busqueda">Quitar búsqueda</button></div>' + cuerpo;
      } else {
        titulo = f.lin || (f.ind ? "Industria " + QM.industrias[f.ind].nombre.toLowerCase() : "Todos los productos");
        if (f.lin) cuerpo = listaHtml(lista, enLista, "h3");
        else {
          /* Por industria o todos: agrupados por categoría, como en el catálogo impreso */
          cuerpo = nombres.map(function (n) {
            var g = lista.filter(function (p) { return p.linea === n; });
            return g.length ? '<h3 class="grupo-t">' + esc(n) + ' <span>' + g.length + "</span></h3>" + listaHtml(g, enLista, "h4") : "";
          }).join("");
        }
        /* Aerosoles, químicos para agua y albercas no son de una sola industria: al ver por industria se avisa dónde están */
        var generales = "";
        if (f.ind) {
          var sinInd = nombres.filter(function (n) { return !QM.productos.some(function (p) { return p.linea === n && p.industrias.length; }); });
          if (sinInd.length) generales = '<p class="tambien otras-lineas">Para cualquier industria: ' + sinInd.map(function (n) {
            return '<a href="productos.html?linea=' + encodeURIComponent(n) + '" data-linea="' + esc(n) + '">' + esc(n) + " (" + QM.productos.filter(function (p) { return p.linea === n; }).length + ")</a>";
          }).join(" · ") + "</p>";
        }
        res.innerHTML = '<div class="cabeza res-cabeza"><div><h2 id="t-res">' + esc(titulo) + '</h2><p class="nota" id="conteo">' + conteo +
          (f.lin ? ". " + esc(QM.lineas[f.lin].texto) : "") + '</p></div></div>' + generales + cuerpo + '<a class="arriba" href="#categorias">↑ Volver a las categorías</a>';
      }
      if (mover) irA($("#t-res"));
    }
    /* Industria: botones arriba de las categorías; el mismo botón quita el filtro */
    if (porInd) porInd.addEventListener("click", function (e) {
      var x = e.target.closest("a[data-ind]"); if (!x || e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      var k = x.dataset.ind, quitar = f.ind === k;
      f = { q: "", ind: quitar ? "" : k, lin: "", todos: false }; q.value = "";
      pintar(!quitar);
    });
    cats.addEventListener("click", function (e) {
      var b = e.target.closest(".cat"); if (!b) return;
      f = { q: "", ind: "", lin: b.dataset.linea, todos: false }; q.value = "";
      pintar(true);
    });
    res.addEventListener("click", function (e) {
      var otra = e.target.closest("a[data-linea]");
      if (otra && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); f = { q: "", ind: "", lin: otra.dataset.linea, todos: false }; q.value = ""; pintar(true); return; }
      if (e.target.closest("#quitar-busqueda")) { q.value = ""; f = { q: "", ind: "", lin: "", todos: false }; pintar(false); q.focus(); return; }
      var b = e.target.closest("[data-agregar]");
      if (b) { var p = producto(b.dataset.agregar); agregar(p.id, porDefecto(p), 1); b.outerHTML = enLaLista; avisoAgregado(p, porDefecto(p), 1); return; }
      /* Clic en cualquier parte del renglón abre el producto */
      var art = e.target.closest(".prod"), enlace = art && art.querySelector("a.nombre");
      if (enlace && !e.target.closest("a, button") && !String(window.getSelection && window.getSelection()).length) location.href = enlace.href;
    });
    function buscar(mover) { f = { q: q.value.trim(), ind: "", lin: "", todos: false }; pintar(mover); }
    q.addEventListener("input", function () { buscar(false); if (f.q && window.scrollY > 120) window.scrollTo(0, 0); });
    q.form.addEventListener("submit", function (e) { e.preventDefault(); buscar(false); if (f.q) { window.scrollTo(0, 0); q.blur(); } });
    pintarCategorias();
    pintar(false);
    if ((f.ind || f.lin) && $("#t-res")) setTimeout(function () { irA($("#t-res")); }, 60);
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
      $("#f-ok").innerHTML = "Agregado: " + cant + " × " + esc(pres) + '. <a href="cotizacion.html">Ver mi cotización</a>';
      $("#f-ok").hidden = false;
      try { $("#f-ok").scrollIntoView({ block: "nearest" }); } catch (e2) { /* navegadores viejos */ }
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
        cont.innerHTML = '<p class="vacio">Su lista está vacía. Puede describir lo que necesita en el formulario.</p>';
        return;
      }
      cont.innerHTML = lista.map(function (x, i) {
        var p = producto(x.id);
        var ops = p.presentaciones.indexOf(x.presentacion) < 0 ? [x.presentacion].concat(p.presentaciones) : p.presentaciones;
        return '<div class="renglon"><div><strong>' + esc(p.nombre) + '</strong><br><span class="etq">' + esc(p.linea) + "</span></div>" +
          '<label><span>Presentación<span class="sr"> de ' + esc(p.nombre) + '</span></span><select data-i="' + i + '" data-campo="presentacion">' +
          ops.map(function (o) { return "<option" + (o === x.presentacion ? " selected" : "") + ">" + esc(o) + "</option>"; }).join("") + "</select></label>" +
          '<label><span>Cantidad<span class="sr"> de ' + esc(p.nombre) + '</span></span><input type="number" min="1" inputmode="numeric" value="' + x.cantidad + '" data-i="' + i + '" data-campo="cantidad"></label>' +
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
      function limpiar(campo) {
        var e = campo.parentNode.querySelector(".error-campo"); if (e) e.remove();
        campo.removeAttribute("aria-invalid"); campo.removeAttribute("aria-describedby");
      }
      function marcar(campo, mensaje) {
        limpiar(campo);
        var e = document.createElement("span"); e.className = "error-campo"; e.id = "error-" + campo.name; e.textContent = mensaje;
        campo.setAttribute("aria-invalid", "true"); campo.setAttribute("aria-describedby", e.id);
        campo.insertAdjacentElement("afterend", e);
      }
      function validar() {
        var nombre = form.querySelector("[name=nombre]"), correo = form.querySelector("[name=correo]"), malos = [];
        limpiar(nombre); limpiar(correo);
        if (!nombre.value.trim()) { marcar(nombre, "Escriba su nombre."); malos.push(nombre); }
        if (correo.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(correo.value.trim())) { marcar(correo, "Revise el correo. Debe verse así: nombre@empresa.com"); malos.push(correo); }
        if (malos.length) { malos[0].focus(); return false; }
        return true;
      }
      form.addEventListener("input", function (e) { if (e.target.getAttribute && e.target.getAttribute("aria-invalid")) limpiar(e.target); });
      function enviar(canal) {
        if (!validar()) { msg.hidden = true; return; }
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
    function abrir(id, mover) {
      var hay = false;
      paneles.forEach(function (p) { p.hidden = p.id !== id; if (p.id === id) hay = true; });
      cats.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.servicio === id && hay ? "true" : "false"); });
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
    if ($("#categorias")) return; /* en Productos el buscador filtra ahí mismo */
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
