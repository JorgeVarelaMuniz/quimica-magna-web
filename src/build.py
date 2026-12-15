#!/usr/bin/env python3
"""Genera las páginas HTML estáticas del sitio de Química Magna.

Uso:  python3 src/build.py
Las plantillas comunes (encabezado y pie) viven aquí; cada página es un bloque de HTML.
El resultado son archivos .html planos en la raíz del proyecto, listos para cualquier hosting.
Regla: nada de style="..." en el HTML. Todo estilo va en assets/css/styles.css (lo exige la política de seguridad).
"""
import html as _html
import json
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
VERSION = "2026-12-15d"
DOMINIO = "https://www.quimicamagna.com"

# ---------- Datos: la única fuente es src/datos.json ----------
DATOS = json.loads((RAIZ / "src" / "datos.json").read_text(encoding="utf-8"))
for _p in DATOS["productos"]:
    _p.setdefault("presentaciones", DATOS["presentacionesBase"])
    _p["biodegradable"] = _p.get("biodegradable") is True
PRODUCTOS = DATOS["productos"]


def esc(t):
    return _html.escape(str(t), quote=True)


def url_producto(pid):
    return f"producto-{pid}.html"


def whats(texto):
    return "https://wa.me/" + DATOS["empresa"]["whatsapp"] + "?text=" + quote(texto)


def etiquetas(p):
    bio = '<span class="etq bio">Biodegradable</span>' if p["biodegradable"] else ""
    return '<span class="etqs">' + "".join(
        f'<span class="etq c-{k}"><i></i>{esc(DATOS["industrias"][k]["nombre"])}</span>' for k in p["industrias"]
    ) + bio + "</span>"

AVISO_PRUEBA = (
    '<div class="pendiente" role="note"><div class="contenedor"><span>Versión de prueba para revisión interna.</span>'
    '<div class="temas-sel" role="group" aria-label="Versión de color"><span>Colores:</span>'
    '<button type="button" data-tema="blanco">Blanco</button><button type="button" data-tema="hielo">Hielo</button>'
    '<button type="button" data-tema="arena">Arena</button><button type="button" data-tema="marino">Marino</button></div>'
    '</div></div>'
)

ORGANIZACION = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "Química Magna de México S.A. de C.V.",
    "url": DOMINIO + "/",
    "logo": DOMINIO + "/assets/img/logo-qm.png",
    "foundingDate": "2005",
    "email": "ventas@quimicamagna.com",
    "telephone": "+52 844 193 0105",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "Telares 130, Col. La Aurora",
        "addressLocality": "Saltillo",
        "addressRegion": "Coahuila",
        "postalCode": "25298",
        "addressCountry": "MX",
    },
}


def head(titulo, descripcion, ruta, datos=None):
    ld = (
        '<script type="application/ld+json">' + json.dumps(datos, ensure_ascii=False) + "</script>\n"
        if datos else ""
    )
    return f"""<!DOCTYPE html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="claude:search" content="Sitio web de Química Magna de México, fabricante de productos químicos industriales en Saltillo. Catálogo por categorías, página de cada producto, servicios industriales y lista de cotización.">
<meta name="description" content="{descripcion}">
<link rel="canonical" href="{DOMINIO}/{ruta}">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:image" content="{DOMINIO}/assets/img/galvanizado.webp">
<meta name="theme-color" content="#012D5B">
<link rel="icon" href="assets/img/logo-qm.png">
<link rel="preload" href="assets/fonts/archivo-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/styles.css?v={VERSION}">
<script src="assets/js/tema.js?v={VERSION}"></script>
{ld}</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
"""


NAV = [
    ("index.html", "Inicio"),
    ("productos.html", "Productos"),
    ("servicios.html", "Servicios"),
    ("nosotros.html", "Nosotros"),
    ("contacto.html", "Contacto"),
]

WHATS = "https://wa.me/528445940545"
WHATS_HOLA = WHATS + "?text=Hola%2C%20quiero%20informaci%C3%B3n%20de%20sus%20productos."


def encabezado(activo):
    nav = "\n".join(
        '<a href="{}"{}>{}</a>'.format(h, ' aria-current="page"' if h == activo else "", t) for h, t in NAV
    )
    return f"""{AVISO_PRUEBA}
<header class="encabezado">
<div class="contenedor enc-1">
<a class="marca" href="index.html" aria-label="Química Magna de México, inicio">
<img src="assets/img/logo-qm.png" alt="" width="44" height="44">
<span>QUÍMICA MAGNA<small>de México · Saltillo</small></span>
</a>
<form class="buscador" role="search" action="productos.html">
<label><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#4A5A63" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><span class="sr">Buscar productos</span><input type="search" name="q" autocomplete="off" enterkeyhint="search" placeholder="Buscar un producto"></label>
<button type="submit">Buscar</button>
</form>
<div class="enc-acciones">
<a class="tel" href="tel:+528441930105"><span>Ventas</span><strong>(844) 193 01 05</strong></a>
<a class="btn btn-chico cotiz" href="cotizacion.html"><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1M9 10h6M9 14h6M9 18h3"/></svg><span class="contador" data-contador hidden>0</span>Mi cotización<span class="sr" data-contador-sr></span></a>
</div>
</div>
<div class="enc-2"><div class="contenedor">
<nav class="nav" aria-label="Principal">
{nav}
</nav>
</div></div>
</header>
<main id="contenido">
"""


