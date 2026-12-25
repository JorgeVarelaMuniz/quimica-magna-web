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
  /* Cantidad siempre entera, de 1 a 9999, se escriba lo que se escriba */
  function cantidadDe(v) { return Math.min(9999, Math.max(1, parseInt(v, 10) || 1)); }
  function whats(texto) { return "https://wa.me/" + QM.empresa.whatsapp + "?text=" + encodeURIComponent(texto); }
  /* En la página de una industria no se repite esa industria en cada renglón */
  function etiquetas(p, omitir) {
    var dentro = p.industrias.filter(function (k) { return k !== omitir; }).map(function (k) {
      return '<span class="etq c-' + k + '"><i></i>' + esc(QM.industrias[k].nombre) + "</span>";
    }).join("") + (p.biodegradable ? '<span class="etq bio">Biodegradable</span>' : "");
    return dentro ? '<span class="etqs">' + dentro + "</span>" : "";
  }
  /* Producto sin foto: dibujo del envase en que se entrega, en el mismo lugar que la foto */
  function icono(p) {
    var pres = p.presentaciones || [];
    return p.linea === "Aerosoles" ? "aerosol" : pres.some(function (x) { return x.indexOf("Saco") >= 0; }) ? "saco" : "porron";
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
  /* Litros de cada presentación (galón 4 L, porrón 20 L…); no aplica a lo que se vende por kilo o por pieza */
  function litros(p, pres) { return (!p.sinLitros && QM.capacidades && QM.capacidades[pres]) || ""; }
  function presTxt(p, pres) { var l = litros(p, pres); return l ? pres + " (" + l + ")" : pres; }
  function opcionPres(p, x) {
    var l = litros(p, x);
    return '<label><input type="radio" name="presentacion" value="' + esc(x) + '"><span><b>' + esc(x) + "</b>" + (l ? "<small>" + esc(l) + "</small>" : "") + "</span></label>";
  }
  /* Cantidad dicha como la diría una persona: "2 tambos de 200 L", "1 galón de 4 L", "12 piezas" */
  var UNIDADES = QM.unidades || {};
  /* "Cantidad (cajas)", "Cantidad (sacos)", "Cantidad (galones)" cuando el producto tiene una sola presentación */
  function rotuloCantidad(p) { var u = p.presentaciones.length < 2 && UNIDADES[p.presentaciones[0]]; return u ? "Cantidad (" + u[u.length - 1] + ")" : "Cantidad"; }
  function cuanto(p, pres, n) {
    var u = UNIDADES[pres], l = litros(p, pres);
    return u ? n + " " + u[n === 1 ? 0 : 1] + (l ? " de " + l : "") : n + " × " + pres;
  }
  function avisoAgregado(p, presentacion, cantidad) {
    aviso("Se agregó a su cotización: <strong>" + esc(p.nombre) + "</strong>, " + esc(cuanto(p, presentacion, cantidad)) + '. <a href="cotizacion.html">Ver mi cotización</a>');
  }

  /* ---------- Lista de cotización (se guarda solo en este navegador) ---------- */
  var memoria = [];
  function leer() {
    var v;
    try { v = JSON.parse(localStorage.getItem(CLAVE) || "null"); } catch (e) { v = null; }
    if (!Array.isArray(v)) v = memoria;
    return v.filter(function (x) { return x && producto(x.id) && typeof x.presentacion === "string"; })
      .map(function (x) {
        var ops = producto(x.id).presentaciones;
        return { id: x.id, presentacion: ops.length === 1 && ops.indexOf(x.presentacion) < 0 ? ops[0] : x.presentacion, cantidad: cantidadDe(x.cantidad) };
      });
  }
  function guardar(lista) {
    memoria = lista;
    try { localStorage.setItem(CLAVE, JSON.stringify(lista)); } catch (e) { /* sin almacenamiento: queda en memoria */ }
    contador();
  }
  function agregar(id, presentacion, cantidad) {
    var lista = leer();
    var item = lista.find(function (x) { return x.id === id && x.presentacion === presentacion; });
    if (item) item.cantidad = cantidadDe(item.cantidad + cantidad); else lista.push({ id: id, presentacion: presentacion, cantidad: cantidadDe(cantidad) });
    guardar(lista);
  }
  function contador() {
    var n = leer().length;
    document.querySelectorAll("[data-contador]").forEach(function (el) {
      /* el número "late" una vez cuando sube: confirma que el producto sí se agregó */
      var antes = Number(el.textContent) || 0;
      el.textContent = n; el.hidden = n === 0;
      if (n > antes && el.dataset.listo) { el.classList.remove("latido"); void el.offsetWidth; el.classList.add("latido"); }
      el.dataset.listo = "1";
    });
    document.querySelectorAll("[data-contador-sr]").forEach(function (el) {
      el.textContent = n === 0 ? "" : n === 1 ? ", 1 producto" : ", " + n + " productos";
    });
  }
  function textoLista() {
    return leer().map(function (x) { return "- " + producto(x.id).nombre + ": " + cuanto(producto(x.id), x.presentacion, x.cantidad); }).join("\n");
  }

  /* ---------- Catálogo: primero categorías, luego sus productos ---------- */
  function catalogo() {
    var cats = $("#categorias"), res = $("#resultados"), zona = $("#catalogo");
    if (!cats || !res) return;
    var params = new URLSearchParams(location.search);
    var f = { q: params.get("q") || "", ind: params.get("industria") || "", lin: params.get("linea") || "", todos: params.get("todos") === "1" };
    /* Enlaces viejos con el nombre anterior de la categoría siguen funcionando */
    var ANTES = { "Químicos para agua": "Químicos para tratamiento de agua", "Línea de transportes": "Cuidado automotriz",
      "Refrigerantes y antioxidantes": "Refrigerantes de corte y antioxidantes", "Ácidos y decapantes": "Ácidos y desoxidantes" };
    if (ANTES[f.lin]) f.lin = ANTES[f.lin];
    /* Página propia de una categoría o industria: ya viene escrita en el HTML y aquí solo se toma su filtro */
    /* Vale aunque la dirección traiga otros datos (por ejemplo, los que agregan Facebook o Google al compartir un enlace) */
    var conFiltro = ["q", "industria", "linea", "todos"].some(function (k) { return params.has(k); });
    if (!conFiltro && zona) { f.lin = zona.dataset.linea || ""; f.ind = zona.dataset.industria || ""; }
    if (!QM.lineas[f.lin]) f.lin = "";
    if (!QM.industrias[f.ind]) f.ind = "";
    /* Enlaces viejos (productos.html?linea=…): se va a la página propia de esa categoría o industria */
    var suya = !f.q && !f.todos && (!f.lin !== !f.ind) && (QM.paginas || {})[f.lin ? "l:" + f.lin : "i:" + f.ind];
    if (conFiltro && suya) { location.replace(suya[0]); return; }
    /* Sin búsqueda se regresa a lo propio de la página: su categoría, su industria o las categorías de Productos */
    function inicial() { return { q: "", ind: (zona && zona.dataset.industria) || "", lin: (zona && zona.dataset.linea) || "", todos: false }; }
    var q = $(".buscador input"); q.value = f.q;
    var nombres = Object.keys(QM.lineas);
    var enLaLista = '<a class="btn btn-chico btn-lista" href="cotizacion.html"><span aria-hidden="true">✓</span> En su lista</a>';

    /* Búsqueda: todas las palabras deben aparecer, en cualquier orden; sin acentos y aceptando plural o singular */
    /* No cuentan las que no distinguen a un producto de otro ("quita óxido", "químicos para alberca") */
    var VACIAS = ["de", "del", "la", "el", "los", "las", "para", "con", "en", "y", "o", "un", "una", "que", "por", "quita", "quitar", "eliminar", "producto", "productos", "quimico", "quimicos", "industrial", "industriales"];
    /* Solo letras y números, para que "TCA-3" y "tca 3", o "WD-40" y "wd40", sean lo mismo */
    function limpio(t) { return norm(t).replace(/\bwd[\s-]*40\b/g, "wd40").replace(/\bnom[\s-]*(\d{3})/g, "nom$1").replace(/[^a-z0-9]+/g, " ").trim(); }
    function palabras(consulta) {
      var t = limpio(consulta).split(/\s+/).filter(function (x) { return x && VACIAS.indexOf(x) < 0; });
      return t.length ? t : limpio(consulta).split(/\s+/).filter(Boolean);
    }
    function raizDe(t) { return t.length > 4 ? t.replace(/(es|s)$/, "") : t; }
    /* Cada palabra puede aparecer tal cual, en singular, o como alguno de sus sinónimos (datos.json → sinonimos) */
    function variantes(t) {
      var s = (QM.sinonimos || {})[t] || (QM.sinonimos || {})[raizDe(t)] || [];
      return [t, raizDe(t)].concat(s);
    }
    var TEXTOS = {};
    function textoDe(p) {
      return TEXTOS[p.id] || (TEXTOS[p.id] = " " + limpio(p.nombre + " " + p.descripcion + " " + p.linea + " " + (p.tambienEn || []).join(" ") + " " + p.industrias.map(function (k) { return QM.industrias[k].nombre; }).join(" ")) + " ");
    }
    /* La palabra vale si empieza igual que una del producto: "gel" no es "anticongelante" ni "ductos" es "productos".
       Las de tres letras o menos deben ser la palabra completa. Con "dentro" también vale a media palabra. */
    function tiene(texto, v, dentro) {
      return dentro ? texto.indexOf(v) >= 0 : texto.indexOf(" " + v + (v.length <= 3 ? " " : "")) >= 0;
    }
    function cuantasTiene(p, consulta, dentro) {
      var texto = textoDe(p);
      return palabras(consulta).filter(function (t) { return variantes(t).some(function (v) { return tiene(texto, v, dentro && v.length > 4); }); }).length;
    }
    function buscarEn(consulta) {
      var n = palabras(consulta).length, junto = limpio(consulta).replace(/ /g, "");
      var con = function (dentro) { return QM.productos.filter(function (p) { return cuantasTiene(p, consulta, dentro) === n || (junto.length > 3 && limpio(p.nombre).replace(/ /g, "").indexOf(junto) === 0); }); };
      var a = con(false);
      return a.length || serviciosDe(consulta).length ? a : con(true);
    }
    /* Ningún producto tiene todas las palabras: los que tienen más de ellas */
    function parecidos(consulta) {
      var t = palabras(consulta).filter(function (x) { return x !== "agua" && x !== "aguas"; }), c = t.join(" ");
      if (palabras(consulta).length < 2 || !t.length) return [];
      var x = QM.productos.map(function (p) { return [cuantasTiene(p, c, false), p]; }), max = Math.max.apply(null, x.map(function (y) { return y[0]; }));
      if (!max) return [];
      var l = x.filter(function (y) { return y[0] === max; }).map(function (y) { return y[1]; });
      /* Si son demasiados no ayudan: solo los que llevan la palabra en el nombre */
      return l.length <= 15 ? l : l.filter(function (p) { var n = " " + limpio(p.nombre) + " "; return t.some(function (w) { return n.indexOf(" " + raizDe(w)) >= 0; }); });
    }
    /* Preguntas que no son un producto (precio, envío, hoja de seguridad…): se contestan en Preguntas frecuentes */
    var DUDAS = /^(precios?|costos?|cuanto|envios?|paqueteria|entregas?|horarios?|hds|msds|seguridad|presentacion(es)?|tambos?|porron(es)?|contenedor(es)?|galon(es)?|garrafas?|cubetas?|totes?|litros?|certificado|iso|repse)$/;
    function esDuda(consulta) { return palabras(consulta).some(function (t) { return DUDAS.test(t); }); }
    /* Datos de la empresa (teléfono, dirección, factura…): están en Contacto */
    var DATOS = /^(telefonos?|celular|whatsapp|correos?|email|mail|contacto|ubicacion|direccion|domicilio|mapa|sucursal(es)?|facturas?|facturacion|creditos?|pagos?|cotizar|cotizacion(es)?|presupuestos?)$/;
    function esDato(consulta) { var t = palabras(consulta); return t.length > 0 && t.some(function (x) { return DATOS.test(x); }); }
    /* Errores de dedo: si una palabra no existe en el catálogo, se busca la más parecida (una letra de diferencia
       en palabras cortas, dos en las largas) y se muestran esos resultados, diciendo qué se corrigió */
    function distancia(a, b, max) {
      if (Math.abs(a.length - b.length) > max) return max + 1;
      var ant = [], i, j;
      for (j = 0; j <= b.length; j++) ant[j] = j;
      for (i = 1; i <= a.length; i++) {
        var act = [i], minimo = i;
        for (j = 1; j <= b.length; j++) {
          var c = Math.min(ant[j] + 1, act[j - 1] + 1, ant[j - 1] + (a.charAt(i - 1) === b.charAt(j - 1) ? 0 : 1));
          if (i > 1 && j > 1 && a.charAt(i - 1) === b.charAt(j - 2) && a.charAt(i - 2) === b.charAt(j - 1)) c = Math.min(c, ant2[j - 2] + 1); /* letras volteadas */
          act[j] = c; if (c < minimo) minimo = c;
        }
        if (minimo > max) return max + 1;
        var ant2 = ant; ant = act;
      }
      return ant[b.length];
    }
    /* Como suena: para quien escribe "zera", "ocsido", "champu" o "quimica" con k. Se compara el sonido, no las letras */
    function suena(t) {
      return t.replace(/sh/g, "ch").replace(/oo/g, "u").replace(/ph/g, "f").replace(/qu/g, "k").replace(/cs|cc/g, "x").replace(/c([ei])/g, "s$1").replace(/c(?!h)/g, "k").replace(/z/g, "s").replace(/v/g, "b")
        .replace(/g([ei])/g, "j$1").replace(/ll/g, "y").replace(/(^|[^c])h/g, "$1").replace(/(.)\1/g, "$1");
    }
    var VOCABULARIO = null;
    function vocabulario() {
      if (VOCABULARIO) return VOCABULARIO;
      var v = {};
      QM.productos.forEach(function (p) { norm(p.nombre + " " + p.descripcion + " " + p.linea).split(/[^a-z0-9]+/).forEach(function (w) { if (w.length > 3) v[w] = 1; }); });
      (QM.servicios || []).forEach(function (sv) { norm(sv.palabras).split(/[^a-z0-9]+/).forEach(function (w) { if (w.length > 3) v[w] = 1; }); });
      (QM.detalles || []).forEach(function (d) { norm(d.palabras).split(" ").forEach(function (w) { if (w.length > 4) v[w] = 1; }); });
      Object.keys(QM.sinonimos || {}).forEach(function (w) { v[w] = 1; });
      return (VOCABULARIO = Object.keys(v));
    }
    /* En palabras cortas, cambiar una letra por otra suele dar otra palabra ("casa" no es "capa"): ahí solo valen
       una letra de más, una de menos o dos volteadas */
    function cerca(a, b, max) {
      var d = distancia(a, b, max);
      return d === 1 && a.length === b.length && a.length <= 5 && a.split("").sort().join("") !== b.split("").sort().join("") ? max + 1 : d;
    }
    function existe(t) { return buscarEn(t).length > 0 || serviciosDe(t).length > 0; }
    function corregir(consulta) {
      var cambio = false;
      var salida = palabras(consulta).map(function (t) {
        if (t.length < 4 || existe(t)) return t;
        var limite = t.length >= 8 ? 2 : 1, mejor = null, md = limite + 1;
        var ts = suena(t);
        vocabulario().forEach(function (w) { if (VACIAS.indexOf(w) >= 0) return; var ws = suena(w); if (ws.charAt(0) !== ts.charAt(0)) return; var d = ts === ws ? 0 : Math.max(1, Math.min(cerca(t, w, limite), t.length > 5 ? distancia(ts, ws, limite) : limite + 1)); if (d < md) { md = d; mejor = w; } });
        if (mejor) { cambio = true; return mejor; }
        return t;
      });
      return cambio ? salida.join(" ") : null;
    }
    /* Si lo que se busca es un servicio (pavonado, galvanizado, laboratorio…), se ofrece el enlace */
    function serviciosDe(consulta) {
      var t = palabras(consulta);
      /* Si el servicio tiene página propia (pavonado, galvanizado, análisis de agua…), se manda directo a ella */
      var propios = (QM.detalles || []).filter(function (d) {
        var w = norm(d.palabras).split(" ");
        return t.some(function (x) { return x.length > 3 && w.some(function (y) { return y.indexOf(x) === 0 || y === x; }); });
      });
      if (propios.length) return propios;
      var tiene = function (texto) { return t.every(function (x) { return x.length > 3 && (" " + norm(texto)).indexOf(" " + raizDe(x)) >= 0; }); };
      var todos = (QM.servicios || []).filter(function (sv) { return tiene(sv.palabras); });
      /* Si las palabras están en el nombre de un servicio, ese es el que se busca */
      var porNombre = todos.filter(function (sv) { return tiene(sv.nombre); });
      return porNombre.length ? porNombre : todos;
    }
    /* Quien busca un servicio (zincado, pavonado, análisis de agua…) lo ve como resultado, con su foto y su texto */
    function filaServicio(x) {
      var pieza = x.img.indexOf("/serv/") >= 0;
      return '<article class="prod con-foto"><a class="prod-foto" href="' + x.pagina + '" tabindex="-1" aria-hidden="true"><img class="' + (pieza ? "entera" : "escena") + '" src="' + esc(x.img) + '" alt="" width="160" height="160"></a>' +
        '<div class="prod-txt"><h3><a class="nombre" href="' + x.pagina + '">' + esc(x.nombre) + "</a></h3><p>" + esc(x.texto) + "</p></div>" +
        '<div class="prod-acc"><a class="btn btn-sec btn-chico" href="' + x.pagina + '">Ver servicio<span class="sr">: ' + esc(x.nombre) + "</span></a></div></article>";
    }
    function fila(p, enLista, h, sinEtiquetas, omitir) {
      var ya = enLista.indexOf(p.id) >= 0, href = urlProducto(p.id);
      var img = p.mini || p.foto || (QM.opciones.fotoDeCategoriaEnTarjetas ? QM.lineas[p.linea].img : "");  /* en la lista, la miniatura */
      return '<article class="prod con-foto">' +
        (img ? '<a class="prod-foto" href="' + href + '" tabindex="-1" aria-hidden="true"><img class="entera" src="' + esc(img) + '" alt="" loading="lazy" width="160" height="160"></a>' : '<a class="prod-foto icono i-' + icono(p) + '" href="' + href + '" tabindex="-1" aria-hidden="true"></a>') +
        '<div class="prod-txt"><' + h + '><a class="nombre" href="' + href + '">' + esc(p.nombre) + "</a></" + h + "><p>" + esc(p.descripcion) + "</p>" + (sinEtiquetas ? "" : etiquetas(p, omitir)) + "</div>" +
        '<div class="prod-acc">' + (ya ? enLaLista : '<button class="btn btn-sec btn-chico" type="button" data-agregar="' + p.id + '">Agregar a cotización<span class="sr">: ' + esc(p.nombre) + "</span></button>") +
        "</div></article>";
    }
    function listaHtml(lista, enLista, h, omitir) {
      /* El orden es el de datos.json: primero lo que más se busca en cada categoría, tenga foto o no.
         Todos llevan imagen: su foto o, mientras no la haya, el dibujo de su envase */
      /* Si todos llevan exactamente la misma etiqueta, repetirla en cada renglón no aporta nada */
      var clave = function (p) { return p.industrias.filter(function (k) { return k !== omitir; }).join(",") + (p.biodegradable ? "+bio" : ""); };
      var iguales = lista.length > 1 && lista.every(function (p) { return clave(p) === clave(lista[0]); });
      return '<div class="prods fotos">' + lista.map(function (p) { return fila(p, enLista, h, iguales, omitir); }).join("") + "</div>";
    }
    /* El menú marca Productos o Servicios según lo que se esté mostrando */
    function marcarMenu(cual) {
      document.querySelectorAll('.nav a[href="productos.html"], .nav a[href="servicios.html"]').forEach(function (a) { if (a.getAttribute("href") === cual) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    }
    function pintar() {
      marcarMenu("productos.html");
      var hay = f.q || f.ind || f.lin || f.todos;
      cats.querySelectorAll(".cat").forEach(function (b) { b.setAttribute("aria-current", b.dataset.linea === f.lin ? "true" : "false"); });
      var u = new URLSearchParams();
      if (f.q) u.set("q", f.q);
      if (f.ind) u.set("industria", f.ind);
      if (f.lin) u.set("linea", f.lin);
      if (f.todos && !f.q && !f.ind && !f.lin) u.set("todos", "1");
      /* Una categoría o una industria sola tiene su propia dirección y su propio título; lo demás es productos.html con su filtro */
      var pag = QM.paginas || {}, sola = !f.q && !f.todos;
      var propia = sola && f.lin && !f.ind ? pag["l:" + f.lin] : sola && f.ind && !f.lin ? pag["i:" + f.ind] : null;
      var base = pag[""] || ["productos.html", document.title];
      try { history.replaceState(null, "", propia ? propia[0] : base[0] + (u.toString() ? "?" + u : "")); } catch (e) { /* vista previa */ }
      document.title = propia ? propia[1] : base[1];
      var h1 = document.getElementById("t-pagina");
      if (h1 && base[2]) h1.textContent = propia ? propia[2] : base[2];
      ["ruta", "t-entrada", "t-afin", "t-entrega"].forEach(function (id) { var e = document.getElementById(id); if (e) e.hidden = !propia; });
      if (zona) zona.classList.toggle("propia", !!propia);
      var tc = document.getElementById("t-cat"); if (tc) tc.textContent = propia && f.lin ? "Otras categorías" : "Elija una categoría";
      res.hidden = !hay;
      if (zona) { zona.classList.toggle("buscando", !!f.q); zona.classList.remove("sin-resultados"); }
      if (!hay) { res.innerHTML = ""; return; }
      var lista = (f.q ? buscarEn(f.q) : QM.productos).filter(function (p) {
        if (f.ind && p.industrias.indexOf(f.ind) < 0) return false;
        if (f.lin && p.linea !== f.lin && (p.tambienEn || []).indexOf(f.lin) < 0) return false;
        return true;
      });
      /* Una categoría con orden propio (porque muestra productos de otra) se ordena igual que su página */
      var ordenLinea = f.lin && !f.q && !f.ind && QM.lineas[f.lin].orden;
      if (ordenLinea) lista.sort(function (a, b) { return ordenLinea.indexOf(a.id) - ordenLinea.indexOf(b.id); });
      /* Sin resultados: se intenta con la palabra más parecida del catálogo */
      var buscado = f.q, corregido = "", soloParecidos = false, dato = f.q && esDato(f.q), duda = f.q && (dato || esDuda(f.q));
      if (dato && palabras(f.q).every(function (t) { return DATOS.test(t); })) lista = [];
      if (f.q && !lista.length && !duda && !serviciosDe(f.q).length) {
        var c = corregir(f.q);
        if (c) {
          var otra = buscarEn(c);
          if (otra.length || serviciosDe(c).length) { lista = otra; buscado = c; corregido = c; }
        }
        if (!lista.length && !corregido) { lista = parecidos(f.q); soloParecidos = lista.length > 0; }
      }
      /* Primero los productos que llevan la palabra en el nombre */
      if (f.q) {
        var enNombre = function (p) { var n = norm(p.nombre); return palabras(buscado).some(function (t) { return (" " + n).indexOf(" " + raizDe(t)) >= 0; }) ? 0 : 1; };
        lista = lista.map(function (p, i) { return [enNombre(p), i, p]; }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; });
      }
      var enLista = leer().map(function (x) { return x.id; });
      var conteo = lista.length === 1 ? "1 producto" : lista.length + " productos";
      var titulo, cuerpo;
      if (f.q) {
        /* Al buscar, los resultados ocupan el lugar de las categorías: se ven en cuanto se escribe */
        titulo = "Resultados para “" + buscado + "”";
        var sv = serviciosDe(buscado);
        var aviso = corregido ? '<p class="tambien corregido">No encontramos “' + esc(f.q) + '”. Le mostramos los resultados de “' + esc(corregido) + '”.</p>' : "";
        if (soloParecidos) aviso = '<p class="tambien corregido">Ningún producto tiene todas esas palabras. Estos son los más parecidos.</p>';
        if (dato) aviso += '<p class="tambien">Vea <a href="contacto.html">Contacto</a>: teléfonos, WhatsApp, correo, dirección y horario.</p>';
        else if (duda) aviso += '<p class="tambien">Vea <a href="preguntas-frecuentes.html">Preguntas frecuentes</a>: precios, presentaciones, envíos, hojas de seguridad y horario.</p>';
        /* Solo hay servicio: se muestra como resultado, sin decir "0 productos" ni "No encontramos" */
        var soloServicio = !lista.length && !duda && sv.length > 0;
        if (soloServicio) { conteo = sv.length === 1 ? "1 servicio" : sv.length + " servicios"; if (h1) h1.textContent = "Servicios"; marcarMenu("servicios.html"); }
        var enServicios = aviso + (sv.length ? '<p class="tambien">En Servicios: ' + sv.map(function (x) { return '<a href="' + x.pagina + '">' + esc(x.nombre) + "</a>"; }).join(" · ") + "</p>" : "");
        if (lista.length) cuerpo = enServicios + listaHtml(lista, enLista, "h3");
        else if (soloServicio) cuerpo = aviso + '<div class="prods fotos servs">' + sv.map(filaServicio).join("") + "</div>";
        else {
          if (zona) zona.classList.add("sin-resultados");
          cuerpo = enServicios + (duda ? "" : '<p class="vacio">No encontramos productos con esas palabras. Revise la ortografía, pruebe con otra palabra o elija una categoría. También puede <a href="' + whats("Hola, busco un producto para: " + f.q) + '">preguntarnos por WhatsApp</a>.</p>');
        }
        res.innerHTML = '<div class="cabeza res-cabeza"><div><h2 id="t-res">' + esc(titulo) + '</h2>' + (duda && !lista.length ? "" : '<p class="nota" id="conteo">' + conteo + "</p>") + '</div><button type="button" class="btn btn-sec btn-chico" id="quitar-busqueda">Quitar búsqueda</button></div>' + cuerpo;
      } else {
        titulo = f.lin || (f.ind ? "Industria " + QM.industrias[f.ind].nombre.toLowerCase() : "Todos los productos");
        var ng = 0, vista = f.ind + "|" + f.todos;
        if (vista !== vistaGrupos) { vistaGrupos = vista; abiertos = leerAbiertos(vista); }
        if (f.lin) {
          /* Categorías emparentadas: quien busca en una suele necesitar algo de la otra */
          var tb = (QM.lineas[f.lin].tambien || []).filter(function (x) { return (QM.paginas || {})["l:" + x]; });
          cuerpo = (tb.length ? '<p class="tambien vea">Vea también: ' + tb.map(function (x) { return '<a href="' + QM.paginas["l:" + x][0] + '">' + esc(x) + "</a>"; }).join(" · ") + "</p>" : "") + listaHtml(lista, enLista, "h3");
        }
        else {
          /* Por industria o todos: agrupados por categoría, como en el catálogo impreso */
          var conProductos = nombres.filter(function (n) { return lista.some(function (p) { return p.linea === n; }); });
          cuerpo = nombres.map(function (n) {
            var g = lista.filter(function (p) { return p.linea === n; });
            if (!g.length) return "";
            /* Las categorías empiezan cerradas para ver de un vistazo qué hay; con una sola, se abre sola.
               Lo que la persona abrió se recuerda, para que al volver con Atrás lo encuentre igual. */
            var id = "g-" + (++ng), cerrado = conProductos.length > 1 && !abiertos[n];
            return '<h3 class="grupo-t"><button type="button" data-grupo="' + esc(n) + '" aria-expanded="' + (cerrado ? "false" : "true") + '" aria-controls="' + id + '">' +
              '<span class="grupo-f"><b>' + esc(n) + "</b> <span class=\"g-ver\">Ver " + g.length + (g.length === 1 ? " producto" : " productos") + '</span><span class="g-cerrar">Cerrar</span><i aria-hidden="true"></i></span></button></h3>' +
              '<div class="grupo-c" id="' + id + '"' + (cerrado ? ' hidden="until-found"' : "") + ">" + listaHtml(g, enLista, "h4", f.ind) + "</div>";
          }).join("");
        }
        var nuevo = '<div class="cabeza res-cabeza"><div><h2 id="t-res"' + (propia ? ' class="sr"' : "") + ">" + esc(titulo) + '</h2><p class="nota" id="conteo">' + conteo +
          "</p></div></div>" + cuerpo + (propia ? "" : '<a class="arriba" href="#categorias">↑ Volver a las categorías</a>');
        /* La página de una categoría o de una industria ya trae su lista escrita. Si es la misma, no se vuelve a pintar:
           lo que ya se ve no parpadea, las fotos no se piden otra vez y la página termina de cargar antes.
           La comparación se hace en un <template>, que no descarga imágenes. */
        var prueba = document.createElement("template");
        prueba.innerHTML = nuevo;
        if (prueba.innerHTML !== res.innerHTML) res.innerHTML = nuevo;
      }
    }
    var abiertos = {}, vistaGrupos = "";
    function leerAbiertos(vista) {
      try { var x = JSON.parse(sessionStorage.getItem("qm-abiertos:" + vista) || "{}"); return x && typeof x === "object" ? x : {}; } catch (e) { return {}; }
    }
    function ponerGrupo(b, abrir) {
      b.setAttribute("aria-expanded", abrir ? "true" : "false");
      var c = document.getElementById(b.getAttribute("aria-controls"));
      if (abrir) c.removeAttribute("hidden"); else c.setAttribute("hidden", "until-found");
      if (abrir) abiertos[b.dataset.grupo] = true; else delete abiertos[b.dataset.grupo];
      try { sessionStorage.setItem("qm-abiertos:" + vistaGrupos, JSON.stringify(abiertos)); } catch (e) { /* sin almacenamiento */ }
    }
    /* Con Ctrl+F el navegador encuentra productos de una categoría cerrada y la abre: se marca como abierta */
    res.addEventListener("beforematch", function (e) {
      var c = e.target.closest && e.target.closest(".grupo-c"); if (!c) return;
      var b = res.querySelector('[aria-controls="' + c.id + '"]'); if (b) ponerGrupo(b, true);
    });
    res.addEventListener("click", function (e) {
      var gb = e.target.closest("[data-grupo]");
      if (gb) { ponerGrupo(gb, gb.getAttribute("aria-expanded") !== "true"); return; }
      if (e.target.closest("#quitar-busqueda")) { q.value = ""; f = inicial(); pintar(); q.focus(); return; }
      var b = e.target.closest("[data-agregar]");
      if (b) {
        var p = producto(b.dataset.agregar), art0 = b.closest(".prod");
        /* Con una sola presentación (aerosol, por pieza) no se elige presentación, pero sí se pregunta la cantidad */
        var una = p.presentaciones.length < 2;
        res.querySelectorAll(".elegir").forEach(function (x) { cerrarElegir(x); });
        b.hidden = true;
        art0.insertAdjacentHTML("beforeend", '<form class="elegir' + (una ? " una" : "") + '" data-elegir="' + p.id + '" novalidate>' +
          (una ? '<p class="una-pres">Presentación: <b>' + esc(p.presentaciones[0]) + "</b></p>"
            : '<fieldset class="grupo"><legend>Elija la presentación<span class="sr"> de ' + esc(p.nombre) + '</span></legend><div class="presentaciones">' +
              p.presentaciones.map(function (x) { return opcionPres(p, x); }).join("") + "</div></fieldset>") +
          '<label class="campo corto">' + rotuloCantidad(p) + '<input type="number" name="cantidad" min="1" max="9999" value="1" inputmode="numeric"></label>' +
          '<button class="btn btn-chico" type="submit">Agregar</button><button class="enlace" type="button" data-cancelar>Cancelar</button></form>');
        var primero = art0.querySelector(".elegir input"); if (primero) { primero.focus(); if (una && primero.select) primero.select(); }
        return;
      }
      var c = e.target.closest("[data-cancelar]");
      if (c) { cerrarElegir(c.closest(".elegir")); return; }
      /* Clic en cualquier parte del renglón abre el producto */
      var art = e.target.closest(".prod"), enlace = art && art.querySelector("a.nombre");
      if (enlace && !e.target.closest("a, button, form") && !String(window.getSelection && window.getSelection()).length) location.href = enlace.href;
    });
    function cerrarElegir(form) {
      var art = form.closest(".prod"), b = art.querySelector("[data-agregar]");
      form.remove(); if (b) { b.hidden = false; }
    }
    res.addEventListener("submit", function (e) {
      var form = e.target.closest(".elegir"); if (!form) return;
      e.preventDefault();
      var p = producto(form.dataset.elegir), pres = form.querySelector("input[name=presentacion]:checked"), grupo = form.querySelector(".grupo");
      var viejo = form.querySelector(".error-campo"); if (viejo) viejo.remove();
      if (!grupo) pres = { value: p.presentaciones[0] };
      if (!pres) {
        grupo.insertAdjacentHTML("beforeend", '<p class="error-campo" role="alert">Elija una presentación.</p>');
        form.querySelector("input[name=presentacion]").focus(); return;
      }
      var cant = cantidadDe(form.querySelector("[name=cantidad]").value), art = form.closest(".prod"), b = art.querySelector("[data-agregar]");
      agregar(p.id, pres.value, cant);
      form.remove(); if (b) b.outerHTML = enLaLista;
      avisoAgregado(p, pres.value, cant);
    });
    function buscar() { var t = q.value.trim(); f = t ? { q: t, ind: "", lin: "", todos: false } : inicial(); pintar(); }
    q.addEventListener("input", function () { buscar(); if (f.q && window.scrollY > 120) window.scrollTo(0, 0); });
    q.form.addEventListener("submit", function (e) { e.preventDefault(); buscar(); if (f.q) { window.scrollTo(0, 0); q.blur(); } });
    pintar();
  }

  /* ---------- Ficha de producto (el contenido ya viene en el HTML) ---------- */
  function ficha() {
    var raiz = $("#ficha");
    if (!raiz) return;
    var p = producto(raiz.dataset.id);
    if (!p) return;
    $("#f-form").addEventListener("submit", function (e) {
      e.preventDefault();
      var grupo = $("#f-pres"), marcada = raiz.querySelector("input[name=presentacion]:checked");
      var viejo = grupo && grupo.querySelector(".error-campo"); if (viejo) viejo.remove();
      if (grupo && !marcada) {
        grupo.insertAdjacentHTML("beforeend", '<p class="error-campo" role="alert">Elija una presentación.</p>');
        $("#f-ok").hidden = true; grupo.querySelector("input").focus(); return;
      }
      var pres = marcada ? marcada.value : p.presentaciones[0];
      var cant = cantidadDe($("#f-cant").value); $("#f-cant").value = cant;
      agregar(p.id, pres, cant);
      $("#f-ok").innerHTML = "Agregado: " + esc(cuanto(p, pres, cant)) + '. <a href="cotizacion.html">Ver mi cotización</a>';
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
    function pintar(preguntar) {
      var lista = leer();
      /* La pista de “Comentarios” cambia según haya o no productos en la lista */
      var ayuda = document.querySelector("form[data-con-lista] .ayuda");
      if (ayuda) ayuda.textContent = lista.length ? "Por ejemplo: para qué lo va a usar o a qué ciudad se envía." : "Escriba qué producto busca, cuánto necesita o qué problema quiere resolver.";
      if (!lista.length) {
        cont.innerHTML = '<p class="vacio">Su lista está vacía. Agregue productos desde el catálogo o describa lo que necesita en “Comentarios”.</p>' +
          '<p><a class="btn btn-sec" href="productos.html">Ver productos</a></p>';
        return;
      }
      cont.innerHTML = '<div class="lista-cot">' + lista.map(function (x, i) {
        var p = producto(x.id);
        var ops = p.presentaciones.indexOf(x.presentacion) < 0 ? [x.presentacion].concat(p.presentaciones) : p.presentaciones;
        /* Con una sola presentación no hay nada que elegir: se muestra como dato */
        var pres = ops.length > 1
          ? '<label><span>Presentación<span class="sr"> de ' + esc(p.nombre) + '</span></span><select data-i="' + i + '" data-campo="presentacion">' +
            ops.map(function (o) { return '<option value="' + esc(o) + '"' + (o === x.presentacion ? " selected" : "") + ">" + esc(presTxt(p, o)) + "</option>"; }).join("") + "</select></label>"
          : '<div class="dato"><span>Presentación</span><b>' + esc(presTxt(p, x.presentacion)) + "</b></div>";
        return '<div class="renglon"><div><strong><a href="' + urlProducto(p.id) + '">' + esc(p.nombre) + '</a></strong><br><span class="etq">' + esc(p.linea) + "</span></div>" + pres +
          '<label><span>' + rotuloCantidad(p) + '<span class="sr"> de ' + esc(p.nombre) + '</span></span><input type="number" min="1" max="9999" inputmode="numeric" value="' + x.cantidad + '" data-i="' + i + '" data-campo="cantidad"></label>' +
          '<button type="button" data-quitar="' + i + '">Quitar<span class="sr"> ' + esc(p.nombre) + "</span></button></div>";
      }).join("") + "</div>" +
        (preguntar
          ? '<p class="lista-pie"><span>¿Quitar los ' + lista.length + ' productos de la lista?</span><button type="button" class="enlace peligro" data-vaciar="si">Sí, vaciar</button><button type="button" class="enlace" data-vaciar="no">No</button></p>'
          : '<p class="lista-pie"><a href="productos.html">Agregar más productos</a><button type="button" class="enlace" data-vaciar="preguntar">Vaciar lista</button></p>');
    }
    cont.addEventListener("change", function (e) {
      var t = e.target, i = t.dataset.i; if (i === undefined) return;
      var lista = leer(); if (!lista[i]) return;
      if (t.dataset.campo === "cantidad") { lista[i].cantidad = cantidadDe(t.value); t.value = lista[i].cantidad; }
      else lista[i].presentacion = t.value;
      guardar(lista);
    });
    cont.addEventListener("click", function (e) {
      var v = e.target.closest("[data-vaciar]");
      if (v) { if (v.dataset.vaciar === "si") guardar([]); pintar(v.dataset.vaciar === "preguntar"); return; }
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
      /* El mensaje sale escrito como lo escribiría el cliente: saludo, lo que pide, su comentario y su firma.
         Lo manda desde su propio WhatsApp o correo, así que no debe parecer un formulario. */
      function unRenglon(v) { return String(v || "").replace(/\s+/g, " ").trim(); }
      function texto() {
        var d = new FormData(form), lista = form.hasAttribute("data-con-lista") ? textoLista() : "";
        var nombre = unRenglon(d.get("nombre")), empresa = unRenglon(d.get("empresa")), necesidad = unRenglon(d.get("necesidad"));
        /* El comentario conserva sus renglones, pero sin huecos ni espacios al final */
        var det = String(d.get("detalles") || "").replace(/\r\n?/g, "\n").split("\n").map(function (x) { return x.replace(/\s+$/, ""); }).join("\n").replace(/\n{3,}/g, "\n\n").trim();
        var r = [lista ? "Hola, quiero cotizar lo siguiente:\n" + lista
          : necesidad ? "Hola, busco información sobre " + necesidad.charAt(0).toLowerCase() + necesidad.slice(1) + "."
          : "Hola, quiero una cotización."];
        if (det) r.push(det);
        r.push(nombre + (empresa ? "\n" + empresa : ""));
        return r.join("\n\n");
      }
      function asunto() {
        var d = new FormData(form), quien = unRenglon(d.get("empresa")) || unRenglon(d.get("nombre"));
        return "Solicitud de cotización" + (quien ? " - " + quien : "");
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
        var nombre = form.querySelector("[name=nombre]");
        limpiar(nombre);
        if (!nombre.value.trim()) { marcar(nombre, "Escriba su nombre."); nombre.focus(); return false; }
        return true;
      }
      form.addEventListener("input", function (e) { if (e.target.getAttribute && e.target.getAttribute("aria-invalid")) limpiar(e.target); });
      /* Envío directo al correo de ventas, sin depender del programa de correo del cliente.
         Solo existe cuando el sitio tiene la clave del servicio de formularios (QM.empresa.claveFormulario). */
      function enviarDirecto(t) {
        var c = form.querySelector("[name=contacto]"), trampa = form.querySelector("[name=botcheck]");
        limpiar(c);
        var v = c.value.replace(/\s+/g, " ").trim();
        var esCorreo = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v), digitos = v.replace(/\D/g, "").length;
        if (!esCorreo && digitos < 10) {
          marcar(c, v ? "Escriba un correo completo o un teléfono de 10 dígitos." : "Escriba su correo o teléfono para poder responderle.");
          c.focus(); msg.hidden = true; return;
        }
        if (trampa && trampa.checked) return; /* casilla invisible: solo la marcan los programas de spam */
        var datos = { access_key: QM.empresa.claveFormulario, subject: asunto(), name: unRenglon(new FormData(form).get("nombre")), contacto: v, message: t + "\n\nContacto: " + v, botcheck: "" };
        if (esCorreo) datos.email = v; /* así ventas responde con "Responder" */
        var botones = form.querySelectorAll(".botones button"), bc = form.querySelector("[data-canal=correo]"), rotulo = bc.textContent;
        botones.forEach(function (b) { b.disabled = true; }); bc.textContent = "Enviando…";
        function fin(ok) {
          botones.forEach(function (b) { b.disabled = false; }); bc.textContent = rotulo;
          ultimo = t; msg.hidden = false;
          msg.className = "mensaje completo" + (ok ? "" : " error");
          msg.innerHTML = ok
            ? "<p>Su solicitud se envió a " + esc(QM.empresa.correo) + ". Le responderemos a " + esc(v) + " en menos de 24 horas, en días hábiles.</p>"
            : '<p>No pudimos enviar su solicitud desde aquí.</p><p class="plan-b"><button type="button" class="enlace" data-copiar>Copie su solicitud</button> y envíela al WhatsApp ' +
              esc(QM.empresa.whatsappTexto) + " o a " + esc(QM.empresa.correo) + ".</p>";
        }
        fetch("https://api.web3forms.com/submit", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(datos) })
          .then(function (r) { return r.json().then(function (j) { return r.ok && j && j.success === true; }, function () { return false; }); })
          .catch(function () { return false; })
          .then(fin);
      }
      /* Qué decir después de abrir WhatsApp o el correo. No hay forma de saber si de verdad se abrieron:
         se dice qué falta y se deja un plan B a la vista */
      function avisar(donde, larga, otroCorreo) {
        msg.hidden = false; msg.className = "mensaje completo";
        var otro = otroCorreo ? ' <button type="button" class="enlace" data-elegir-correo>Elegir otro correo</button>.' : "";
        msg.innerHTML = larga
          ? "<p>Su solicitud es larga y no cabe ya escrita. Se abrió " + donde + ': <button type="button" class="enlace" data-copiar>copie su solicitud</button>, péguela ahí y presione Enviar.</p>' +
            '<p class="plan-b">También puede enviarla al WhatsApp ' + esc(QM.empresa.whatsappTexto) + " o a " + esc(QM.empresa.correo) + "." + otro + "</p>"
          : "<p>Se abrió " + donde + " con la solicitud ya escrita. Solo falta presionar Enviar ahí.</p>" +
            '<p class="plan-b">¿No se abrió? <button type="button" class="enlace" data-copiar>Copie su solicitud</button> y envíela al WhatsApp ' +
            esc(QM.empresa.whatsappTexto) + " o a " + esc(QM.empresa.correo) + "." + otro + "</p>";
      }
      /* Correo: en computadora mucha gente usa Gmail u Outlook en el navegador y no tiene un programa de correo
         configurado (el enlace mailto abriría una ventana vacía). Por eso se pregunta con cuál quiere enviarla. */
      function elegirCorreo() {
        msg.hidden = false; msg.className = "mensaje completo elegir-correo";
        msg.innerHTML = "<p>¿Con qué correo quiere enviarla?</p>" +
          '<div class="botones"><button type="button" class="btn btn-sec" data-correo="gmail">Gmail</button>' +
          '<button type="button" class="btn btn-sec" data-correo="outlook">Outlook o Hotmail (personal)</button>' +
          '<button type="button" class="btn btn-sec" data-correo="empresa">Outlook del trabajo (Microsoft 365)</button>' +
          '<button type="button" class="btn btn-sec" data-correo="yahoo">Yahoo</button>' +
          /* iCloud no tiene enlace para redactar en su página; en las Mac se usa la app Mail, que sí lo admite */
          (enMac ? '<button type="button" class="btn btn-sec" data-correo="app">Mail de Apple (iCloud)</button>' : "") + "</div>" +
          '<p class="plan-b">Se abre con la solicitud ya escrita para ' + esc(QM.empresa.correo) + ". Solo falta presionar Enviar ahí.</p>" +
          '<p class="plan-b">¿Usa otro correo? <button type="button" class="enlace" data-copiar>Copie su solicitud</button> y envíela a ' + esc(QM.empresa.correo) + ".</p>";
        var b = msg.querySelector("[data-correo]"); if (b) b.focus();
      }
      function abrirCorreo(cual) {
        var t = ultimo, larga = encodeURIComponent(t).length > (cual === "app" ? 1700 : 6000);
        var para = encodeURIComponent(QM.empresa.correo), a = encodeURIComponent(asunto()), c = larga ? "" : encodeURIComponent(t);
        if (cual === "app") location.href = "mailto:" + QM.empresa.correo + "?subject=" + a + (larga ? "" : "&body=" + c);
        else {
          /* Direcciones de "redactar" de cada servicio; Gmail llama "su" al asunto */
          var base = { gmail: "https://mail.google.com/mail/?view=cm&fs=1&to=", outlook: "https://outlook.live.com/mail/0/deeplink/compose?to=",
                       empresa: "https://outlook.office.com/mail/deeplink/compose?to=", yahoo: "https://compose.mail.yahoo.com/?to=" }[cual];
          var url = base + para + (cual === "gmail" ? "&su=" : "&subject=") + a + (larga ? "" : "&body=" + c);
          /* Se abre en una pestaña normal (la ventana chica aparte se probó y confundía más) */
          var w = window.open(url, "_blank");
          if (w) { try { w.opener = null; } catch (e) { /* otro origen */ } } else { location.href = url; }
        }
        avisar({ gmail: "Gmail en otra pestaña", outlook: "Outlook en otra pestaña", empresa: "Outlook en otra pestaña", yahoo: "Yahoo en otra pestaña", app: "su programa de correo" }[cual], larga, !celular);
      }
      var enMac = /Mac/i.test(navigator.platform || "") && !("ontouchend" in document);
      var celular = !!(window.matchMedia && window.matchMedia("(hover: none) and (pointer: coarse)").matches);
      function enviar(canal) {
        if (!validar()) { msg.hidden = true; return; }
        var t = texto();
        if (canal === "correo" && QM.empresa.claveFormulario && form.querySelector("[name=contacto]")) { enviarDirecto(t); return; }
        ultimo = t;
        if (canal === "correo") {
          /* En el celular el correo ya está configurado: se abre directo. En computadora se pregunta. */
          if (celular) abrirCorreo("app"); else elegirCorreo();
          return;
        }
        /* Un enlace demasiado largo puede llegar cortado a WhatsApp: entonces se abre el chat en blanco
           y la solicitud completa se pega a mano (el botón de copiar queda a la vista) */
        var larga = encodeURIComponent(t).length > 6000;
        var destino = larga ? "https://wa.me/" + QM.empresa.whatsapp : whats(t);
        var w = window.open(destino, "_blank");
        if (w) { try { w.opener = null; } catch (e) { /* otro origen */ } } else { location.href = destino; }
        avisar("WhatsApp", larga, false);
      }
      var ultimo = "";
      msg.addEventListener("click", function (e) {
        var c = e.target.closest("[data-correo]"); if (c) { abrirCorreo(c.dataset.correo); return; }
        if (e.target.closest("[data-elegir-correo]")) { elegirCorreo(); return; }
        var b = e.target.closest("[data-copiar]"); if (!b) return;
        function aMano() {
          if (msg.querySelector("textarea")) return;
          var ta = document.createElement("textarea"); ta.readOnly = true; ta.value = ultimo; ta.className = "copia"; ta.setAttribute("aria-label", "Su solicitud, para copiar");
          msg.appendChild(ta); ta.focus(); ta.select();
        }
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(ultimo).then(function () { b.textContent = "Solicitud copiada"; }, aMano);
        else aMano();
      });
      form.addEventListener("submit", function (e) { e.preventDefault(); enviar("whatsapp"); });
      form.querySelectorAll("[data-canal]").forEach(function (b) {
        b.addEventListener("click", function (e) { e.preventDefault(); enviar(b.dataset.canal); });
      });
    });
  }

  /* ---------- Servicios: enlaces viejos (servicios.html#superficies) llevan a la página de cada servicio ---------- */
  function servicios() {
    var a = document.querySelector('a[data-servicio="' + location.hash.replace(/[^a-z]/g, "") + '"]');
    if (a) location.replace(a.href);
  }
  if (document.getElementById("categorias-servicio")) window.addEventListener("hashchange", servicios);

  /* ---------- Formulario prellenado desde un servicio ---------- */
  function prellenar() {
    var p = new URLSearchParams(location.search), tipo = p.get("tipo");
    /* La pista del mensaje dice qué conviene escribir según lo que se pide */
    var PISTAS = {
      "Productos químicos": "Por ejemplo: qué producto busca, cuánto necesita o qué quiere limpiar.",
      "Tratamiento de superficies": "Por ejemplo: qué tratamiento (zincado, pavonado…), qué piezas son, de qué material y cuántas.",
      "Limpieza y mantenimiento industrial": "Por ejemplo: qué instalación o equipo es, de qué tamaño y en qué ciudad está.",
      "Tratamiento de aguas y análisis de laboratorio": "Por ejemplo: qué equipo o sistema tiene, o qué análisis necesita."
    };
    document.querySelectorAll("form[data-solicitud]").forEach(function (form) {
      var sel = form.querySelector("[name=necesidad]"), ayuda = form.querySelector(".ayuda");
      if (!sel) return;
      if (tipo) Array.prototype.forEach.call(sel.options, function (o) { if (o.textContent === tipo) sel.value = o.value; });
      function pista() { if (ayuda && PISTAS[sel.value]) ayuda.textContent = PISTAS[sel.value]; }
      sel.addEventListener("change", pista);
      pista();
    });
  }

  /* ---------- Buscador del encabezado ---------- */
  function buscador() {
    if ($("#categorias")) return; /* en Productos el buscador filtra ahí mismo */
    document.querySelectorAll("form.buscador").forEach(function (f) {
      f.addEventListener("submit", function (e) {
        e.preventDefault();
        var v = f.querySelector("input").value.trim();
        location.href = ($(".buscador").getAttribute("action") || "productos.html") + (v ? "?q=" + encodeURIComponent(v) : "");
      });
    });
  }

  document.addEventListener("change", function (e) {
    if (e.target.name !== "presentacion") return;
    var g = e.target.closest(".grupo, #f-pres"), v = g && g.querySelector(".error-campo"); if (v) v.remove();
  });
  /* El botón de WhatsApp se aparta mientras taparía la franja de datos del inicio o algún texto o enlace del pie */
  function flotante() {
    var w = $(".whats-flotante");
    if (!w) return;
    /* Lo que no debe quedar tapado: la franja de datos del inicio y los textos y enlaces del pie */
    var zonas = Array.prototype.filter.call(document.querySelectorAll(".datos dl > div, .pie a, .pie span, .pie p, .pie h2, .pie h3"), function (z) { return !w.contains(z) && z !== w; });
    if (!zonas.length) return;
    /* En computadora el letrero completo solo se ve al llegar; al bajar, o si taparía texto, queda el puro círculo en la orilla */
    function textos() { return document.querySelectorAll("main p, main h1, main h2, main h3, main h4, main a, main button, main li, main dt, main dd, main th, main td, main input, main select, main textarea"); }
    function encima(r, l) { return Array.prototype.some.call(l, function (z) { var q = z.getBoundingClientRect(); return q.width && r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top; }); }
    var pendiente = false;
    function revisar() {
      pendiente = false;
      w.classList.remove("apartado");
      if (window.scrollY > 120) w.classList.add("corto");
      else { w.classList.remove("corto"); if (encima(w.getBoundingClientRect(), textos())) w.classList.add("corto"); }
      if (encima(w.getBoundingClientRect(), zonas) && document.activeElement !== w) w.classList.add("apartado");
    }
    function pedir() { if (!pendiente) { pendiente = true; requestAnimationFrame(revisar); } }
    window.addEventListener("scroll", pedir, { passive: true });
    window.addEventListener("resize", pedir);
    window.addEventListener("load", pedir);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(pedir);
    if (window.ResizeObserver) new ResizeObserver(pedir).observe(document.body);
    revisar();
  }
  flotante();
  contador(); buscador(); catalogo(); servicios(); ficha(); redirigir(); cotizacion(); formularios(); prellenar();  window.addEventListener("pageshow", contador);
})();