def pie(whats_url=None, whats_texto="WhatsApp"):
    """Pie común. whats_url permite que el botón flotante lleve un mensaje ya escrito (por ejemplo, el producto que se está viendo)."""
    return f"""</main>
<footer class="pie">
<div class="contenedor">
<div class="pie-cols">
<div class="pie-marca"><strong>Química Magna de México</strong><span>Por un mundo sustentable con calidad de vida.</span><a href="nosotros.html#certificados">ISO 9001:2015, certificado por TÜV NORD</a></div>
<div><strong>Sitio</strong><a href="productos.html">Productos</a><a href="servicios.html">Servicios</a><a href="nosotros.html">Nosotros</a><a href="contacto.html">Contacto</a></div>
<div><strong>Plantas</strong><span>Saltillo: Telares #130, Col. La Aurora, C.P. 25298</span><span>Arteaga: San Isidro de las Palomas, C.P. 25354</span></div>
<div><strong>Contacto</strong><a href="tel:+528441930105">Ventas (844) 193 01 05</a><a href="tel:+528444311127">Ventas (844) 431 11 27</a><a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a><span>Lun a vie 8:30–18:00</span><span>Sáb 9:00–14:30</span></div>
</div>
<div class="pie-legal"><span>© 2026 Química Magna de México S.A. de C.V.</span><span><a href="aviso-de-privacidad.html">Aviso de privacidad</a></span></div>
</div>
</footer>
<a class="whats-flotante" href="{whats_url or WHATS_HOLA}"><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#0B7A6E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 0 1-13.5 7.8L3 21l1.2-4.4A9 9 0 1 1 21 12z"/></svg>{whats_texto}</a>
<script src="assets/js/datos.js?v={VERSION}"></script>
<script src="assets/js/app.js?v={VERSION}"></script>
</body>
</html>
"""


def formulario(boton="btn"):
    return f"""<form class="form" data-solicitud novalidate>
<label class="campo"><span>Nombre <span class="req" aria-hidden="true">*</span></span><input name="nombre" required autocomplete="name"></label>
<label class="campo"><span>Empresa <span class="opc">(opcional)</span></span><input name="empresa" autocomplete="organization"></label>
<label class="campo"><span>Correo electrónico <span class="req" aria-hidden="true">*</span></span><input name="correo" type="email" required autocomplete="email" inputmode="email"></label>
<label class="campo"><span>Teléfono <span class="opc">(opcional)</span></span><input name="telefono" type="tel" autocomplete="tel" inputmode="tel"></label>
<label class="campo completo">¿Qué necesita?<select name="necesidad"><option>Productos químicos</option><option>Tratamiento de superficies</option><option>Limpieza y mantenimiento industrial</option><option>Tratamiento de aguas</option><option>Análisis de laboratorio</option></select></label>
<label class="campo completo"><span>Detalles <span class="opc">(opcional)</span></span><span class="ayuda">Producto, cantidad, planta o problema a resolver</span><textarea name="detalles"></textarea></label>
<p class="aviso-form completo">Química Magna de México usará sus datos solo para responder esta solicitud. Consulte el <a href="aviso-de-privacidad.html">aviso de privacidad</a>.</p>
<p class="aviso-form completo"><span class="req" aria-hidden="true">*</span> Dato obligatorio.</p>
<div class="completo botones"><button class="{boton}" type="submit" data-canal="whatsapp">Enviar por WhatsApp</button><button class="btn btn-sec" type="button" data-canal="correo">Enviar por correo</button></div>
<p class="mensaje completo" data-mensaje hidden role="status" aria-live="polite"></p>
</form>"""


PAGINAS = {}

PAGINAS["index.html"] = ("Química Magna de México | Química industrial en Saltillo",
 "Fabricantes en Saltillo de productos químicos para mantenimiento y limpieza industrial, con servicio en planta, tratamiento de aguas y laboratorio. ISO 9001:2015.",
 "", """
<section class="hero oscura" aria-label="Presentación">
<div class="hero-fotos" aria-hidden="true">
<img class="activa" src="assets/img/maquinado.webp" alt="" width="725" height="325" fetchpriority="high">
<img data-src="assets/img/galvanizado.webp" alt="" width="725" height="336">
<img data-src="assets/img/ind-alimenticia.webp" alt="" width="800" height="600">
<img data-src="assets/img/presentaciones.webp" alt="" width="725" height="336">
<img data-src="assets/img/ind-automotriz.webp" alt="" width="582" height="600">
</div>
<div class="contenedor hero-cont">
<div class="hero-txt">
<p class="hero-sobre">Fabricantes de química industrial · Saltillo, Coahuila</p>
<h1>Química que mantiene su planta trabajando.</h1>
<p class="lead">Fabricamos desengrasantes, solventes, refrigerantes de corte y sanitizantes, y damos el servicio en su planta.</p>
<div class="acciones">
<a class="btn btn-claro" href="cotizacion.html">Solicitar cotización</a>
<a class="btn btn-sec" href="productos.html">Ver productos</a>
</div>
</div>
</div>
<button type="button" class="hero-pausa" id="hero-pausa" aria-pressed="false" hidden>Pausar fotos</button>
</section>
<div class="datos"><dl class="contenedor">
<div><dt>Calidad</dt><dd>ISO 9001:2015, certificado por TÜV NORD<a href="nosotros.html#certificados">Ver certificados</a></dd></div>
<div><dt>Trayectoria</dt><dd>Fabricando en Saltillo desde 2005</dd></div>
<div><dt>Cotización</dt><dd>Respuesta en menos de 24 horas</dd></div>
<div><dt>Gobierno</dt><dd>Proveedor registrado en Saltillo y Coahuila</dd></div>
</dl></div>

<section class="seccion" aria-labelledby="t-ind">
<div class="contenedor">
<div class="cabeza"><h2 id="t-ind">Productos por industria</h2><a href="productos.html">Ver todas las categorías</a></div>
<div class="industrias">
<a class="industria c-mm" href="productos.html?industria=mm"><img src="assets/img/ind-metalmecanica.webp" alt="Corte de perfiles metálicos con disco abrasivo" loading="lazy" width="319" height="319"><h3>Metalmecánica</h3><p>Desengrasantes de uso rudo, ácidos para óxido, refrigerantes de corte e inhibidores de corrosión.</p><span class="ir">Ver productos <span aria-hidden="true">→</span></span></a>
<a class="industria c-au" href="productos.html?industria=au"><img src="assets/img/ind-automotriz.webp" alt="Línea de ensamble automotriz con robots" loading="lazy" width="582" height="600"><h3>Automotriz</h3><p>Solventes dieléctricos, removedores, anticongelante y productos para la línea de transportes.</p><span class="ir">Ver productos <span aria-hidden="true">→</span></span></a>
<a class="industria c-al" href="productos.html?industria=al"><img src="assets/img/ind-alimenticia.webp" alt="Cocina industrial de acero inoxidable" loading="lazy" width="800" height="600"><h3>Alimenticia</h3><p>Limpiadores y desinfectantes para áreas de proceso: yodados, clorados y detergentes.</p><span class="ir">Ver productos <span aria-hidden="true">→</span></span></a>
<a class="industria c-in" href="productos.html?industria=in"><img src="assets/img/ind-institucional.webp" alt="Pasillo de hospital" loading="lazy" width="453" height="356"><h3>Institucional</h3><p>Higiene para oficinas, escuelas y hospitales: desinfectantes, jarciería, ceras y aromas.</p><span class="ir">Ver productos <span aria-hidden="true">→</span></span></a>
</div>
</div>
</section>

<section class="seccion suave" aria-labelledby="t-serv">
<div class="contenedor">
<div class="cabeza"><h2 id="t-serv">Servicios en su planta</h2><a href="servicios.html">Ver todos los servicios</a></div>
<div class="industrias">
<a class="industria" href="servicios.html#superficies"><img src="assets/img/galvanizado.webp" alt="Línea de galvanizado" loading="lazy" width="725" height="336"><h3>Tratamiento de superficies</h3><p>Pavonado, zincado, tropicalizado, fosfatizado, decapado, pasivado, despintado y desengrasado.</p><span class="ir">Ver servicio <span aria-hidden="true">→</span></span></a>
<a class="industria" href="servicios.html#mantenimiento"><img src="assets/img/servicio-campo.webp" alt="Técnicos con equipo de protección revisando maquinaria" loading="lazy" width="192" height="268"><h3>Limpieza y mantenimiento</h3><p>Pisos, domos, ductos, intercambiadores, espacios confinados y comedores industriales.</p><span class="ir">Ver servicio <span aria-hidden="true">→</span></span></a>
<a class="industria c-ag" href="servicios.html#aguas"><img src="assets/img/tratamiento-agua.webp" alt="Equipo de ósmosis inversa" loading="lazy" width="401" height="267"><h3>Tratamiento de aguas</h3><p>Torres de enfriamiento, ósmosis inversa, albercas, equipos y pólizas de mantenimiento.</p><span class="ir">Ver servicio <span aria-hidden="true">→</span></span></a>
<a class="industria" href="servicios.html#laboratorio"><img src="assets/img/laboratorio.webp" alt="Matraz con muestra en el laboratorio" loading="lazy" width="291" height="196"><h3>Laboratorio</h3><p>Análisis fisicoquímicos y microbiológicos de agua.</p><span class="ir">Ver servicio <span aria-hidden="true">→</span></span></a>
</div>
</div>
</section>

<section class="cierre oscura" aria-labelledby="t-cot">
<div class="contenedor">
<div><h2 id="t-cot">Cuéntenos qué necesita su planta.</h2>
<p class="lead">Le respondemos su cotización en menos de 24 horas.</p></div>
<div class="acciones"><a class="btn btn-claro" href="cotizacion.html">Solicitar cotización</a><a class="btn btn-sec" href="tel:+528441930105">Llamar al (844) 193 01 05</a></div>
</div>
</section>
""", ORGANIZACION)

PAGINAS["productos.html"] = ("Productos | Química Magna de México",
 "Catálogo de productos químicos industriales: desengrasantes, ácidos, solventes, refrigerantes de corte, sanitizantes, aerosoles y tratamiento de agua.",
 "productos.html", """
<section class="seccion pagina">
<div class="contenedor">
<div class="cabeza col"><h1>Productos</h1><p class="texto-apoyo">Elija una categoría. Agregue a su lista lo que le interese y pida la cotización de todo junto.</p></div>
<h2 class="sr" id="t-cat">Categorías</h2>
<div class="cats" id="categorias"></div>
<p class="rutas">Ver por industria: <a href="productos.html?industria=mm">Metalmecánica</a> · <a href="productos.html?industria=au">Automotriz</a> · <a href="productos.html?industria=al">Alimenticia</a> · <a href="productos.html?industria=in">Institucional</a> · <a href="productos.html?industria=ag">Tratamiento de aguas</a> · <a href="productos.html?todos=1">Los """ + str(len(PRODUCTOS)) + """ productos</a></p>
<div class="resultados" id="resultados" aria-live="polite"></div>
<details class="indice"><summary>Lista de la A a la Z</summary>
<ul>""" + "".join(f'<li><a href="{url_producto(x["id"])}">{esc(x["nombre"])}</a></li>' for x in sorted(PRODUCTOS, key=lambda x: x["nombre"].lower())) + """</ul>
</details>
</div>
</section>
""", None)

PAGINAS["producto.html"] = ("Producto | Química Magna de México", "Ficha de producto.", "productos.html", """
<section class="seccion"><div class="contenedor pila" id="redir-producto"><h1>Abriendo el producto…</h1><p>Si no se abre, vaya al <a href="productos.html">catálogo</a>.</p></div></section>
""", None)


def pagina_producto(p):
    """Página propia de cada producto: todo el contenido va en el HTML, para que cargue rápido y Google la lea completa."""
    linea = p["linea"]
    foto = p.get("foto")
    foto_linea = DATOS["lineas"][linea].get("fotoProducto")
    if foto:
        fig = f'<figure class="foto-prod entera"><img src="{esc(foto)}" alt="Envase de {esc(p["nombre"])} con su etiqueta" width="{p.get("fotoAncho", 400)}" height="{p.get("fotoAlto", 500)}"></figure>'
    elif foto_linea:
        fig = f'<figure class="foto-prod entera"><img src="{esc(foto_linea)}" alt="{esc(linea)}" width="1034" height="511"><figcaption>{esc(linea)}. Imagen ilustrativa.</figcaption></figure>'
    else:
        fig = ('<figure class="foto-prod"><img src="assets/img/presentaciones.webp" alt="Garrafa, cubeta, tambo y contenedor en el almacén" width="725" height="336">'
               "<figcaption>Presentaciones disponibles. Imagen ilustrativa.</figcaption></figure>")
    pres = p["presentaciones"]
    defecto = pres[min(1, len(pres) - 1)]
    radios = "".join(
        f'<label><input type="radio" name="presentacion" value="{esc(x)}"{" checked" if x == defecto else ""}><span>{esc(x)}</span></label>' for x in pres
    )
    ficha = p.get("ficha")
    doc_ficha = (
        f'<a href="{esc(ficha)}"><span><strong>Ficha técnica</strong><small>Propiedades, dilución y modo de uso</small></span><span class="accion">Ver PDF →</span></a>' if ficha else
        f'<a href="{esc(whats("Hola, necesito la ficha técnica de " + p["nombre"] + "."))}"><span><strong>Ficha técnica</strong><small>Propiedades, dilución y modo de uso</small></span><span class="accion">Pedir por WhatsApp →</span></a>'
    )
    # Solo datos propios del producto. Línea, industrias y presentaciones ya se ven arriba; no se repiten.
    filas = [
        ("Aspecto", esc(p.get("aspecto", ""))), ("pH", esc(p.get("ph", ""))),
        ("Dilución recomendada", esc(p.get("dilucion", ""))), ("Base", esc(p.get("base", ""))),
    ]
    specs = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in filas if b)
    if specs and p["biodegradable"]:
        specs += "<tr><th scope=\"row\">Biodegradable</th><td>Sí</td></tr>"
    datos_prod = f"""<section class="seccion suave">
<div class="contenedor dos-col">
<h2>Datos del producto</h2>
<table class="specs"><tbody>{specs}</tbody></table>
</div>
</section>
""" if specs else ""
    rel = [x for x in PRODUCTOS if x["linea"] == linea and x["id"] != p["id"]][:4]
    relacionados = "".join(
        f'<a class="fila" href="{url_producto(x["id"])}"><strong>{esc(x["nombre"])}</strong><span class="medio">{esc(x["descripcion"])}</span><span class="flecha" aria-hidden="true">→</span></a>' for x in rel
    )
    cuerpo = f"""<nav class="migas contenedor" aria-label="Ruta"><ol><li><a href="index.html">Inicio</a></li><li><a href="productos.html">Productos</a></li><li><a href="productos.html?linea={quote(linea)}">{esc(linea)}</a></li><li aria-current="page">{esc(p["nombre"])}</li></ol></nav>
<div class="contenedor" id="ficha" data-id="{esc(p["id"])}">
<div class="ficha">
{fig}
<div class="ficha-info">
<div>{etiquetas(p)}</div>
<h1>{esc(p["nombre"])}</h1>
<p class="lead">{esc(p["descripcion"])}</p>
<p class="plazo"><b>Cotización en menos de 24 horas</b><span class="nota">El precio depende de la presentación y el volumen. Fabricado en Saltillo bajo un sistema de calidad <a href="nosotros.html#certificados">ISO 9001:2015</a>.</span></p>
<form id="f-form" class="pila">
<fieldset class="grupo"><legend>Elija la presentación</legend><div class="presentaciones">{radios}</div></fieldset>
<div class="acciones abajo">
<label class="campo corto">Cantidad<input id="f-cant" type="number" min="1" value="1" inputmode="numeric"></label>
<button class="btn" type="submit">Agregar a mi cotización</button>
</div>
<p class="mensaje" id="f-ok" hidden role="status">Agregado. <a href="cotizacion.html">Ver mi cotización</a></p>
</form>
<div class="docs" id="documentos">
{doc_ficha}
<p class="nota doc-info">La hoja de datos de seguridad (NOM-018-STPS-2015) se entrega con su compra.</p>
</div>
</div>
</div>
</div>
{datos_prod}<section class="seccion suave">
<div class="contenedor"><h2 class="mb h2-m">Otros productos de {esc(linea)}</h2><div class="filas">{relacionados}</div>
<p class="rutas"><a href="productos.html?linea={quote(linea)}">Ver todos los de {esc(linea)}</a></p></div>
</section>
"""
    ld = {
        "@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "description": p["descripcion"],
        "category": linea, "brand": {"@type": "Brand", "name": "Química Magna"},
        "manufacturer": {"@type": "Organization", "name": "Química Magna de México S.A. de C.V."},
        "image": DOMINIO + "/" + (foto or foto_linea or "assets/img/presentaciones.webp"),
    }
    titulo = f'{p["nombre"]} | {linea} | Química Magna de México'
    desc = p["descripcion"] + " Fabricado en Saltillo por Química Magna de México. Cotización en menos de 24 horas."
    return esc(titulo), esc(desc), url_producto(p["id"]), cuerpo, ld, whats("Hola, me interesa " + p["nombre"] + ". ¿Me pueden ayudar?")


# Servicios y lo que incluye cada uno. Todo vive en servicios.html (no hay páginas aparte que repitan lo mismo).
# Cada servicio: (id, nombre, foto, unidad, descripción, opción del formulario, nota extra en HTML o None, lista).
# Para ponerle foto propia a un tratamiento, agregue un tercer dato con la ruta de la imagen.
SERVICIOS = [
    ("superficies", "Tratamiento de superficies", "assets/img/galvanizado.webp", "tratamientos",
     "Protegemos y damos acabado a piezas metálicas contra la corrosión, en Saltillo y Arteaga.",
     "Tratamiento de superficies", None, [
        ("Pavonado", "Proceso termoquímico que aplica una capa de óxido abrillantado a piezas de hierro o acero al carbón. Deja un acabado negro azulado que mejora el aspecto y evita la corrosión.", "assets/img/serv/pavonado.webp"),
        ("Zincado", "Depósito de zinc de apariencia brillante que protege el acero de la corrosión.", "assets/img/serv/zincado.webp"),
        ("Tropicalizado", "Sellado final sobre el galvanizado, muy resistente al agua, para piezas expuestas en exteriores.", "assets/img/serv/tropicalizado.webp"),
        ("Decapado", "Elimina impurezas o recubrimientos de las piezas metálicas.", "assets/img/serv/decapado.webp"),
        ("Fosfatizado", "Barrera química contra la corrosión que además aumenta la adherencia de la pintura.", "assets/img/serv/fosfatizado.webp"),
        ("Pasivado", "Elimina químicamente la contaminación metálica de la superficie del acero inoxidable y regenera su capa pasiva.", "assets/img/serv/pasivado.webp"),
        ("Despintado", "Elimina la pintura superficial de las piezas sin afectar sus propiedades.", "assets/img/serv/despintado.webp"),
        ("Desengrasado", "Remueve grasas y aceites de la superficie con un desengrasante alcalino que no afecta el material.", "assets/img/serv/desengrasado.webp"),
     ]),
    ("mantenimiento", "Limpieza y mantenimiento industrial", "assets/img/servicio-campo.webp", "servicios",
     "Limpieza y mantenimiento de instalaciones y equipos industriales, con personal capacitado.",
     "Limpieza y mantenimiento industrial", "Registro REPSE ARR3191/2024.", [
        ("Pisos de concreto", "Limpieza y descontaminación de pisos de concreto."),
        ("Domos y ductos de extracción", "Limpieza de domos y de ductos de extracción."),
        ("Derrames químicos", "Limpieza de derrames químicos."),
        ("Equipos industriales", "Mantenimiento y reparación de equipos, como intercambiadores de calor."),
        ("Espacios confinados", "Limpieza y mantenimiento de cisternas, fosas, hornos y tanques."),
        ("Comedores industriales", "Extractores de campana, lavalozas, planchas, hornos, estufones, cuartos de conservación, cámaras de congelación, refrigeradores, minisplits y máquinas de hielo."),
     ]),
    ("aguas", "Tratamiento de aguas", "assets/img/tratamiento-agua.webp", "servicios",
     "Analizamos su agua, recomendamos el tratamiento y, si hace falta, instalamos el equipo.",
     "Tratamiento de aguas", 'También fabricamos los químicos: <a href="productos.html?industria=ag">ver productos para tratamiento de agua</a>.', [
        ("Torres de enfriamiento y circuitos cerrados", "Control de corrosión, incrustación y ensuciamiento; biocidas y limpieza de serpentines."),
        ("Ósmosis inversa", "Antiincrustantes, antiescalantes y limpieza ácida de membranas."),
        ("Albercas", "Cloro, alguicidas, clarificadores y control de pH."),
        ("Equipos e instalación", "Venta e instalación de equipos para plantas tratadoras de agua. Un técnico lo acompaña durante la compra y la instalación."),
        ("Póliza integral de mantenimiento", "Personal calificado y asesoría técnica. Caracterizamos su agua en nuestro laboratorio."),
        ("Agua de proceso y consumibles", "Agua de ósmosis, destilada y suavizada; sal en pellet, tiras indicadoras de pH y consumibles de ósmosis."),
     ]),
    ("laboratorio", "Laboratorio de análisis", "assets/img/laboratorio.webp", "análisis",
     "Análisis fisicoquímicos y microbiológicos de agua.",
     "Análisis de laboratorio", "El tiempo de entrega de resultados depende del análisis y se indica en su cotización.", [
        ("Agua de uso y consumo humano", "Parámetros de la NOM-127-SSA1."),
        ("Descargas de aguas residuales", "Parámetros de la NOM-001-SEMARNAT y la NOM-002-SEMARNAT."),
        ("Agua residual tratada para reúso", "Parámetros de la NOM-003-SEMARNAT."),
     ]),
]


def servicios_html():
    cats, paneles = [], []
    for sid, nombre, img, unidad, desc, tipo, extra, items in SERVICIOS:
        cats.append(
            f'<button type="button" class="cat" data-servicio="{sid}" aria-pressed="false">'
            f'<img src="{img}" alt="" width="400" height="300"><span class="cat-nombre">{nombre}</span>'
            f'<span class="cat-texto">{desc}</span><span class="cat-num">{len(items)} {unidad} <span aria-hidden="true">→</span></span></button>'
        )
        def item(it):
            if len(it) > 2:  # con foto propia: miniatura a la izquierda
                return f'<div class="con-foto"><img src="{it[2]}" alt="" loading="lazy" width="120" height="120"><div><h3>{it[0]}</h3><p>{it[1]}</p></div></div>'
            return f'<div><h3>{it[0]}</h3><p>{it[1]}</p></div>'
        lista = "".join(item(it) for it in items)
        nota = f'<p class="texto-apoyo">{extra}</p>' if extra else ""
        paneles.append(
            f'<section class="panel-servicio" id="{sid}" aria-labelledby="t-{sid}"><div class="panel-cab"><div class="pila"><h2 id="t-{sid}">{nombre}</h2>{nota}</div>'
            f'<a class="btn" href="contacto.html?servicio={quote(nombre)}&amp;tipo={quote(tipo)}">Pedir cotización</a></div>'
            f'<div class="temas">{lista}</div></section>'
        )
    return "\n".join(cats), "\n".join(paneles)


_CATS_SERV, _PANELES_SERV = servicios_html()

PAGINAS["servicios.html"] = ("Servicios industriales | Química Magna de México",
 "Tratamiento de superficies, limpieza y mantenimiento industrial (REPSE), tratamiento de aguas y laboratorio de análisis en Saltillo y Arteaga.",
 "servicios.html", """
<section class="seccion pagina">
<div class="contenedor">
<div class="cabeza col"><h1>Servicios</h1><p class="texto-apoyo">Elija un servicio para ver lo que incluye. Los realiza nuestro personal, con los productos que fabricamos.</p></div>
<div class="cats cats-4" id="categorias-servicio">
""" + _CATS_SERV + """
</div>
""" + _PANELES_SERV + """
</div>
</section>
""", None)

PAGINAS["nosotros.html"] = ("Nosotros | Química Magna de México",
 "Fabricantes de productos químicos para mantenimiento y limpieza industrial en Saltillo desde 2005, con sistema de gestión de calidad ISO 9001:2015.",
 "nosotros.html", """
<section class="seccion pagina">
<div class="contenedor dos-col">
<div class="pila"><h1>Química Magna de México</h1>
<p class="lead">Desde 2005 fabricamos en Saltillo productos profesionales para el mantenimiento y la limpieza industrial, probados en la industria, el comercio y las instituciones.</p>
<p>Además prestamos servicios de tratamiento de superficies, limpieza y mantenimiento industrial, tratamiento de aguas y análisis de laboratorio.</p></div>
<table class="specs arriba"><tbody>
<tr><th scope="row">Razón social</th><td>Química Magna de México S.A. de C.V.</td></tr>
<tr><th scope="row">Plantas</th><td>Saltillo (productos químicos y tratamiento de superficies) y Arteaga (tratamiento de superficies), Coahuila</td></tr>
<tr><th scope="row">Proveedor de gobierno</th><td>Padrón de proveedores del municipio de Saltillo y de la administración pública estatal</td></tr>
<tr><th scope="row">Registro REPSE</th><td>ARR3191/2024</td></tr>
</tbody></table>
</div>
</section>
<section class="seccion suave" id="certificados" aria-labelledby="t-cert">
<div class="contenedor">
<div class="cabeza col"><h2 id="t-cert">Certificación ISO 9001:2015</h2><p class="texto-apoyo">Certificados desde 2016 por TÜV NORD CERT GmbH. Alcance: elaboración y comercialización de productos químicos y servicio de tratamiento de superficies para los sectores industrial, metalmecánico, automotriz, alimenticio e institucional.</p></div>
<table class="specs certs"><thead><tr><th scope="col">Planta</th><th scope="col">Certificado</th><th scope="col">Vigencia</th><th scope="col"><span class="sr">Documento</span></th></tr></thead><tbody>
<tr><th scope="row">Saltillo<span class="etq">Telares No. 130, Col. La Aurora · productos químicos y tratamiento de superficies</span></th><td data-t="Certificado">44 100 16 61 0043</td><td data-t="Vigencia">29/11/2025 al 28/11/2028</td><td><a href="assets/docs/certificado-iso-9001-saltillo.pdf">Ver certificado (PDF)</a></td></tr>
<tr><th scope="row">Arteaga<span class="etq">San Isidro de las Palomas · tratamiento de superficies</span></th><td data-t="Certificado">44 100 16 61 0043 001</td><td data-t="Vigencia">29/11/2025 al 28/11/2028</td><td><a href="assets/docs/certificado-iso-9001-arteaga.pdf">Ver certificado (PDF)</a></td></tr>
</tbody></table>
</div>
</section>
<section class="seccion">
<div class="contenedor">
<div class="temas tres">
<div><h2 class="h3">Política de calidad</h2><p>Estamos comprometidos con aumentar la satisfacción de nuestros clientes mediante la elaboración y comercialización de productos químicos y la prestación de servicios especializados en tratamiento de superficies, cumpliendo los requisitos de nuestras partes interesadas y llevando cotidianamente la mejora continua, bajo los lineamientos de la ISO 9001:2015.</p></div>
<div><h2 class="h3">Misión</h2><p>Elaborar y comercializar productos químicos y ofrecer servicios de tratamiento de superficies con calidad garantizada, que aseguren la satisfacción de nuestros clientes, a la vanguardia en productos, procesos y prácticas amigables con el medio ambiente.</p></div>
<div><h2 class="h3">Visión</h2><p>Ser el modelo y la mejor opción en la elaboración y comercialización de productos y en servicios de tratamiento de superficies, por el valor agregado, la satisfacción de clientes, proveedores y colaboradores, y la mejora continua.</p></div>
</div>
<p class="rutas"><strong>Valores:</strong> integridad, calidad, innovación y respeto.</p>
</div>
</section>
""", None)

PAGINAS["contacto.html"] = ("Contacto | Química Magna de México",
 "Dirección, teléfonos, WhatsApp, correo y horario de Química Magna de México en Saltillo y Arteaga.",
 "contacto.html", """
<section class="seccion pagina">
<div class="contenedor dos-col">
<div class="pila"><h1>Contacto</h1>
<table class="specs"><tbody>
<tr><th scope="row">Planta Saltillo</th><td>Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coah.<br><a href="https://www.google.com/maps/search/?api=1&amp;query=Telares+130+La+Aurora+Saltillo+Coahuila">Abrir en Google Maps</a></td></tr>
<tr><th scope="row">Planta Arteaga</th><td>Acceso sin nombre 320, Col. San Isidro de las Palomas, C.P. 25354, Arteaga, Coah.</td></tr>
<tr><th scope="row">Ventas</th><td><a href="tel:+528441930105">(844) 193 01 05</a><br><a href="tel:+528444311127">(844) 431 11 27</a></td></tr>
<tr><th scope="row">WhatsApp</th><td><a href="https://wa.me/528445940545">(844) 594 05 45</a></td></tr>
<tr><th scope="row">Correo</th><td><a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a></td></tr>
<tr><th scope="row">Horario</th><td>Lunes a viernes 8:30–18:00<br>Sábado 9:00–14:30</td></tr>
</tbody></table>
<p class="nota">Respondemos su cotización en menos de 24 horas.</p></div>
<div class="pila"><h2 class="h2-m">Escríbanos</h2>""" + formulario() + """</div>
</div>
</section>
""", None)

PAGINAS["cotizacion.html"] = ("Mi cotización | Química Magna de México",
 "Revise los productos de su lista y envíe su solicitud de cotización.",
 "cotizacion.html", """
<section class="seccion pagina">
<div class="contenedor dos-col">
<div class="pila"><h1>Mi cotización</h1>
<p class="texto-apoyo">Revise su lista, deje sus datos y envíe la solicitud. Le respondemos en menos de 24 horas.</p>
<div class="lista-cot" id="lista-cotizacion"></div>
<a href="productos.html">Agregar productos</a></div>
<div class="pila"><h2 class="h2-m">Sus datos</h2>""" + formulario() + """</div>
</div>
</section>
""", None)

PAGINAS["aviso-de-privacidad.html"] = ("Aviso de privacidad | Química Magna de México",
 "Aviso de privacidad integral conforme a la Ley Federal de Protección de Datos Personales en Posesión de los Particulares.",
 "aviso-de-privacidad.html", """
<section class="seccion pagina">
<div class="contenedor"><div class="prosa">
<h1>Aviso de privacidad integral</h1>
<p class="mensaje error">Borrador estructurado según el artículo 15 de la LFPDPPP (DOF 20 de marzo de 2025). Debe revisarlo el abogado de la empresa antes de publicar.</p>
<h2>1. Identidad y domicilio del responsable</h2><p>Química Magna de México S.A. de C.V., con domicilio en Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coahuila.</p>
<h2>2. Datos personales que tratamos</h2><p>Nombre, empresa, correo electrónico, teléfono y la información que usted escriba en su solicitud. No solicitamos datos personales sensibles.</p>
<h2>3. Finalidades</h2><p>Responder su solicitud de cotización o de información y darle seguimiento comercial. No usamos sus datos para otros fines.</p>
<h2>4. Cómo limitar el uso o la divulgación</h2><p>Si quiere limitar el uso de sus datos, escriba a <a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a> con el asunto “Datos personales”.</p>
<h2>5. Derechos de acceso, rectificación, cancelación y oposición</h2><p>Puede presentar su solicitud por escrito en nuestro domicilio, a la atención de la Dirección, o al correo <a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a> con el asunto “Datos personales”. Le responderemos en los plazos que marca la ley.</p>
<h2>6. Cambios a este aviso</h2><p>Publicaremos cualquier cambio en esta página, con su fecha de actualización.</p>
<p class="nota">Última actualización: 11 de diciembre de 2026.</p>
</div></div>
</section>
""", None)

PAGINAS["404.html"] = ("Página no encontrada | Química Magna de México", "Página no encontrada.", "404.html", """
<section class="seccion"><div class="contenedor pila"><h1>No encontramos esta página.</h1><p>Busque un producto arriba o vaya al <a href="productos.html">catálogo</a>.</p></div></section>
""", None)


def main():
    # 1) datos para el navegador
    (RAIZ / "assets" / "js" / "datos.js").write_text(
        "/* Archivo generado por src/build.py a partir de src/datos.json. No lo edite a mano. */\nwindow.QM = "
        + json.dumps(DATOS, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    # 2) páginas generales y 3) una página por producto
    paginas = dict(PAGINAS)
    for viejo in list(RAIZ.glob("producto-*.html")) + [RAIZ / "tratamiento-de-aguas.html", RAIZ / "laboratorio.html"]:
        viejo.unlink(missing_ok=True)
    for p in PRODUCTOS:
        paginas[url_producto(p["id"])] = pagina_producto(p)
    for archivo, (titulo, desc, ruta, cuerpo, datos, *resto) in paginas.items():
        activo = archivo if archivo in dict(NAV) else ("productos.html" if archivo.startswith("producto") else "")
        html = head(titulo, desc, ruta, datos) + encabezado(activo) + cuerpo + pie(*resto)
        assert 'style="' not in html, archivo
        (RAIZ / archivo).write_text(html, encoding="utf-8")
    # 4) mapa del sitio
    fuera = {"404.html", "producto.html", "cotizacion.html"}
    urls = [("" if a == "index.html" else a) for a in paginas if a not in fuera]
    (RAIZ / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{DOMINIO}/{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    print("ok:", len(paginas), "páginas,", len(PRODUCTOS), "productos")


if __name__ == "__main__":
    main()
