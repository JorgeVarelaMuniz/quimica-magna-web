#!/usr/bin/env python3
"""Genera las páginas HTML estáticas del sitio de Química Magna.

Uso:  python3 src/build.py
Las plantillas comunes (encabezado y pie) viven aquí; cada página es un bloque de HTML.
El resultado son archivos .html planos en la raíz del proyecto, listos para cualquier hosting.
Regla: nada de style="..." en el HTML. Todo estilo va en assets/css/styles.css (lo exige la política de seguridad).
"""
import html as html_lib
import hashlib
import html as _html
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
VERSION = "2026-12-25l"
DOMINIO = "https://www.quimicamagna.com"

# ---------- Datos: la única fuente es src/datos.json ----------
DATOS = json.loads((RAIZ / "src" / "datos.json").read_text(encoding="utf-8"))
# Envío directo al correo de ventas (servicio Web3Forms). Con la clave vacía queda apagado y el botón
# "Enviar por correo" abre el programa de correo del cliente, como hasta ahora.
CLAVE_FORM = DATOS["empresa"].get("claveFormulario", "").strip()
for _p in DATOS["productos"]:
    _p.setdefault("presentaciones", DATOS["presentacionesBase"])
    _p["biodegradable"] = _p.get("biodegradable") is True
PRODUCTOS = DATOS["productos"]


def esc(t):
    return _html.escape(str(t), quote=True)


def url_producto(pid):
    return f"producto-{pid}.html"


def slug(t):
    t = unicodedata.normalize("NFD", str(t).lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def url_linea(nombre):
    """Cada categoría tiene su propia página (dirección limpia que Google puede guardar y mostrar)."""
    return slug(nombre) + ".html"


def url_industria(k):
    return "industria-" + slug(DATOS["industrias"][k]["nombre"]) + ".html"


def whats(texto):
    return "https://wa.me/" + DATOS["empresa"]["whatsapp"] + "?text=" + quote(texto)


def etiquetas(p, omitir=""):
    """Industrias y "Biodegradable". En la página de una industria no se repite esa industria en cada renglón."""
    bio = '<span class="etq bio">Biodegradable</span>' if p["biodegradable"] else ""
    dentro = "".join(f'<span class="etq c-{k}"><i></i>{esc(DATOS["industrias"][k]["nombre"])}</span>' for k in p["industrias"] if k != omitir) + bio
    return f'<span class="etqs">{dentro}</span>' if dentro else ""


def icono(p):
    """Producto sin foto: un dibujo del envase en que se entrega (porrón, aerosol o saco), en el mismo lugar que la foto."""
    pres = p.get("presentaciones") or []
    return "aerosol" if p["linea"] == "Aerosoles" else "saco" if any("Saco" in x for x in pres) else "porron"

# Versión de prueba (franja arriba y oculta para Google) o versión final (QM_FINAL=1 al generar)
FINAL = os.environ.get("QM_FINAL") == "1"
GOOGLE_VERIFICA = "google2b82c56303a4761b.html"
AVISO_PRUEBA = "" if FINAL else '<div class="pendiente" role="note"><div class="contenedor">Versión de prueba para revisión interna.</div></div>'
# Las copias de prueba no deben aparecer en Google: competirían con la página real por el mismo contenido
ROBOTS = "" if FINAL else '<meta name="robots" content="noindex, nofollow">\n'

ORGANIZACION = {
    "@context": "https://schema.org",
    "@type": ["Organization", "LocalBusiness"],
    "name": "Química Magna de México S.A. de C.V.",
    "alternateName": "Química Magna de México",
    "description": "Fabricante de productos químicos para mantenimiento y limpieza industrial en Saltillo. Tratamiento de superficies, limpieza y mantenimiento industrial y tratamiento de aguas.",
    "image": DOMINIO + "/assets/img/fachada.webp",
    "hasMap": "https://maps.app.goo.gl/XFxXaTPZkXpVosyT8",
    # Ubicación de la ficha de Google Maps (revisada el 18 de diciembre de 2026)
    "geo": {"@type": "GeoCoordinates", "latitude": 25.443332, "longitude": -100.9405171},
    "sameAs": ["https://www.instagram.com/qmm_saltillo/", "https://www.facebook.com/p/Qu%C3%ADmica-Magna-de-M%C3%A9xico-100026671777800/"],
    "areaServed": ["Saltillo", "Ramos Arizpe", "Monterrey"],
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:30", "closes": "18:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "09:00", "closes": "14:30"},
    ],
    # Días cerrados, iguales a los de la ficha de Google (23 dic 2026). Abre y cierra 00:00 = cerrado todo el día
    "specialOpeningHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "validFrom": d, "validThrough": d, "opens": "00:00", "closes": "00:00"}
        for d in ("2026-12-24", "2026-12-25", "2026-12-31", "2027-01-01", "2027-02-01", "2027-03-15", "2027-05-01", "2027-09-16", "2027-11-15")
    ],
    "url": DOMINIO + "/",
    "logo": DOMINIO + "/assets/img/logo-qm.png",
    "email": "ventas@quimicamagna.com",
    "telephone": "+52 844 431 1127",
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
<meta name="format-detection" content="telephone=no, date=no, address=no, email=no">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
{ROBOTS}<link rel="canonical" href="{DOMINIO}/{ruta}">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:url" content="{DOMINIO}/{ruta}">
<meta property="og:site_name" content="Química Magna de México">
<meta property="og:image" content="{DOMINIO}/assets/img/compartir.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Química Magna de México: líder en soluciones químicas, Saltillo">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#012D5B">
<link rel="icon" type="image/png" sizes="96x96" href="assets/img/icono.png">
<link rel="apple-touch-icon" href="assets/img/icono-180.png">
<link rel="preload" href="assets/fonts/archivo-latin-400-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-latin-400-900.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/styles.css?v={VERSION}">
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
<a class="marca" href="./" aria-label="Química Magna de México, inicio">
<img src="assets/img/logo-quimica-magna.webp" srcset="assets/img/logo-quimica-magna-397.webp 397w, assets/img/logo-quimica-magna-600.webp 600w, assets/img/logo-quimica-magna.webp 794w" sizes="(max-width: 760px) 190px, 284px" alt="Química Magna de México" width="794" height="168">
</a>
<form class="buscador" role="search" action="productos.html">
<label><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#4A5A63" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><span class="sr">Buscar productos</span><input type="search" name="q" autocomplete="off" enterkeyhint="search" placeholder="Buscar un producto"></label>
<button type="submit">Buscar</button>
</form>
<div class="enc-acciones">
<div class="tel"><span>Ventas</span><a href="tel:+528444311127"><strong>(844) 431 11 27</strong></a><span class="tel-correo">{DATOS["empresa"]["correo"]}</span></div>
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


# Icono oficial de WhatsApp (Simple Icons, licencia CC0), solo para enlaces que abren WhatsApp
ICONO_WHATS = '<svg class="ico-whats" aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="' + re.search(r' d="([^"]+)"', (RAIZ / "src" / "icono-whatsapp.svg").read_text(encoding="utf-8")).group(1) + '"/></svg>'


def pie(whats_url=None, whats_texto="Escríbanos por WhatsApp"):
    """Pie común. whats_url permite que el botón flotante lleve un mensaje ya escrito (por ejemplo, el producto que se está viendo)."""
    return f"""</main>
<footer class="pie">
<div class="contenedor">
<div class="pie-cols">
<div class="pie-marca"><strong>Química Magna de México</strong><span>Por un mundo sustentable con calidad de vida.</span><a href="nosotros.html#certificados">ISO 9001:2015, certificado por TÜV NORD</a></div>
<div><strong>Sitio</strong><a href="productos.html">Productos</a><a href="servicios.html">Servicios</a><a href="nosotros.html">Nosotros</a><a href="contacto.html">Contacto</a><a href="compras.html">Información para compras</a><a href="metal-finishing-saltillo-mexico.html" lang="en" hreflang="en">English</a></div>
<div><strong>Dirección</strong><span>Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coah.</span><a href="https://maps.app.goo.gl/XFxXaTPZkXpVosyT8">Abrir en Google Maps</a></div>
<div><strong>Contacto</strong><a href="tel:+528444311127">Ventas (844) 431 11 27</a><a href="tel:+528441930105">Ventas (844) 193 01 05</a><a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a><a href="https://www.instagram.com/qmm_saltillo/">Instagram</a><a href="https://www.facebook.com/p/Qu%C3%ADmica-Magna-de-M%C3%A9xico-100026671777800/">Facebook</a><span>Lun a vie 8:30–18:00</span><span>Sáb 9:00–14:30</span></div>
</div>
<div class="pie-legal"><span>© 2026 Química Magna de México S.A. de C.V.</span><span><a href="preguntas-frecuentes.html">Preguntas frecuentes</a> · <a href="aviso-de-privacidad.html">Aviso de privacidad</a></span></div>
</div>
<a class="whats-flotante" href="{whats_url or WHATS_HOLA}">{ICONO_WHATS}<span>{whats_texto}</span></a>
</footer>
<script src="assets/js/datos.js?v={VERSION}"></script>
<script src="assets/js/app.js?v={VERSION}"></script>
</body>
</html>
"""


def formulario(con_necesidad=True, con_lista=False, ayuda="Por ejemplo: qué producto busca, cuánto necesita o qué quiere limpiar.", campo="Mensaje"):
    """Solicitud por WhatsApp o correo. Sin envío directo no se pide correo ni teléfono: quien escribe ya queda
    identificado por el medio que usa. Con envío directo (CLAVE_FORM) se pide un dato para poder responder."""
    contacto = ('<label class="campo completo"><span>Correo o teléfono <span class="opc">(solo si envía por correo)</span></span>'
                '<input name="contacto" autocomplete="email" maxlength="100"></label>'
                '<input type="checkbox" name="botcheck" class="trampa" tabindex="-1" autocomplete="off" aria-hidden="true">') if CLAVE_FORM else ""
    necesidad = ('<label class="campo completo">¿Qué necesita?<select name="necesidad"><option>Productos químicos</option><option>Tratamiento de superficies</option>'
                 '<option>Limpieza y mantenimiento industrial</option><option>Tratamiento de aguas y análisis de laboratorio</option></select></label>') if con_necesidad else ""
    return f"""<form class="form" data-solicitud{" data-con-lista" if con_lista else ""} novalidate>
<label class="campo"><span>Nombre <span class="req" aria-hidden="true">*</span></span><input name="nombre" required autocomplete="name" maxlength="80"></label>
<label class="campo"><span>Empresa <span class="opc">(opcional)</span></span><input name="empresa" autocomplete="organization" maxlength="100"></label>
{contacto}{necesidad}
<label class="campo completo"><span>{campo} <span class="opc">(opcional)</span></span><span class="ayuda">{ayuda}</span><textarea name="detalles" maxlength="1000" data-etiqueta="{campo}"></textarea></label>
<div class="completo botones"><button class="btn" type="submit" data-canal="whatsapp">{ICONO_WHATS}Enviar por WhatsApp</button><button class="btn btn-sec" type="button" data-canal="correo">Enviar por correo</button></div>
<p class="aviso-form completo">Le respondemos por el mismo medio en menos de 24 horas, en días hábiles. <span class="req" aria-hidden="true">*</span> Obligatorio. Usamos sus datos solo para responder esta solicitud: <a href="aviso-de-privacidad.html">aviso de privacidad</a>.</p>
<div class="mensaje completo" data-mensaje hidden role="status" aria-live="polite"></div>
</form>"""


PAGINAS = {}

PAGINAS["index.html"] = ("Fábrica de productos químicos en Saltillo | Química Magna",
 "Fábrica de productos químicos en Saltillo: desengrasantes, ácidos, solventes, desinfectantes y químicos para agua. Con certificación ISO 9001:2015.",
 "", """
<section class="hero oscura" aria-label="Presentación">
<div class="hero-fotos" aria-hidden="true">
<picture>
<source media="(max-width: 440px)" srcset="assets/img/maquinado-movil.webp" width="840" height="800">
<img src="assets/img/maquinado.webp" alt="" width="1600" height="800" fetchpriority="high">
</picture>
</div>
<div class="contenedor hero-cont">
<div class="hero-txt">
<p class="hero-sobre">Fábrica de productos químicos industriales</p>
<h1>Líder en soluciones químicas</h1>
<p class="lead">Fabricamos productos químicos y ofrecemos tratamiento de superficies, tratamiento de aguas, limpieza y mantenimiento industrial.</p>
<div class="acciones">
<a class="btn btn-claro" href="cotizacion.html">Solicitar cotización</a>
<a class="btn btn-sec" href="productos.html">Ver productos</a>
</div>
</div>
</div>
</section>
<div class="datos"><dl class="contenedor">
<div><dt>Calidad</dt><dd>ISO 9001:2015, certificado por TÜV NORD<a href="nosotros.html#certificados">Ver certificado</a></dd></div>
<div><dt>Trayectoria</dt><dd>Certificados desde 2016</dd></div>
<div><dt>Cotización</dt><dd>Respuesta en menos de 24 horas, en días hábiles</dd></div>
<div><dt>Entrega</dt><dd>En Saltillo, Ramos Arizpe y Monterrey; por paquetería a otras ciudades</dd></div>
</dl></div>

<section class="seccion" aria-labelledby="t-ind">
<div class="contenedor">
<div class="cabeza"><h2 id="t-ind">Productos químicos por industria</h2></div>
<div class="cats inds">@@INDUSTRIAS@@</div>
<div class="por-categoria"><h2>Productos por categoría</h2><div class="cats">@@LISTA@@</div></div>
</div>
</section>

<section class="seccion suave" aria-labelledby="t-serv">
<div class="contenedor">
<div class="cabeza"><h2 id="t-serv">Servicios industriales</h2></div>
<div class="cats cats-3">@@SERVICIOS@@</div>
</div>
</section>

<section class="cierre oscura" aria-labelledby="t-cot">
<div class="contenedor">
<div><h2 id="t-cot">Cuéntenos qué necesita su planta</h2>
<p class="lead">Le respondemos su cotización en menos de 24 horas, en días hábiles.</p></div>
<div class="acciones"><a class="btn btn-claro" href="cotizacion.html">Solicitar cotización</a><a class="btn btn-sec" href="tel:+528444311127">Llamar al (844) 431 11 27</a></div>
</div>
</section>
""", [ORGANIZACION, {
    # Nombre del sitio que Google muestra arriba del título en los resultados
    "@context": "https://schema.org", "@type": "WebSite", "name": "Química Magna de México",
    "alternateName": "Química Magna", "url": DOMINIO + "/"}])

# Cómo se anuncia cada categoría en el título de su página (lo que se lee en Google). El nombre en el sitio no cambia.
TITULO_LINEA = {
    "Desengrasantes": "Desengrasantes industriales",
    "Ácidos y desoxidantes": "Ácidos y desoxidantes industriales",
    "Solventes": "Solventes industriales",
    "Cuidado automotriz": "Anticongelante y cuidado automotriz",
    "Aerosoles": "Aerosoles industriales",
    "Limpieza institucional": "Productos de limpieza institucional",
    "Albercas": "Químicos para albercas",
}
# Texto de cada industria: el mismo de las tarjetas del inicio
TEXTO_INDUSTRIA = {
    "mm": "Desengrasantes de uso rudo, desoxidantes, refrigerantes de corte e inhibidores de corrosión.",
    "au": "Solventes dieléctricos, removedores, anticongelante y productos para el cuidado automotriz.",
    "al": "Limpiadores, desinfectantes yodados y clorados, detergentes y lavatrastes.",
    "in": "Desinfectantes, ceras, shampoos y aromatizantes para oficinas e instituciones.",
}
TITULO_INDUSTRIA = {"in": "Limpieza para oficinas e instituciones"}
H1_PRODUCTOS = "Productos químicos industriales"
def con_ciudades(nombre):
    """Título para Google de las páginas de productos. Lleva las ciudades donde la empresa entrega (Saltillo, Ramos Arizpe
    y Monterrey), porque así se busca: «productos químicos monterrey», «galvanizado en monterrey», «aceite soluble saltillo»
    (sugerencias reales de buscador, 25 dic 2026). Si no caben las tres en 70 caracteres, quedan Saltillo y Ramos Arizpe,
    que es donde están las plantas vecinas. Saltillo va siempre primero."""
    for cola in (" en Saltillo, Ramos Arizpe y Monterrey", " en Saltillo y Ramos Arizpe"):
        if len(nombre + cola) <= 70:
            return nombre + cola
    return nombre + " en Saltillo | Química Magna"


TITULO_PRODUCTOS = con_ciudades("Productos químicos industriales")
ENTREGA = "Entrega en Saltillo, Ramos Arizpe y Monterrey. Cotización en menos de 24 horas, en días hábiles."
# Google corta la descripción a lo que cabe en pantalla (unos 155 caracteres): primero lo propio de la página,
# luego los datos comunes mientras quepan completos, para que no quede una frase cortada a la mitad.
CABE = 155


def resumen(*partes):
    texto = partes[0]
    for x in partes[1:]:
        if x and len(texto) + 1 + len(x) <= CABE:
            texto += " " + x
    return texto


# "en Saltillo" va solo en el título que lee Google y en su descripción, no en los encabezados que lee el cliente:
# quien es de otra ciudad podía pensar que no le envían (lo pidió la empresa el 23 de diciembre de 2026).
def h1_linea(n):
    return TITULO_LINEA.get(n, n)


# Título solo para Google cuando la gente busca el producto con otra palabra (sugerencias de Google México, 24 dic 2026):
# "aceite soluble para maquinado / torno / corte" se busca más que "refrigerante soluble". Es el mismo producto: aceite que se emulsiona en agua.
TITULO_GOOGLE = {"Refrigerantes de corte y antioxidantes": "Refrigerantes de corte y aceite soluble",
                 "Desinfectantes": "Desinfectantes y sanitizantes"}  # "sanitizante" es como muchos clientes buscan un desinfectante


def titulo_linea(n):
    return con_ciudades(TITULO_GOOGLE.get(n, h1_linea(n)))


def h1_industria(k):
    nombre = DATOS["industrias"][k]["nombre"]
    return TITULO_INDUSTRIA.get(k, "Químicos para la industria " + nombre.lower())


def titulo_industria(k):
    return con_ciudades(h1_industria(k))


ENTERA = ' class="entera"'


def de_linea(n):
    """Productos que se muestran en una categoría: los suyos y los que el catálogo también pone ahí ("tambienEn").
    Si la categoría tiene "orden", ese manda; si no, el orden de datos.json."""
    lista = [p for p in PRODUCTOS if p["linea"] == n or n in p.get("tambienEn", [])]
    orden = DATOS["lineas"][n].get("orden")
    if orden:
        assert sorted(orden) == sorted(p["id"] for p in lista), f"{n}: el orden no coincide con sus productos"
        pos = {i: k for k, i in enumerate(orden)}
        lista.sort(key=lambda p: pos[p["id"]])
    else:
        assert all(p["linea"] == n for p in lista), f"{n}: tiene productos de otra categoría y le falta su orden"
    return lista


def cuantos(n):
    return "1 producto" if n == 1 else f"{n} productos"


def mini(src):
    """Miniatura (-m.webp, 220 px de lado mayor) de una foto que se muestra chica: filas de producto y lista de tratamientos.
    La foto completa de 360 a 630 px pesaba de 3 a 5 veces más para verse a 68 px (medido el 25 dic 2026)."""
    m = src[:-5] + "-m.webp"
    return m if src.endswith(".webp") and (RAIZ / m).exists() else src


def fila_html(p, h, sin_etiquetas, omitir=""):
    """Un producto en la lista. Es el mismo HTML que arma assets/js/app.js (función fila), para que la página ya venga completa."""
    href, img = url_producto(p["id"]), p.get("foto") or (DATOS["lineas"][p["linea"]]["img"] if DATOS["opciones"].get("fotoDeCategoriaEnTarjetas") else "")
    foto = (f'<a class="prod-foto" href="{href}" tabindex="-1" aria-hidden="true"><img class="entera" src="{esc(mini(img))}" alt="" loading="lazy" width="160" height="160"></a>'
            if img else f'<a class="prod-foto icono i-{icono(p)}" href="{href}" tabindex="-1" aria-hidden="true"></a>')
    return (f'<article class="prod con-foto">{foto}<div class="prod-txt"><{h}><a class="nombre" href="{href}">{esc(p["nombre"])}</a></{h}>'
            f'<p>{esc(p["descripcion"])}</p>{"" if sin_etiquetas else etiquetas(p, omitir)}</div>'
            f'<div class="prod-acc"><button class="btn btn-sec btn-chico" type="button" data-agregar="{esc(p["id"])}">Agregar a cotización<span class="sr">: {esc(p["nombre"])}</span></button></div></article>')


def lista_html(lista, h, omitir=""):
    clave = lambda p: (tuple(k for k in p["industrias"] if k != omitir), bool(p["biodegradable"]))
    iguales = len(lista) > 1 and all(clave(p) == clave(lista[0]) for p in lista)
    return '<div class="prods fotos">' + "".join(fila_html(p, h, iguales, omitir) for p in lista) + "</div>"


# Fotos de tarjeta: en celular se ven a 92 px, así que el navegador puede pedir una versión de 320 px de ancho
# en lugar de la de 800 (25 dic 2026). src/anchos.json guarda el ancho real de cada foto grande que tiene versión chica.
_ANCHOS = json.loads(Path(__file__).with_name("anchos.json").read_text(encoding="utf-8")) if Path(__file__).with_name("anchos.json").exists() else {}


# Fotos de tarjeta: el navegador elige la versión que corresponde al ancho con que se muestra y a la pantalla.
# Los anchos de "sizes" salen de medir cada cuadrícula de 601 a 1920 px (25 dic 2026): antes, en computadora,
# cada tarjeta de 222 a 384 px bajaba la foto de 800 px (PageSpeed: 1,096 KiB de más en el inicio).
_VARIANTES = (320, 480, 640)
_SIZES = {
    "cats": "(max-width: 600px) 92px, (max-width: 760px) 320px, (max-width: 1023px) 280px, 230px",
    "inds": "(max-width: 600px) 92px, (max-width: 699px) 290px, (max-width: 1023px) 230px, 285px",
    "cats-3": "(max-width: 760px) 92px, (max-width: 1023px) 280px, (max-width: 1179px) 365px, 384px",
}


_PROPORCION = {}
def _tamanos(src, tipo, entera=False):
    """El atributo sizes. Las tarjetas son 4:3 y la foto las llena (object-fit: cover). Una foto panorámica
    se recorta por los lados y se escala por su altura: para verse nítida necesita más ancho que el del recuadro.
    Si la foto se muestra entera (object-fit: contain), cabe en el ancho del recuadro y no hace falta más."""
    if entera:
        return _SIZES[tipo]
    if src not in _PROPORCION:
        from PIL import Image
        with Image.open(RAIZ / src) as im:
            _PROPORCION[src] = im.width / im.height
    k = _PROPORCION[src] / (4 / 3)
    if k < 1.15:
        return _SIZES[tipo]
    # solo los tamaños (lo que va antes de cada coma o al final), no las condiciones entre paréntesis
    return re.sub(r"(\d+)px(?=\s*(?:,|$))", lambda m: f"{round(int(m.group(1)) * k)}px", _SIZES[tipo])


def fuentes(src, tipo="cats", entera=False):
    """Atributos srcset y sizes para una foto de tarjeta, con las versiones reducidas que existan."""
    if src not in _ANCHOS:
        return ""
    cand = [f"{src[:-5]}-{v}.webp {v}w" for v in _VARIANTES if (RAIZ / f"{src[:-5]}-{v}.webp").exists()]
    cand.append(f"{src} {_ANCHOS[src]}w")
    return f' srcset="{", ".join(cand)}" sizes="{_tamanos(src, tipo, entera)}"'


def tarjeta_linea(n, actual=""):
    """Una categoría con su foto. La misma tarjeta en Inicio, en Productos y al final de cada categoría o industria."""
    c = DATOS["lineas"][n]
    return (f'<a class="cat" href="{url_linea(n)}" data-linea="{esc(n)}" aria-current="{"true" if n == actual else "false"}">'
            f'<span class="cat-foto"><img{ENTERA if c.get("ajuste") == "entera" else ""} src="{esc(c["img"])}"{fuentes(c["img"], entera=c.get("ajuste") == "entera")} alt="" loading="lazy" width="400" height="300">'
            f'<span class="cat-cuantos">{cuantos(len(de_linea(n)))}</span></span><span class="cat-nombre">{esc(n)}</span>'
            f'<span class="cat-texto">{esc(c["texto"])}</span><span class="cat-num"><span class="en-rejilla">Ver categoría</span><span class="en-lista">Ver {cuantos(len(de_linea(n)))}</span><span class="va" aria-hidden="true">→</span></span></a>')


FOTO_INDUSTRIA = {"mm": "ind-metalmecanica", "au": "ind-automotriz", "al": "ind-alimenticia", "in": "ind-institucional"}


def tarjeta_industria(k, actual=""):
    """Una industria con su foto: igual que una categoría, con la línea del color de la industria."""
    n = sum(1 for p in PRODUCTOS if k in p["industrias"])
    return (f'<a class="cat c-{k}" href="{url_industria(k)}" data-industria="{k}" aria-current="{"true" if k == actual else "false"}">'
            f'<span class="cat-foto"><img src="assets/img/{FOTO_INDUSTRIA[k]}.webp"{fuentes("assets/img/" + FOTO_INDUSTRIA[k] + ".webp", "inds")} alt="" loading="lazy" width="400" height="300">'
            f'<span class="cat-cuantos">{cuantos(n)}</span></span><span class="cat-nombre">{esc(DATOS["industrias"][k]["nombre"])}</span>'
            f'<span class="cat-texto">{esc(TEXTO_INDUSTRIA[k])}</span><span class="cat-num"><span class="en-rejilla">Ver productos</span><span class="en-lista">Ver {cuantos(n)}</span><span class="va" aria-hidden="true">→</span></span></a>')


# Productos y servicios se enlazan entre sí (24 dic 2026): quien busca un ácido puede necesitar el decapado, y al revés.
# Solo donde el servicio de verdad corresponde a esos productos.
SERVICIO_AFIN = {
    "Desengrasantes": 'También ofrecemos servicios de <a href="desengrasado.html">desengrasado de piezas</a>, <a href="limpieza-y-mantenimiento-industrial.html">limpieza y mantenimiento industrial</a>.',
    "Ácidos y desoxidantes": 'También ofrecemos servicios de <a href="decapado.html">decapado</a> y <a href="pasivado.html">pasivado</a> de piezas metálicas.',
    "Limpieza institucional": 'También ofrecemos servicios de <a href="limpieza-y-mantenimiento-industrial.html">limpieza y mantenimiento industrial</a>.',
    "Químicos para tratamiento de agua": 'También ofrecemos servicios de <a href="tratamiento-de-aguas.html">tratamiento de aguas</a> y <a href="analisis-de-agua.html">análisis de laboratorio</a>.',
    "mm": 'También ofrecemos servicios de <a href="tratamiento-de-superficies.html">tratamiento de superficies</a> para piezas metálicas.',
    "au": 'También ofrecemos servicios de <a href="tratamiento-de-superficies.html">tratamiento de superficies</a> para piezas metálicas.',
}


def catalogo_html(linea="", industria=""):
    """Cuerpo del catálogo. Sin argumentos es productos.html; con una categoría o industria, su página propia con la lista ya escrita."""
    tarjetas = "".join(tarjeta_linea(n, linea) for n in DATOS["lineas"])
    chips = "".join(tarjeta_industria(k, industria) for k in DATOS["industrias"] if any(k in p["industrias"] for p in PRODUCTOS))
    resultados, marca = "", ""
    h1 = h1_linea(linea) if linea else h1_industria(industria) if industria else H1_PRODUCTOS
    # Página de una categoría o industria: mismo acomodo que la de un servicio (ruta, título, entrada, contenido y, al final, lo demás)
    propia = bool(linea or industria)
    nombre = linea or ("Industria " + DATOS["industrias"][industria]["nombre"].lower() if industria else "")
    entrada = DATOS["lineas"][linea]["texto"] if linea else TEXTO_INDUSTRIA[industria] if industria else ""
    ruta = f"""
<nav class="migas contenedor" id="ruta" aria-label="Ruta"><ol><li><a href="./">Inicio</a></li><li><a href="productos.html">Productos</a></li><li aria-current="page">{esc(nombre)}</li></ol></nav>""" if propia else ""
    if linea:
        lista = de_linea(linea)
        marca = f' data-linea="{esc(linea)}"'
        tambien = DATOS["lineas"][linea].get("tambien") or []
        vea = ('<p class="tambien vea">Vea también: ' + " · ".join(f'<a href="{url_linea(x)}">{esc(x)}</a>' for x in tambien) + "</p>") if tambien else ""
        resultados = (f'<div class="cabeza res-cabeza"><div><h2 id="t-res" class="sr">{esc(linea)}</h2><p class="nota" id="conteo">{cuantos(len(lista))}</p></div></div>'
                      + vea + lista_html(lista, "h3"))
    elif industria:
        lista = [p for p in PRODUCTOS if industria in p["industrias"]]
        marca = f' data-industria="{esc(industria)}"'
        grupos, ng = "", 0
        for n in DATOS["lineas"]:
            g = [p for p in lista if p["linea"] == n]
            if not g:
                continue
            ng += 1
            grupos += (f'<h3 class="grupo-t"><button type="button" data-grupo="{esc(n)}" aria-expanded="false" aria-controls="g-{ng}"><span class="grupo-f"><b>{esc(n)}</b> <span class="g-ver">Ver {cuantos(len(g))}</span><span class="g-cerrar">Cerrar</span>'
                       f'<i aria-hidden="true"></i></span></button></h3><div class="grupo-c" id="g-{ng}" hidden="until-found">{lista_html(g, "h4", industria)}</div>')
        resultados = (f'<div class="cabeza res-cabeza"><div><h2 id="t-res" class="sr">Industria {esc(DATOS["industrias"][industria]["nombre"].lower())}</h2><p class="nota" id="conteo">{cuantos(len(lista))}</p></div></div>'
                      + grupos)
    sin_js = "" if (linea or industria) else ('<noscript><div class="indice"><p>Lista de productos:</p>\n<ul>'
        + "".join(f'<li><a href="{url_producto(x["id"])}">{esc(x["nombre"])}</a></li>' for x in sorted(PRODUCTOS, key=lambda x: x["nombre"].lower())) + "</ul>\n</div></noscript>\n")
    resultados_div = f"""<div class="resultados" id="resultados" aria-live="polite">{resultados}</div>
"""
    return f"""{ruta}
<section class="seccion pagina">
<div class="contenedor{" propia" if propia else ""}" id="catalogo"{marca}>
<div class="cabeza col"><h1 id="t-pagina">{esc(h1)}</h1>{f'<p class="lead" id="t-entrada">{esc(entrada)}</p>' if propia else ""}{f'<p class="texto-apoyo" id="t-afin">{SERVICIO_AFIN[linea or industria]}</p>' if (linea or industria) in SERVICIO_AFIN else ""}</div>
{resultados_div + ENTREGA if propia else ""}<h2 class="h2-m cats-t" id="t-cat">{"Otras categorías" if linea else "Elija una categoría"}</h2>
<div class="cats" id="categorias">{tarjetas}</div>
<div class="rutas por-industria"><h2 class="h2-m" id="t-inds">{"Otras industrias" if industria else "Elija una industria"}</h2><div class="cats inds" id="industrias">{chips}</div></div>
{"" if propia else resultados_div}{sin_js}</div>
</section>
"""


# Zona de entrega, en cada página de categoría e industria (dato confirmado por la empresa)
ENTREGA = '<p class="texto-apoyo entrega" id="t-entrega">Entregamos en Saltillo, Ramos Arizpe y Monterrey, y enviamos por paquetería a otras ciudades.</p>\n'


def migas_ld(*pasos):
    """Ruta de la página en el formato que lee Google (Inicio > Productos > …)."""
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": nombre, "item": DOMINIO + "/" + ruta} for i, (nombre, ruta) in enumerate(pasos, 1)]}


def preguntas_ld(pares):
    """Preguntas y respuestas visibles en la página, en el formato que leen los buscadores y los asistentes (FAQPage)."""
    limpio = lambda t: html_lib.unescape(re.sub(r"<[^>]+>", "", t))
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": limpio(q), "acceptedAnswer": {"@type": "Answer", "text": limpio(a)}} for q, a in pares]}


def lista_ld(nombre, lista):
    return {"@context": "https://schema.org", "@type": "ItemList", "name": nombre, "numberOfItems": len(lista), "itemListElement": [
        {"@type": "ListItem", "position": i, "name": p["nombre"], "url": DOMINIO + "/" + url_producto(p["id"])} for i, p in enumerate(lista, 1)]}


# La portada enlaza a las categorías por su nombre completo
_i = list(PAGINAS["index.html"])
_i[3] = (_i[3].replace("@@NUM@@", str(len(PRODUCTOS))).replace("@@CATS@@", str(len(DATOS["lineas"])))
         .replace("@@INDUSTRIAS@@", "".join(tarjeta_industria(k) for k in DATOS["industrias"]))
         .replace("@@LISTA@@", "".join(tarjeta_linea(n) for n in DATOS["lineas"])))
PAGINAS["index.html"] = tuple(_i)

PAGINAS["productos.html"] = (TITULO_PRODUCTOS,
 "Productos químicos industriales en Saltillo: desengrasantes, ácidos, solventes, refrigerantes de corte, desinfectantes, aerosoles y químicos para agua.",
 "productos.html", catalogo_html(), migas_ld(("Inicio", ""), ("Productos", "productos.html")))

# Una página por categoría y una por industria: mismo catálogo, con su lista ya escrita, su título y su dirección propia
CATALOGO = {"productos.html"}
for _n, _c in DATOS["lineas"].items():
    _l = de_linea(_n)
    PAGINAS[url_linea(_n)] = (esc(titulo_linea(_n)), esc(resumen(_c["texto"], cuantos(len(_l)).capitalize() + ".", "Entrega en Saltillo, Ramos Arizpe y Monterrey.", "Cotización en menos de 24 horas, en días hábiles.")), url_linea(_n), catalogo_html(linea=_n),
                              [migas_ld(("Inicio", ""), ("Productos", "productos.html"), (_n, url_linea(_n))), lista_ld(_n, _l)])
    CATALOGO.add(url_linea(_n))
for _k, _v in DATOS["industrias"].items():
    _l = [p for p in PRODUCTOS if _k in p["industrias"]]
    if not _l:
        continue
    PAGINAS[url_industria(_k)] = (esc(titulo_industria(_k)), esc(resumen(TEXTO_INDUSTRIA[_k], cuantos(len(_l)).capitalize() + ".", "Entrega en Saltillo, Ramos Arizpe y Monterrey.", "Cotización en menos de 24 horas, en días hábiles.")), url_industria(_k), catalogo_html(industria=_k),
                                  [migas_ld(("Inicio", ""), ("Productos", "productos.html"), ("Industria " + _v["nombre"].lower(), url_industria(_k))), lista_ld("Industria " + _v["nombre"].lower(), _l)])
    CATALOGO.add(url_industria(_k))

PAGINAS["producto.html"] = ("Producto | Química Magna de México", "Ficha de producto.", "productos.html", """
<section class="seccion"><div class="contenedor pila" id="redir-producto"><h1>Abriendo el producto…</h1><p>Si no se abre, vaya al <a href="productos.html">catálogo</a>.</p></div></section>
""", None)


# Qué es cada producto con nombre propio, para su título en Google. Sale de su descripción del catálogo; los que ya se
# llaman por lo que son (Ácido muriático, Anticongelante…) llevan "en Saltillo", como las categorías y los servicios.
# Cómo se dice cada juego de presentaciones en la descripción para Google (la segunda forma es más corta, por si no cabe)
_FRASE_PRESENTACIONES = {
    ("Galón", "Porrón", "Tambo", "Contenedor"): ("En galón, porrón de 20 litros, tambo y contenedor.", "En galón, porrón, tambo y contenedor."),
    ("Caja con 12 piezas",): ("Se vende por caja con 12 piezas.",),
    ("Saco de 25 kg",): ("En saco de 25 kg.",),
    ("Galón",): ("En galón de 4 litros.",),
    ("Galón", "Porrón"): ("En galón y porrón de 20 litros.",),
}

TIPO_PRODUCTO = {
    "magno-grass-super": "desengrasante industrial",
    "magno-grass-sw": "desengrasante para pisos y motores",
    "magno-clean-mdi": "detergente desengrasante",
    "magno-solv-f4": "desengrasante con solventes",
    "magno-solv-f3": "emulsificante para motores",
    "magno-sprex-i": "limpiador alcalino granulado",
    "brazo-magno": "limpiador de superficies metálicas",
    "limpia-manos-exfoliante": "quita grasa",
    "crema-exfoliante": "desengrasante para manos",
    "remove-magno-f1": "desoxidante para metales",
    "magno-clean-ox": "removedor de óxido",
    "magno-dex-5000": "desincrustante ácido",
    "magno-dex-3000": "removedor de óxido sin ácido",
    "magno-bright-fc": "limpiador de aluminio",
    "magno-bright-fc-plus": "limpiador de aluminio",
    "magno-clean-inox": "abrillantador de metales",
    "nital-5": "solución para ataque de metales",
    "magno-coolant-sm": "aceite soluble para corte",
    "magno-coolant-smd02": "refrigerante semisintético",
    "magno-coolant-alc-1-em": "aceite soluble para maquinado",  # «emulsionable en agua para mecanizado»: en México se busca «aceite soluble para maquinado»
    "magno-coolant-s": "refrigerante para esmerilado",
    "stamp-press-magno": "compuesto semisintético",
    "antiox-sf900": "antioxidante para metales",
    "antiox-sf-pr": "antioxidante para metales",
    "antiox-f1-magno": "inhibidor de corrosión",
    "antiox-t-ol": "protector contra la corrosión",
    "antiox-lpu": "inhibidor de corrosión",
    "antiox-t1-magno": "inhibidor de corrosión",
    "agua-glicol-magno": "fluido térmico",
    "aflojatodo-magno": "lubricante penetrante",
    "dielectrol-28": "solvente dieléctrico industrial",
    "magno-tronick": "limpiador de contactos electrónicos",  # el catálogo: «limpia y protege componentes electrónicos y contactos sensibles»
    "removedor-mk3": "quita adhesivos y barniz",
    "magno-roll-f1": "brillo para tableros y llantas",
    "magno-roll-f2": "abrillantador de llantas",
    "electroklyn": "limpiador de contactos",  # el catálogo: «controles de precisión, tableros de circuito y cajas de contacto»
    "dielect-nf": "limpiador de motores",
    "limpiador-magno": "para equipo eléctrico",
    "solvetronico": "solvente dieléctrico",
    "desmosil": "desmoldante de silicón",
    "carboklyn": "limpiador de carburador",
    "antispatter": "antisalpicaduras para soldadura",  # así se busca en español; el catálogo: «evita las perlas de soldadura»
    "antiadherente-ls": "desmoldante",
    "espum-act": "espuma limpiadora",
    "fabuloso-magno": "para pisos y baños",
    "magno-kloro": "hipoclorito de sodio",
    "magno-pin-50": "limpiador desinfectante para pisos",
    "magno-germ": "desinfectante para pisos y cocinas",
    "magno-grass-iodado": "limpiador con yodo",
    "magno-yodo": "limpiador yodóforo",
    "shampoo-minsa": "limpiador multisuperficies",
    "magno-sarr": "limpiador para baños",
    "lustra-pisos": "limpieza en seco",
    "deter-h-plus-magno": "detergente para ropa",
    "deteroxi-magno": "detergente para ropa",
    "softly-magno": "suavizante de telas",
    "alto-brillo": "para oficinas y hogar",
    "magno-carpet": "limpiador de alfombras",
    "aceite-polish": "para limpiar muebles",
    "aromas": "aromatizante para vehículos",
    "tca-3-magno": "para agua de enfriamiento",
    "magno-biocida-20": "para torres de enfriamiento",
    "tcc-3-magno": "para circuitos cerrados de agua",
    "magno-scaling": "antiescalante para agua",
    "sequest-magno": "antiincrustante para agua",
    "magno-flock-1290": "para aguas emulsificadas",
    "magno-flock-1201": "para aguas residuales",
    "magno-clean-mac": "limpiador de membranas",
    "magno-clean-35-al": "limpiador de serpentines",
    "magno-clean-35-ac": "limpiador ácido de serpentines",
    "estabilizador-ph": "para albercas",
    "alguicida-clarificador": "para albercas",
    "clarificador-l": "para albercas",
    "alguicida-l": "para albercas",
}


def pagina_producto(p):
    """Página propia de cada producto: todo el contenido va en el HTML, para que cargue rápido y Google la lea completa."""
    linea = p["linea"]
    foto = p.get("foto")
    foto_linea = DATOS["lineas"][linea].get("fotoProducto")
    if foto:
        fig = f'<figure class="foto-prod entera"><img fetchpriority="high" src="{esc(foto)}" alt="Envase de {esc(p["nombre"])} con su etiqueta" width="{p.get("fotoAncho", 400)}" height="{p.get("fotoAlto", 500)}"></figure>'
    elif foto_linea:
        fig = f'<figure class="foto-prod entera ilustrativa"><img fetchpriority="high" src="{esc(foto_linea)}" alt="{esc(linea)}" width="1034" height="511"><figcaption>{esc(linea)}. Imagen ilustrativa.</figcaption></figure>'
    else:
        fig = ('<figure class="foto-prod ilustrativa"><img fetchpriority="high" src="assets/img/presentaciones.webp" alt="Galón, porrón, tambo y contenedor en el almacén" width="725" height="336">'
               "<figcaption>Presentaciones disponibles. Imagen ilustrativa.</figcaption></figure>")
    pres = p["presentaciones"]
    # Ninguna presentación viene marcada: el cliente la elige, para que no se vaya una que no pidió
    radios = "".join(
        f'<label><input type="radio" name="presentacion" value="{esc(x)}"><span><b>{esc(x)}</b>'
        + (f'<small>{esc(DATOS["capacidades"][x])}</small>' if x in DATOS["capacidades"] and not p.get("sinLitros") else "") + '</span></label>' for x in pres
    )
    eleccion = (f'<fieldset class="grupo" id="f-pres"><legend>Elija la presentación</legend><div class="presentaciones">{radios}</div></fieldset>' if len(pres) > 1
                else f'<p class="una-pres">Presentación: <b>{esc(pres[0])}</b></p>')
    ficha = p.get("ficha")
    doc_ficha = (
        f'<a href="{esc(ficha)}"><span><strong>Ficha técnica</strong><small>Propiedades, dilución y modo de uso</small></span><span class="accion">Ver PDF →</span></a>' if ficha else
        f'<a href="{esc(whats("Hola, tengo una duda sobre " + p["nombre"] + "."))}"><span><strong>¿Dudas sobre este producto?</strong><small>Uso, dilución o compatibilidad</small></span><span class="accion">' + ICONO_WHATS + 'Preguntar por WhatsApp →</span></a>'
    )
    hoja = "" if p.get("sinHoja") else '<p class="nota doc-info">La hoja de datos de seguridad (HDS, NOM-018-STPS-2015) se entrega con su compra. Si su planta la necesita antes para aprobar el producto, pídala con su cotización. La ficha técnica se envía por correo a solicitud.</p>'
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
    # El mismo renglón del catálogo, con "Ver producto" en vez de "Agregar" para no competir con el botón de esta página
    relacionados = re.sub(r'<button class="btn btn-sec btn-chico"[^>]*data-agregar="([^"]+)">Agregar a cotización(<span class="sr">.*?</span>)</button>',
                          lambda m: f'<a class="btn btn-sec btn-chico" href="{url_producto(m[1])}">Ver producto{m[2]}</a>', '<div class="prods fotos">' + "".join(fila_html(x, "h3", True) for x in rel) + "</div>")
    cuerpo = f"""<nav class="migas contenedor" aria-label="Ruta"><ol><li><a href="./">Inicio</a></li><li><a href="productos.html">Productos</a></li><li><a href="{url_linea(linea)}">{esc(linea)}</a></li><li aria-current="page">{esc(p["nombre"])}</li></ol></nav>
<div class="contenedor" id="ficha" data-id="{esc(p["id"])}">
<div class="ficha">
{fig}
<div class="ficha-info">
<div>{etiquetas(p)}</div>
<h1>{esc(p["nombre"])}</h1>
<p class="lead">{esc(p["descripcion"])}</p>
<p class="plazo"><b>Cotización en menos de 24 horas, en días hábiles</b><span class="nota">El precio depende de la presentación y el volumen. Entregamos en Saltillo, Ramos Arizpe y Monterrey, y enviamos por paquetería a otras ciudades.</span></p>
<form id="f-form" class="pila" novalidate>
{eleccion}
<div class="acciones abajo">
<label class="campo corto{" piezas" if len(pres) == 1 else ""}">{("Cantidad (" + DATOS["unidades"][pres[0]][-1] + ")") if len(pres) == 1 and pres[0] in DATOS["unidades"] else "Cantidad"}<input id="f-cant" type="number" min="1" max="9999" value="1" inputmode="numeric"></label>
<button class="btn" type="submit">Agregar a mi cotización</button>
</div>
<p class="mensaje" id="f-ok" hidden role="status">Agregado. <a href="cotizacion.html">Ver mi cotización</a></p>
</form>
<div class="docs" id="documentos">
{doc_ficha}
{hoja}
</div>
</div>
</div>
</div>
{datos_prod}<section class="seccion suave">
<div class="contenedor"><h2 class="mb h2-m">Otros productos de {esc(linea)}</h2><div class="resultados simple">{relacionados}</div>
<p class="rutas"><a href="{url_linea(linea)}">Ver todos los productos de {esc(linea)}</a></p></div>
</section>
"""
    # Sin marcado "Product": Google lo pide con precio, reseñas o calificación, y aquí no se publican precios;
    # sin eso, Search Console lo marca como error. Las migas sí le sirven para mostrar la ruta.
    ld = [migas_ld(("Inicio", ""), ("Productos", "productos.html"), (linea, url_linea(linea)), (p["nombre"], url_producto(p["id"])))]
    # Título: nombre y qué es, para quien busca "removedor de óxido" sin conocer la marca
    tipo = TIPO_PRODUCTO.get(p["id"], "")
    titulo = p["nombre"] + (" en Saltillo" if not tipo else " " + tipo if tipo.startswith("para ") else ": " + tipo) + " | Química Magna"
    # Si otro producto tiene la misma descripción (el catálogo la repite), se antepone el nombre para que Google las distinga
    base = p["descripcion"]
    if sum(1 for q in PRODUCTOS if q["descripcion"] == base) > 1:
        base = f'{p["nombre"]}: {base[0].lower()}{base[1:]}'
    # Después del renglón del catálogo va lo que la gente agrega al buscar un producto (sugerencias reales de buscador,
    # 25 dic 2026): el tamaño («20 litros», «galón»), la ciudad y la hoja de seguridad («hds»). Entra lo que quepa, en ese orden.
    desc = base
    for frase in _FRASE_PRESENTACIONES[tuple(p.get("presentaciones") or DATOS["presentacionesBase"])]:
        if len(desc) + 1 + len(frase) <= CABE:
            desc += " " + frase
            break
    desc = resumen(desc, "Entrega en Saltillo, Ramos Arizpe y Monterrey.", "" if p.get("sinHoja") else "Con hoja de seguridad (HDS).",
                   "Cotización en menos de 24 horas, en días hábiles.")
    return esc(titulo), esc(desc), url_producto(p["id"]), cuerpo, ld, whats("Hola, me interesa " + p["nombre"] + ". ¿Me pueden ayudar?")


# Servicios y lo que incluye cada uno. servicios.html presenta los tres y cada uno tiene su página, sin repetir el contenido:
# en Google, la página vieja de pavonado salía en 1.er lugar y la del laboratorio en 2.º (23 dic 2026). Una página por
# servicio conserva esos lugares mejor que mandar todo a una página general.
# Las plantas de capital extranjero los piden por su nombre en inglés: el buscador también los reconoce
EN_INGLES = {"superficies": "black oxide zinc plating yellow chromate pickling phosphating passivation paint stripping degreasing metal finishing surface treatment recubrimientos metalicos galvanoplastia",
             "mantenimiento": "industrial cleaning naves nave lavado lavar tanque", "aguas": "water treatment water analysis"}
# Cada servicio: (id, nombre, foto, unidad, descripción, opción del formulario, nota extra en HTML o None, lista).
# Para ponerle foto propia a un tratamiento, agregue un tercer dato con la ruta de la imagen.
SERVICIOS = [
    ("superficies", "Tratamiento de superficies", "assets/img/galvanizado.webp", "tratamientos",
     "Recubrimientos y acabados que protegen las piezas metálicas contra la corrosión.",
     "Tratamiento de superficies",
     '¿No sabe cuál necesita? <a href="que-tratamiento-necesita-su-pieza.html">Compare los tratamientos</a>.<br>Si solo necesita el producto, vea <a href="acidos-y-desoxidantes.html">Ácidos y desoxidantes</a> y <a href="desengrasantes.html">Desengrasantes</a>.', [
        # Orden: de lo más buscado a lo menos buscado en Google México, 2016 a 2026 (Google Trends, 24 dic 2026).
        # Tropicalizado va junto a zincado porque se aplica sobre él. "Decapado" y "despintado" también se buscan para pisos,
        # cabello o ropa; por eso van después de pasivado.
        ("Pavonado", "Acabado negro azulado para piezas de hierro o acero al carbón. Mejora el aspecto y evita la corrosión.", "assets/img/serv/pavonado.webp"),
        ("Zincado", "Depósito de zinc de apariencia brillante que protege el acero de la corrosión.", "assets/img/serv/zincado.webp"),
        ("Tropicalizado", "Sellado final sobre el zincado, muy resistente al agua, para piezas expuestas a la intemperie.", "assets/img/serv/tropicalizado.webp"),
        ("Pasivado", "Elimina químicamente la contaminación metálica de la superficie del acero inoxidable y regenera su capa pasiva.", "assets/img/serv/pasivado.webp"),
        ("Decapado", "Elimina impurezas o recubrimientos de las piezas metálicas.", "assets/img/serv/decapado.webp"),
        ("Despintado", "Elimina la pintura superficial de las piezas sin afectar sus propiedades.", "assets/img/serv/despintado.webp"),
        ("Fosfatizado", "Barrera química contra la corrosión que además aumenta la adherencia de la pintura.", "assets/img/serv/fosfatizado.webp"),
        ("Desengrasado", "Remueve grasas y aceites de la superficie con un desengrasante alcalino que no afecta el material.", "assets/img/serv/desengrasado.webp"),
     ]),
    ("mantenimiento", "Limpieza y mantenimiento industrial", "assets/img/servicio-campo.webp", "servicios",
     "Limpieza profunda y mantenimiento de fábricas, naves y plantas industriales, bodegas y sus equipos.",
     "Limpieza y mantenimiento industrial",
     'Registro REPSE ARR3191/2024.<br>Si solo necesita el producto, vea <a href="desengrasantes.html">Desengrasantes</a> y <a href="limpieza-institucional.html">Limpieza institucional</a>.', [
        ("Pisos industriales de concreto", "Limpieza y descontaminación de pisos de concreto."),
        ("Domos y ductos de extracción", "Limpieza de domos y de ductos de extracción."),
        ("Derrames químicos", "Limpieza de derrames químicos."),
        ("Equipos industriales", "Mantenimiento y reparación de equipos, como intercambiadores de calor."),
        ("Cisternas, tanques y espacios confinados", "Limpieza y mantenimiento de cisternas, fosas, hornos y tanques."),
        ("Comedores y cocinas industriales", "Mantenimiento de extractores de campana, lavalozas, conservadores calientes, cortinas de aire, planchas, hornos, estufones, baños maría, cuartos de conservación, cámaras de congelación, refrigeradores, tinacos, pisos y máquinas de hielo."),
     ]),
    ("aguas", "Tratamiento de aguas", "assets/img/tratamiento-agua.webp", "servicios",
     "Análisis de laboratorio, equipos, pólizas de mantenimiento y agua de proceso.",
     "Tratamiento de aguas y análisis de laboratorio",
     'Si solo necesita el producto, vea <a href="quimicos-para-tratamiento-de-agua.html">Químicos para tratamiento de agua</a> y <a href="albercas.html">Albercas</a>.', [
        ("Análisis de laboratorio", "Análisis fisicoquímicos y microbiológicos de agua, con los parámetros de la NOM-001, la NOM-002 y la NOM-003 de SEMARNAT, y de la NOM-127-SSA1 para agua de uso y consumo humano. También analizamos muestras de procesos industriales. El tiempo de entrega depende del análisis."),
        ("Equipos e instalación", "Venta e instalación de equipos para plantas tratadoras de agua. Un técnico lo acompaña durante la compra y la instalación."),
        ("Póliza integral de mantenimiento", "Asesoría técnica y visita semanal de personal calificado. Caracterizamos su agua en nuestro laboratorio."),
        ("Agua de proceso y consumibles", "Agua destilada, desionizada, de ósmosis y suavizada; sal en pellet, tiras indicadoras de pH y consumibles de ósmosis."),
     ]),
]


def _par(n, que):
    f = lambda cuando, rot: (f'<figure><img src="assets/img/serv/limpieza-{n}-{cuando}.webp" alt="{que}, {rot.lower()} de la limpieza" loading="lazy" width="256" height="192">'
                             f'<figcaption>{rot}</figcaption></figure>')
    return f'<div class="ad-par">{f("antes", "Antes")}{f("despues", "Después")}</div>'


# Fotos reales de limpiezas hechas por la empresa (de su sitio actual). Están en baja resolución: por eso se muestran chicas.
ANTES_DESPUES = ('<div class="antes-despues"><h2 class="h2-m">Antes y después de una limpieza</h2>'
                 '<div class="ad-pares">' + _par(1, "Equipo industrial") + _par(2, "Intercambiador de calor") + '</div></div>')


# Página de cada servicio: archivo, título para Google (60 caracteres o menos), h1 y descripción para Google
PAGINA_SERVICIO = {
    "superficies": ("tratamiento-de-superficies.html", "Tratamiento de superficies metálicas en Saltillo | Química Magna", "Tratamiento de superficies",
        "Recubrimientos metálicos y tratamiento de piezas en Saltillo: pavonado, zincado o galvanizado electrolítico, tropicalizado, pasivado, decapado y fosfatizado."),
    "mantenimiento": ("limpieza-y-mantenimiento-industrial.html", "Limpieza industrial en Saltillo | Química Magna", "Limpieza y mantenimiento industrial",
        "Limpieza industrial de pisos, domos, ductos, derrames y espacios confinados en Saltillo, y mantenimiento de equipos y comedores industriales. Registro REPSE."),
    "aguas": ("tratamiento-de-aguas.html", "Tratamiento de agua en Saltillo | Química Magna", "Tratamiento de aguas",
        "Equipos e instalación para plantas tratadoras de agua, pólizas de mantenimiento, análisis de laboratorio y agua de proceso en Saltillo. Pida su cotización."),
}


def url_servicio(sid):
    return PAGINA_SERVICIO[sid][0]


# En la lista de servicios conviene nombrar los tratamientos: es lo que la gente busca
TEXTO_TARJETA = {"superficies": "Pavonado, zincado, tropicalizado, pasivado, decapado, despintado, fosfatizado y desengrasado."}


def tarjetas_servicio(sin=""):
    return "\n".join(
        f'<a class="cat" href="{url_servicio(sid)}" data-servicio="{sid}">'
        f'<span class="cat-foto"><img src="{img}"{fuentes(img, "cats-3")} alt="" loading="lazy" width="400" height="300"></span><span class="cat-nombre">{nombre}</span>'
        f'<span class="cat-texto">{TEXTO_TARJETA.get(sid, desc)}</span><span class="cat-num">Ver {len(items)} {unidad}<span class="va" aria-hidden="true">→</span></span></a>'
        for sid, nombre, img, unidad, desc, tipo, extra, items in SERVICIOS if sid != sin)


# Página propia para los servicios que más se buscan (23 dic 2026). En el estudio de Whitespark 2026, tener una página por
# servicio es el factor n.º 1 en los resultados locales de Google. Todo sale del catálogo 2026 y de los textos ya aprobados;
# lo que falta (tamaño máximo, tiempos, toma de muestras) está en las preguntas Q88 a Q91.
# archivo: (servicio general, nombre, título, descripción para Google, h1, entrada, bloques, qué enviar)
# En los tratamientos, el h1 y la descripción empiezan con "Servicio de": así lo escribe quien busca sin poner la ciudad
# ("servicio de zincado", "servicio de pasivado", "servicio de galvanizado"; Search Console, 23 al 25 de diciembre de 2026).
# Cada bloque: (ancla, encabezado, foto o None, renglones)
_PIEZAS = ["Tipo de pieza y material.", "Medidas y peso aproximados.", "Cantidad de piezas.", "Fotografía o plano, si lo tiene. Puede enviarlo por WhatsApp."]
DETALLES = {
    "pavonado.html": ("superficies", "Pavonado", "Servicio de pavonado de metales y acero en Saltillo | Química Magna",
        "Servicio de pavonado (black oxide) de piezas de hierro y acero al carbón en Saltillo: acabado negro azulado que evita la corrosión. Pida su cotización.",
        "Servicio de pavonado", "Acabado negro azulado para piezas de hierro o acero al carbón. Mejora el aspecto y evita la corrosión.", [
            ("proceso", "Características del pavonado", ("assets/img/serv/pavonado.webp", 267, 231, "Piezas de acero pavonadas"), [
                ("Tipo de proceso", "Termoquímico, en caliente."),
                ("Proceso", "Las piezas se ponen en contacto con sales a temperaturas elevadas. Así se forma una capa superficial de óxido abrillantado."),
                ("Material", "Hierro o acero al carbón."),
                ("Acabado", "Negro azulado, decorativo."),
                ("Función", "Mejora el aspecto de la pieza y evita la corrosión."),
                ("Otros nombres", "Empavonado, pavonado negro, óxido negro."),
                ("Nombre en inglés", "Black oxide.")])], _PIEZAS),
    "zincado-galvanizado.html": ("superficies", "Zincado y tropicalizado", "Servicio de zincado, galvanizado y tropicalizado en Saltillo",
        "Servicio de zincado o galvanizado electrolítico y tropicalizado de piezas metálicas en Saltillo, para protegerlas de la corrosión. Pida su cotización.",
        "Servicio de zincado y tropicalizado", "Protección contra la corrosión para piezas de acero. El tropicalizado agrega un sellado para piezas expuestas a la intemperie.", [
            ("zincado", "Zincado", ("assets/img/serv/zincado.webp", 240, 232, "Piezas de acero zincadas"), [
                ("Descripción", "Depósito de zinc sobre la superficie de la pieza."),
                ("Tipo de proceso", "Electrolítico."),  # confirmado por la empresa el 24 dic 2026
                ("Acabado", "Apariencia brillante."),
                ("Función", "Protege el acero de la corrosión."),
                ("Otros nombres", "Cincado."),
                ("Nombre en inglés", "Zinc plating.")]),
            ("tropicalizado", "Tropicalizado", ("assets/img/serv/tropicalizado.webp", 247, 427, "Piezas tropicalizadas"), [
                ("Descripción", "Sellado final sobre una base de zincado."),
                ("Proceso", "Por inmersión en electrolitos con composición química controlada."),
                ("Tipo de cromo", "Trivalente."),  # confirmado por la empresa el 24 dic 2026
                ("Función", "Es muy resistente al agua. Se usa en piezas expuestas a la intemperie."),
                ("Nombre en inglés", "Trivalent yellow chromate.")])], _PIEZAS),
    "pasivado.html": ("superficies", "Pasivado", "Servicio de pasivado de acero inoxidable y tubería en Saltillo",
        "Servicio de pasivado de acero inoxidable y limpieza química con pasivado de tubería de acero al carbón en Saltillo. Pida su cotización.",
        "Servicio de pasivado", "Limpieza química que elimina la contaminación de la superficie del acero.", [
            ("acero-inoxidable", "Pasivado de acero inoxidable", ("assets/img/serv/pasivado.webp", 374, 389, "Piezas de acero inoxidable pasivadas"), [
                ("Contaminantes que elimina", "La contaminación metálica que dejan la fabricación y el manejo de las piezas."),
                ("Función", "Regenera la capa pasiva del acero inoxidable."),
                ("Otros nombres", "Pasivación."),
                ("Nombre en inglés", "Passivation.")]),
            ("tuberia", "Pasivado de tubería de acero al carbón", None, [
                ("Contaminantes que elimina", "Residuos orgánicos e inorgánicos, viruta, productos de corrosión, incrustaciones y aceites."),
                ("Proceso", "Con sustancias químicas, como inhibidores de corrosión, inhibidores de incrustaciones y soluciones decapantes, sobre la superficie o a través del fluido."),
                ("Función", "Evita que esos residuos contaminen el producto final o afecten el desempeño de tuberías y equipos.")])],
        ["Tipo de pieza, equipo o tubería, y material.", "Medidas aproximadas. En tubería, largo y diámetro.", "Cantidad de piezas o de metros.", "Fotografía o plano, si lo tiene. Puede enviarlo por WhatsApp."]),
    # Catálogo 2026, págs. 33 y 34. En decapado, además, el texto que la empresa tenía en su sitio anterior (limpieza de piezas
    # metálicas). El renglón "Uso habitual" es conocimiento general del proceso: falta que la empresa lo confirme (Q96).
    "decapado.html": ("superficies", "Decapado", "Servicio de decapado de metales en Saltillo | Química Magna",
        "Servicio de decapado químico en Saltillo para eliminar óxido, escoria, impurezas o recubrimientos de piezas metálicas. Pida su cotización.",
        "Servicio de decapado", "Tratamiento químico que elimina impurezas o recubrimientos de las piezas metálicas.", [
            ("proceso", "Características del decapado", ("assets/img/serv/decapado.webp", 335, 313, "Disco metálico, mitad con óxido y mitad decapado"), [
                ("Contaminantes que elimina", "Manchas, contaminantes inorgánicos, óxido y escoria."),
                ("Proceso", "Depende de la pieza. Puede iniciar con un desengrasado y continuar con una solución química llamada decapante."),
                ("Uso habitual", "Preparar la superficie antes de un recubrimiento, como el zincado o la pintura."),
                ("Otros nombres", "Decapado químico."),
                ("Nombre en inglés", "Pickling.")])], _PIEZAS),
    "fosfatizado.html": ("superficies", "Fosfatizado", "Servicio de fosfatizado de metales en Saltillo | Química Magna",
        "Servicio de fosfatizado de piezas metálicas en Saltillo: barrera química contra la corrosión que aumenta la adherencia de la pintura. Pida su cotización.",
        "Servicio de fosfatizado", "Barrera química contra la corrosión que además aumenta la adherencia de la pintura.", [
            ("proceso", "Características del fosfatizado", ("assets/img/serv/fosfatizado.webp", 470, 470, "Pieza metálica fosfatizada"), [
                ("Descripción", "Forma de pasivación de una superficie metálica."),
                ("Proceso", "Los productos químicos reaccionan con el metal base y forman la barrera."),
                ("Función", "Protege contra la corrosión."),
                ("Beneficio adicional", "Aumenta la adherencia de la pintura."),
                ("Uso habitual", "Preparar piezas que se van a pintar."),
                ("Otros nombres", "Fosfatado."),
                ("Nombre en inglés", "Phosphating.")])], _PIEZAS),
    "despintado.html": ("superficies", "Despintado", "Servicio de despintado de piezas metálicas en Saltillo",
        "Servicio de despintado de piezas metálicas en Saltillo: elimina la pintura superficial sin afectar las propiedades de la pieza. Pida su cotización.",
        "Servicio de despintado", "Elimina la pintura superficial de las piezas sin afectar sus propiedades.", [
            ("proceso", "Características del despintado", ("assets/img/serv/despintado.webp", 407, 295, "Piezas metálicas en proceso de despintado"), [
                ("Función", "Elimina la pintura superficial de la pieza."),
                ("Efecto en el material", "No afecta las propiedades de la pieza."),
                ("Uso habitual", "Recuperar piezas para volver a pintarlas o darles otro acabado."),
                ("Otros nombres", "Remoción de pintura, decapado de pintura."),
                ("Nombre en inglés", "Paint stripping.")])], _PIEZAS),
    "desengrasado.html": ("superficies", "Desengrasado", "Servicio de desengrasado de piezas metálicas en Saltillo",
        "Servicio de desengrasado de piezas metálicas en Saltillo con desengrasante alcalino que remueve grasas y aceites sin afectar el material. Pida su cotización.",
        "Servicio de desengrasado", "Remueve grasas y aceites de la superficie de las piezas metálicas.", [
            ("proceso", "Características del desengrasado", ("assets/img/serv/desengrasado.webp", 627, 561, "Pieza metálica antes del desengrasado"), [
                ("Contaminantes que elimina", "Grasas y aceites."),
                ("Producto utilizado", "Desengrasante alcalino."),
                ("Efecto en el material", "No afecta sus propiedades."),
                ("Uso habitual", "Limpiar la pieza antes de otro tratamiento."),
                ("Otros nombres", "Desengrase."),
                ("Nombre en inglés", "Degreasing.")])], _PIEZAS),
    "analisis-de-agua.html": ("aguas", "Análisis de agua", "Análisis de agua en Saltillo | Química Magna",
        "Laboratorio de análisis fisicoquímicos y microbiológicos de agua potable y residual en Saltillo, con los parámetros de la NOM-001, NOM-002, NOM-003 y NOM-127.",
        "Análisis de agua", "Laboratorio de análisis fisicoquímicos y microbiológicos de agua potable y residual. También analizamos muestras de procesos industriales.", [
            ("normas", "Normas aplicables", None, [
                ("NOM-001-SEMARNAT", "Descargas de aguas residuales en ríos, lagos y otros cuerpos de agua nacionales."),
                ("NOM-002-SEMARNAT", "Descargas de aguas residuales al alcantarillado urbano o municipal."),
                ("NOM-003-SEMARNAT", "Aguas residuales tratadas que se reúsan en servicios al público."),
                ("NOM-127-SSA1", "Agua para uso y consumo humano (agua potable).")])],
        ["Origen del agua: pozo, red, descarga o proceso.", "Norma o parámetros requeridos. Si no los conoce, indíquenos el motivo del análisis.", "Número de muestras.", "Fecha en que necesita los resultados. El tiempo de entrega depende del análisis."]),
    # En el rendimiento de la ficha de Google (jul-dic 2026) hay quien llega buscando dónde comprar este tipo de agua
    "agua-destilada-osmosis-suavizada.html": ("aguas", "Agua destilada, desionizada, de ósmosis y suavizada", "Agua destilada, desionizada y de ósmosis en Saltillo | Química Magna",
        "Venta de agua destilada, desionizada, de ósmosis y suavizada en Saltillo, además de sal en pellet y tiras indicadoras de pH. Pida su cotización.",
        "Agua destilada, desionizada, de ósmosis y suavizada", "Agua para procesos industriales, además de sal en pellet, tiras indicadoras de pH y consumibles de ósmosis.", [
            ("tipos-de-agua", "Tipos de agua", None, [
                ("Agua destilada", "Se obtiene al evaporar el agua y volver a condensarla, lo que la separa de sus sales y minerales."),
                # Confirmado por la empresa el 24 dic 2026 (no viene en el catálogo 2026), con sus cuatro presentaciones
                ("Agua desionizada", "Agua a la que se le retiran las sales disueltas. En galón de 4 L, porrón de 20 L, tambo de 200 L y contenedor de 1,000 L."),
                ("Agua de ósmosis", "También se conoce como agua desmineralizada. Pasa a presión por una membrana que retiene la mayor parte de las sales disueltas."),
                ("Agua suavizada", "Se le retiran el calcio y el magnesio, los minerales que forman el sarro.")]),
            ("consumibles", "Consumibles", None, [
                ("Sal en pellet", "Para regenerar suavizadores de agua."),
                ("Tiras indicadoras de pH", "Para medir el pH del agua."),
                ("Consumibles de ósmosis", "Para equipos de ósmosis inversa.")])],
        ["Tipo de agua o consumible.", "Proceso o equipo en el que se usará.", "Cantidad y frecuencia de compra.", "Ciudad de entrega."]),
}
# ancla del servicio: (página propia, texto del enlace)
ENLACE_DETALLE = {"pavonado": ("pavonado.html", "Ver detalles<span class=\"sr\"> del pavonado</span>"), "zincado": ("zincado-galvanizado.html#zincado", "Ver detalles<span class=\"sr\"> del zincado</span>"),
                  "tropicalizado": ("zincado-galvanizado.html#tropicalizado", "Ver detalles<span class=\"sr\"> del tropicalizado</span>"), "decapado": ("decapado.html", "Ver detalles<span class=\"sr\"> del decapado</span>"),
                  "fosfatizado": ("fosfatizado.html", "Ver detalles<span class=\"sr\"> del fosfatizado</span>"), "pasivado": ("pasivado.html", "Ver detalles<span class=\"sr\"> del pasivado</span>"),
                  "despintado": ("despintado.html", "Ver detalles<span class=\"sr\"> del despintado</span>"), "desengrasado": ("desengrasado.html", "Ver detalles<span class=\"sr\"> del desengrasado</span>"),
                  "analisis-de-laboratorio": ("analisis-de-agua.html", "Ver detalles<span class=\"sr\"> del análisis de agua</span>"),
                  "agua-de-proceso-y-consumibles": ("agua-destilada-osmosis-suavizada.html", "Ver detalles<span class=\"sr\"> del agua de proceso</span>")}


# Qué pedir para cotizar cada servicio general
ENVIAR = {
    "superficies": _PIEZAS,
    "mantenimiento": ["Área o equipo que necesita limpiar.", "Medidas aproximadas.", "Ciudad donde se hará el servicio.", "Fotografías, si las tiene. Puede enviarlas por WhatsApp."],
    "aguas": ["Servicio que necesita: análisis, equipo, póliza o agua de proceso.", "Origen del agua y para qué se usa.", "Volumen aproximado o número de muestras.", "Ciudad donde se hará el servicio."],
}


# El alcance del certificado (44 100 16 61 0043) incluye el servicio de tratamiento de superficies; los demás servicios no se nombran en él
CERTIFICADO_SUPERFICIES = ('<h2 class="h2-m">Certificación</h2><p>El servicio de tratamiento de superficies está incluido en el alcance de nuestra certificación ISO 9001:2015, por TÜV NORD. '
                           '<a href="assets/docs/certificado-iso-9001-saltillo.pdf">Ver certificado (PDF)</a></p>'
                           '<p class="rutas">Para el alta de proveedores, vea <a href="compras.html">Información para compras</a>.</p>')


def pie_servicio(enviar, sid=""):
    """Información para cotizar, ubicación y horario: igual al final de todas las páginas de servicio."""
    certificado = CERTIFICADO_SUPERFICIES if sid == "superficies" else ""
    return f"""<div class="dos-col detalle-pie">
<div><h2 class="h2-m">Información para cotizar</h2><ul class="lista-datos">{"".join(f"<li>{x}</li>" for x in enviar)}</ul><p class="texto-apoyo">Cotización en menos de 24 horas, en días hábiles.</p></div>
<div><h2 class="h2-m">Ubicación y horario</h2><p>Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coahuila.<br>Lunes a viernes de 8:30 a 18:00 y sábado de 9:00 a 14:30.</p><p class="rutas"><a href="https://maps.app.goo.gl/XFxXaTPZkXpVosyT8">Cómo llegar</a></p>{certificado}</div>
</div>"""


def servicio_ld(nombre, texto, archivo):
    return {"@context": "https://schema.org", "@type": "Service", "name": nombre, "description": texto, "url": DOMINIO + "/" + archivo,
            "provider": {"@id": ORGANIZACION["@id"]} if "@id" in ORGANIZACION else {"@type": "LocalBusiness", "name": ORGANIZACION["name"], "url": DOMINIO + "/"}}


# Productos que corresponden a un tratamiento
PRODUCTO_AFIN = {"decapado.html": ("acidos-y-desoxidantes.html", "Ácidos y desoxidantes"), "desengrasado.html": ("desengrasantes.html", "Desengrasantes")}


def pagina_detalle(archivo):
    sid, nombre, titulo, meta, h1, entrada, bloques, enviar = DETALLES[archivo]
    general = next(x for x in SERVICIOS if x[0] == sid)

    def bloque(b):
        ancla, enc, foto, filas = b
        fig = (f'<figure class="foto-serv"><img src="{foto[0]}" alt="{foto[3]}" width="{foto[1]}" height="{foto[2]}"></figure>' if foto else "")
        tabla = "".join(f'<tr><th scope="row">{a}</th><td>{t}</td></tr>' for a, t in filas)
        return (f'<section class="detalle{" con-foto" if foto else ""}" id="{ancla}" aria-labelledby="t-{ancla}">{fig}'
                f'<div><h2 class="h2-m" id="t-{ancla}">{enc}</h2><table class="specs"><tbody>{tabla}</tbody></table></div></section>')
    # Los demás servicios del mismo grupo, sin repetir los que ya se explican aquí
    propios = {b[0] for b in bloques} | {slug(nombre)} | {a for a, d in ENLACE_DETALLE.items() if d[0] == archivo}
    def destino(a):
        return ENLACE_DETALLE.get(a, (url_servicio(sid) + "#" + a,))[0]
    otros = '<div class="cats">' + "".join(
        f'<a class="cat" href="{destino(a)}">'
        + (f'<span class="cat-foto"><img class="entera" src="{it[2]}"{fuentes(it[2], entera=True)} alt="" loading="lazy" width="400" height="300"></span>' if len(it) > 2 else "")
        + f'<span class="cat-nombre">{it[0]}</span><span class="cat-texto">{it[1]}</span><span class="cat-num">Ver detalles<span class="va" aria-hidden="true">→</span></span></a>'
        for it in general[7] for a in [slug(it[0])] if a not in propios) + "</div>"
    afin = ""
    if archivo in PRODUCTO_AFIN:
        u, t = PRODUCTO_AFIN[archivo]
        afin = f'<p class="texto-apoyo">Si solo necesita el producto, vea <a href="{u}">{t}</a>.</p>'
    if archivo in ("pavonado.html", "zincado-galvanizado.html"):
        afin = '<p class="texto-apoyo">¿No sabe cuál necesita? <a href="que-tratamiento-necesita-su-pieza.html">Compare los tratamientos</a>.</p>'
    cuerpo = f"""
<nav class="migas contenedor" aria-label="Ruta"><ol><li><a href="./">Inicio</a></li><li><a href="servicios.html">Servicios</a></li><li><a href="{url_servicio(sid)}">{general[1]}</a></li><li aria-current="page">{nombre}</li></ol></nav>
<section class="seccion pagina">
<div class="contenedor">
<div class="panel-cab"><div class="pila"><h1>{h1}</h1><p class="lead">{entrada}</p>{afin}</div>
<a class="btn" href="contacto.html?servicio={quote(nombre)}&amp;tipo={quote(general[5])}">Pedir cotización</a></div>
{"".join(bloque(b) for b in bloques).replace('<figure class="foto-serv"><img ', '<figure class="foto-serv"><img fetchpriority="high" ', 1)}
{pie_servicio(enviar, sid)}
<div class="otros-servicios"><h2 class="h2-m">{"Otros tratamientos de superficies" if sid == "superficies" else "Otros servicios de agua"}</h2>{otros}</div>
</div>
</section>
"""
    ld = [migas_ld(("Inicio", ""), ("Servicios", "servicios.html"), (general[1], url_servicio(sid)), (nombre, archivo)),
          servicio_ld(nombre, entrada, archivo)]
    # El botón de WhatsApp lleva escrito el servicio que se está viendo, igual que en las páginas de producto
    return (titulo, meta, archivo, cuerpo, ld, whats("Hola, quiero cotizar " + nombre[0].lower() + nombre[1:] + "."))


def pagina_servicio(sid, nombre, img, unidad, desc, tipo, extra, items):
    archivo, titulo, h1, meta = PAGINA_SERVICIO[sid]

    def item(it):
        ancla = slug(it[0])
        toca = " toca" if ancla in ENLACE_DETALLE else ""  # con página propia: toda la caja lleva a ella, no solo "Ver detalles"
        if ancla in ENLACE_DETALLE:
            a, texto = ENLACE_DETALLE[ancla]
            it = (it[0], it[1] + f'</p><p class="mas"><a href="{a}">{texto}<span class="va" aria-hidden="true">→</span></a>') + tuple(it[2:])
        if len(it) > 2:  # con foto propia: miniatura a la izquierda
            return f'<div class="con-foto{toca}" id="{ancla}"><img src="{mini(it[2])}" alt="" loading="lazy" width="120" height="120"><div><h2 class="h3">{it[0]}</h2><p>{it[1]}</p></div></div>'
        return f'<div{(chr(32) + "class=" + chr(34) + "toca" + chr(34)) if toca else ""} id="{ancla}"><h2 class="h3">{it[0]}</h2><p>{it[1]}</p></div>'
    nota = f'<p class="texto-apoyo">{extra}</p>' if extra else ""
    otros = f'<div class="cats cats-3">{tarjetas_servicio(sid)}</div>'
    cuerpo = f"""
<nav class="migas contenedor" aria-label="Ruta"><ol><li><a href="./">Inicio</a></li><li><a href="servicios.html">Servicios</a></li><li aria-current="page">{nombre}</li></ol></nav>
<section class="seccion pagina">
<div class="contenedor" id="{sid}">
<div class="panel-cab"><div class="pila"><h1>{h1}</h1><p class="lead">{desc}</p>{nota}</div>
<a class="btn" href="contacto.html?servicio={quote(nombre)}&amp;tipo={quote(tipo)}">Pedir cotización</a></div>
<div class="temas">{"".join(item(it) for it in items)}</div>
{ANTES_DESPUES if sid == "mantenimiento" else ""}
{pie_servicio(ENVIAR[sid], sid)}
<div class="otros-servicios"><h2 class="h2-m">Otros servicios</h2>{otros}</div>
</div>
</section>
"""
    return (titulo, meta, archivo, cuerpo, [migas_ld(("Inicio", ""), ("Servicios", "servicios.html"), (nombre, archivo)), servicio_ld(nombre, desc, archivo)],
            whats("Hola, quiero cotizar " + nombre[0].lower() + nombre[1:] + "."))


def directorio_servicios():
    """Enlace directo a cada servicio, para no pasar por la página general."""
    filas = ""
    for s in SERVICIOS:
        enlaces = "".join(f'<a href="{ENLACE_DETALLE[slug(it[0])][0] if slug(it[0]) in ENLACE_DETALLE else url_servicio(s[0]) + "#" + slug(it[0])}">{it[0]}</a>' for it in s[7])
        filas += f'<tr><th scope="row">{s[1]}</th><td><div class="acciones">{enlaces}</div></td></tr>'
    filas += (f'<tr><th scope="row">Ayuda para elegir</th><td><div class="acciones"><a href="que-tratamiento-necesita-su-pieza.html">Qué tratamiento necesita su pieza</a>'
              '<a href="preguntas-frecuentes.html">Preguntas frecuentes</a><a href="compras.html">Información para compras</a></div></td></tr>')
    return ('<section class="otros-servicios" id="todos-los-servicios" aria-labelledby="t-todos"><h2 class="h2-m" id="t-todos">Todos los servicios</h2>'
            f'<table class="specs"><tbody>{filas}</tbody></table></section>')


PAGINAS["servicios.html"] = ("Servicios industriales en Saltillo | Química Magna",
 "Tratamiento de superficies, limpieza y mantenimiento industrial (REPSE) y tratamiento de aguas con laboratorio de análisis, en Saltillo.",
 "servicios.html", """
<section class="seccion pagina">
<div class="contenedor">
<div class="cabeza col"><h1>Servicios industriales</h1></div>
<h2 class="h2-m cats-t">Elija un servicio</h2>
<div class="cats cats-3" id="categorias-servicio">
""" + tarjetas_servicio() + """
</div>
""" + directorio_servicios() + """
</div>
</section>
""", migas_ld(("Inicio", ""), ("Servicios", "servicios.html")), whats("Hola, quiero información de sus servicios."))
_i = list(PAGINAS["index.html"])
_i[3] = _i[3].replace("@@SERVICIOS@@", tarjetas_servicio())
PAGINAS["index.html"] = tuple(_i)
for _s in SERVICIOS:
    PAGINAS[url_servicio(_s[0])] = pagina_servicio(*_s)
for _a in DETALLES:
    PAGINAS[_a] = pagina_detalle(_a)

# Guía para elegir (24 dic 2026). Responde lo que la gente le pregunta a Google: "diferencia entre zincado y tropicalizado",
# "pavonado o zincado". Todo sale de las páginas de cada tratamiento; no agrega datos nuevos de la empresa.
GUIA = "que-tratamiento-necesita-su-pieza.html"
_GUIA_FILAS = [
    ("Un acabado negro azulado en hierro o acero al carbón", "pavonado.html", "Pavonado"),
    ("Proteger el acero de la corrosión, con apariencia brillante", "zincado-galvanizado.html#zincado", "Zincado"),
    ("Proteger piezas expuestas a la intemperie", "zincado-galvanizado.html#tropicalizado", "Zincado con tropicalizado"),
    ("Preparar una pieza que se va a pintar", "fosfatizado.html", "Fosfatizado"),
    ("Quitar óxido, escoria o manchas", "decapado.html", "Decapado"),
    ("Quitar grasa y aceite", "desengrasado.html", "Desengrasado"),
    ("Quitar la pintura", "despintado.html", "Despintado"),
    ("Eliminar la contaminación metálica del acero inoxidable", "pasivado.html", "Pasivado"),
]
_GUIA_DUDAS = [
    ("¿Qué diferencia hay entre zincado y tropicalizado?", "El zincado es un depósito de zinc sobre la pieza. El tropicalizado es un sellado que se aplica después, sobre ese zincado. Si la pieza estará a la intemperie, conviene el tropicalizado."),
    ("¿Pavonado o zincado?", "El pavonado da un acabado negro azulado y decorativo a piezas de hierro o acero al carbón. El zincado cubre el acero con una capa de zinc de apariencia brillante. Los dos ayudan a evitar la corrosión."),
    ("¿Una pieza puede llevar más de un tratamiento?", "Sí. El tropicalizado, por ejemplo, siempre lleva antes un zincado, y el decapado se usa para preparar la superficie antes de un recubrimiento."),
    ("Todavía no sé cuál pedir. ¿Me ayudan?", f'Sí. Envíenos una foto de la pieza por <a href="{WHATS_HOLA}">WhatsApp</a> y díganos de qué material es y dónde se va a usar.'),
]
PAGINAS[GUIA] = ("Pavonado, zincado o tropicalizado: cuál elegir | Química Magna",
 "Qué diferencia hay entre pavonado, zincado y tropicalizado, y qué tratamiento conviene para pintar, quitar óxido o proteger una pieza metálica.",
 GUIA, f"""
<nav class="migas contenedor" aria-label="Ruta"><ol><li><a href="./">Inicio</a></li><li><a href="servicios.html">Servicios</a></li><li><a href="tratamiento-de-superficies.html">Tratamiento de superficies</a></li><li aria-current="page">Comparar tratamientos</li></ol></nav>
<section class="seccion pagina">
<div class="contenedor">
<div class="panel-cab"><div class="pila"><h1>¿Qué tratamiento necesita su pieza?</h1><p class="lead">Busque lo que necesita y vea qué tratamiento le corresponde.</p></div>
<a class="btn" href="contacto.html?servicio={quote("Tratamiento de superficies")}&amp;tipo={quote("Tratamiento de superficies")}">Pedir cotización</a></div>
<table class="specs guia"><thead><tr><th scope="col">Lo que necesita</th><th scope="col">Tratamiento</th></tr></thead><tbody>{"".join(f'<tr><td>{n}</td><td><a href="{u}">{t}</a></td></tr>' for n, u, t in _GUIA_FILAS)}</tbody></table>
<section class="preguntas guia-dudas"><h2 class="h2-m">Dudas comunes</h2><div>{"".join(f"<div><h3>{q}</h3><p>{a}</p></div>" for q, a in _GUIA_DUDAS)}</div></section>
{pie_servicio(_PIEZAS, "superficies")}
</div>
</section>
""", [migas_ld(("Inicio", ""), ("Servicios", "servicios.html"), ("Tratamiento de superficies", "tratamiento-de-superficies.html"), ("Comparar tratamientos", GUIA)), preguntas_ld(_GUIA_DUDAS)],
 whats("Hola, quiero cotizar un tratamiento de superficies."))

PAGINAS["nosotros.html"] = ("Nosotros: fabricantes de químicos en Saltillo | Química Magna",
 "Fabricantes de productos químicos para mantenimiento y limpieza industrial en Saltillo, con sistema de gestión de calidad ISO 9001:2015.",
 "nosotros.html", """
<section class="seccion pagina">
<div class="contenedor dos-col">
<div class="pila"><h1>Química Magna de México</h1>
<p class="lead">Fabricamos en Saltillo productos químicos para la limpieza y el mantenimiento industrial, probados en la industria, el comercio y las instituciones.</p></div>
<table class="specs arriba"><tbody>
<tr><th scope="row">Razón social</th><td>Química Magna de México S.A. de C.V.</td></tr>
<tr><th scope="row">Registro REPSE<span class="etq">Registro de la STPS para prestar servicios especializados</span></th><td>ARR3191/2024</td></tr>
</tbody></table>
</div>
</section>
<section class="seccion suave" id="certificados" aria-labelledby="t-cert">
<div class="contenedor">
<div class="cabeza col"><h2 id="t-cert">Certificación ISO 9001:2015</h2><p class="texto-apoyo">Certificados desde 2016 por TÜV NORD CERT GmbH. Alcance: elaboración y comercialización de productos químicos y servicio de tratamiento de superficies para los sectores industrial, metalmecánico, automotriz, alimenticio e institucional.</p></div>
<table class="specs certs"><thead><tr><th scope="col">Planta</th><th scope="col">Certificado</th><th scope="col">Vigencia</th><th scope="col"><span class="sr">Documento</span></th></tr></thead><tbody>
<tr><th scope="row">Saltillo<span class="etq">Telares #130, Col. La Aurora · productos químicos y tratamiento de superficies</span></th><td data-t="Certificado">44 100 16 61 0043</td><td data-t="Vigencia">29/11/2025 al 28/11/2028</td><td><a href="assets/docs/certificado-iso-9001-saltillo.pdf">Ver certificado (PDF)</a></td></tr>
</tbody></table>
</div>
</section>
<section class="seccion">
<div class="contenedor">
<h2 class="mb">Filosofía empresarial</h2>
<div class="temas dos">
<div><h3>Política de calidad</h3><p>En Química Magna de México S.A. de C.V. estamos comprometidos en aumentar la satisfacción de nuestros clientes, mediante la elaboración y comercialización de productos químicos y la prestación de servicios especializados en tratamiento de superficie, cumpliendo con los requisitos y necesidades de nuestras partes interesadas y llevando cotidianamente la mejora continua, bajo los lineamientos de la ISO 9001:2015.</p></div>
<div><h3>Misión</h3><p>Elaborar y comercializar productos químicos y ofrecer servicios de tratamiento de superficies, garantizando la calidad que asegure la satisfacción de nuestros clientes, así como el reconocimiento por estar en la vanguardia en producto, procesos y prácticas amigables con el medio ambiente, en actitud socialmente responsable.</p></div>
<div><h3>Visión</h3><p>Destacarse como el modelo y la mejor opción en la elaboración y comercialización de productos y servicios de tratamiento de superficies, a través del valor agregado, la satisfacción de clientes, proveedores y colaboradores, y un compromiso constante con la mejora continua.</p></div>
<div><h3>Valores</h3><p>Integridad, calidad, innovación y respeto.</p></div>
</div>
</div>
</section>
""", [migas_ld(("Inicio", ""), ("Nosotros", "nosotros.html")), ORGANIZACION])

PAGINAS["contacto.html"] = ("Contacto: teléfono, WhatsApp y dirección | Química Magna",
 "Teléfono (844) 431 11 27 y WhatsApp (844) 594 05 45. Telares #130, Col. La Aurora, Saltillo. Lunes a viernes de 8:30 a 18:00 y sábado de 9:00 a 14:30.",
 "contacto.html", """
<section class="seccion pagina">
<div class="contenedor dos-col">
<div class="pila"><h1>Contacto</h1>
<table class="specs"><tbody>
<tr><th scope="row">Dirección</th><td>Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coah.<br><a href="https://maps.app.goo.gl/XFxXaTPZkXpVosyT8">Abrir en Google Maps</a><br><a href="https://www.waze.com/ul?ll=25.443332%2C-100.9405171&amp;navigate=yes">Abrir en Waze</a><br><a href="https://maps.apple.com/?ll=25.443332,-100.9405171&amp;q=Qu%C3%ADmica%20Magna%20de%20M%C3%A9xico">Abrir en Apple Maps</a></td></tr>
<tr><th scope="row">Ventas</th><td><a href="tel:+528444311127">(844) 431 11 27</a><br><a href="tel:+528441930105">(844) 193 01 05</a></td></tr>
<tr><th scope="row">WhatsApp</th><td><a href="https://wa.me/528445940545">(844) 594 05 45</a></td></tr>
<tr><th scope="row">Correo</th><td><a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a></td></tr>
<tr><th scope="row">Redes sociales</th><td><a href="https://www.instagram.com/qmm_saltillo/">Instagram</a><br><a href="https://www.facebook.com/p/Qu%C3%ADmica-Magna-de-M%C3%A9xico-100026671777800/">Facebook</a></td></tr>
<tr><th scope="row">Entregas</th><td>Entregamos en Saltillo, Ramos Arizpe y Monterrey.<br>Enviamos por paquetería a otras ciudades.</td></tr>
<tr><th scope="row">Horario</th><td>Lunes a viernes 8:30–18:00<br>Sábado 9:00–14:30</td></tr>
</tbody></table>
<p class="nota">Respondemos su cotización en menos de 24 horas, en días hábiles. <a href="preguntas-frecuentes.html">Preguntas frecuentes</a></p>
<figure class="fachada"><img src="assets/img/fachada.webp" srcset="assets/img/fachada-640.webp 640w, assets/img/fachada.webp 1040w" sizes="(max-width: 1023px) calc(100vw - 48px), 560px" alt="Fachada de Química Magna de México: muro de piedra con el letrero azul de la empresa sobre el portón" loading="lazy" width="1040" height="780"></figure></div>
<div class="pila"><h2 class="h2-m">Escríbanos</h2>""" + formulario() + """</div>
</div>
</section>
""", [migas_ld(("Inicio", ""), ("Contacto", "contacto.html")), ORGANIZACION])

# Solo respuestas que la empresa ya confirmó. Faltan menudeo o mínimo, factura, crédito y formas de pago (pregunta Q95)
PREGUNTAS = [
    ("Cotizaciones y compras", [
        ("¿En cuánto tiempo responden una cotización?", "En menos de 24 horas, en días hábiles."),
        ("¿Por qué no hay precios en la página?", 'Porque dependen de la presentación y el volumen. Agregue lo que necesita a <a href="cotizacion.html">Mi cotización</a> y le enviamos los precios.'),
        ("¿En qué presentaciones venden?", "Galón de 4 L, porrón de 20 L, tambo de 200 L y contenedor de 1,000 L. No todos los productos se venden en las cuatro; cada uno indica las suyas. Los aerosoles se venden por caja de 12."),
        ("No sé qué producto necesito. ¿Me ayudan?", f'Sí. Díganos qué quiere limpiar o proteger y de qué material es, por <a href="{WHATS_HOLA}">WhatsApp</a> o por teléfono.'),
        ("¿Entregan la hoja de seguridad (HDS)?", "Sí. La hoja de datos de seguridad (HDS) de los productos químicos (NOM-018-STPS-2015) se entrega con su compra. Si su planta la necesita antes para aprobar el producto, pídala con su cotización."),
        ("¿Entregan ficha técnica?", "Sí. La ficha técnica del producto se envía por correo a solicitud."),
        ("¿Cómo se factura y cómo se paga?", "Emitimos factura electrónica (CFDI). El pago es por transferencia bancaria. Ofrecemos crédito, previa autorización."),
        ("¿Venden agua destilada o desionizada?", 'Sí. Vendemos agua destilada, desionizada, de ósmosis y suavizada. Vea los <a href="agua-destilada-osmosis-suavizada.html">tipos de agua</a>.'),
    ]),
    ("Envíos y ubicación", [
        ("¿Envían a otras ciudades?", "Sí, por paquetería. En Saltillo, Ramos Arizpe y Monterrey entregamos directamente."),
        ("¿Dónde están y cuál es su horario?", 'En Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coahuila. Abrimos de lunes a viernes de 8:30 a 18:00 y el sábado de 9:00 a 14:30. <a href="https://maps.app.goo.gl/XFxXaTPZkXpVosyT8">Cómo llegar</a>'),
    ]),
    ("Servicios", [
        ("¿Qué necesitan para cotizar un pavonado, zincado u otro tratamiento?", 'El material, las medidas y el peso aproximados de la pieza, la cantidad y una foto o un plano, si lo tiene. Vea todos los <a href="tratamiento-de-superficies.html">tratamientos</a>.'),
        ("¿Qué análisis de agua realizan?", 'Fisicoquímicos y microbiológicos, con los parámetros de la NOM-001, la NOM-002, la NOM-003 y la NOM-127. Si no sabe cuál le corresponde, vea <a href="analisis-de-agua.html">qué regula cada norma</a>.'),
        ("¿Realizan limpieza industrial dentro de las plantas?", 'Sí: pisos, domos, ductos, derrames, espacios confinados y equipos. Tenemos registro REPSE ARR3191/2024. Vea la <a href="limpieza-y-mantenimiento-industrial.html">lista completa</a>.'),
        ("¿Están certificados?", 'Sí, en ISO 9001:2015, por TÜV NORD. Puede ver el <a href="nosotros.html#certificados">certificado</a>.'),
    ]),
]
PAGINAS["preguntas-frecuentes.html"] = ("Preguntas frecuentes | Química Magna de México",
 "Tiempo de cotización, presentaciones, envíos a otras ciudades, hojas de seguridad, horario y qué necesitamos para cotizar su tratamiento o análisis.",
 "preguntas-frecuentes.html", """
<section class="seccion pagina">
<div class="contenedor">
<div class="cabeza col"><h1>Preguntas frecuentes</h1><p class="texto-apoyo">¿No encuentra su pregunta? <a href="contacto.html">Escríbanos</a> y le respondemos.</p></div>
""" + "".join(f'<section class="preguntas"><h2 class="h2-m">{t}</h2><div>' + "".join(f'<div><h3>{q}</h3><p>{a}</p></div>' for q, a in l) + "</div></section>" for t, l in PREGUNTAS) + """
</div>
</section>
""", [migas_ld(("Inicio", ""), ("Preguntas frecuentes", "preguntas-frecuentes.html")), preguntas_ld([par for _t, _l in PREGUNTAS for par in _l])])

# Lo que pide el área de compras para dar de alta a un proveedor, en una sola página (24 dic 2026). Solo datos confirmados.
# Faltan: formas de pago, crédito, factura y constancia fiscal (pregunta Q95).
PAGINAS["compras.html"] = ("Proveedor de productos químicos en Saltillo | Química Magna",
 "Datos para dar de alta a Química Magna como proveedor: razón social, ISO 9001:2015, REPSE, hojas de seguridad, presentaciones, entregas y contacto.",
 "compras.html", f"""
<nav class="migas contenedor" aria-label="Ruta"><ol><li><a href="./">Inicio</a></li><li><a href="nosotros.html">Nosotros</a></li><li aria-current="page">Información para compras</li></ol></nav>
<section class="seccion pagina">
<div class="contenedor">
<div class="panel-cab"><div class="pila"><h1>Información para compras</h1><p class="lead">Datos de la empresa y condiciones de suministro para su área de compras.</p></div>
<a class="btn" href="contacto.html">Pedir cotización</a></div>
<div class="dos-col detalle-pie">
<div><h2 class="h2-m">Datos de la empresa</h2><table class="specs"><tbody>
<tr><th scope="row">Razón social</th><td>Química Magna de México S.A. de C.V.</td></tr>
<tr><th scope="row">Planta</th><td>Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coahuila.</td></tr>
<tr><th scope="row">Certificación</th><td>ISO 9001:2015, certificado por TÜV NORD. <a href="assets/docs/certificado-iso-9001-saltillo.pdf">Ver certificado (PDF)</a></td></tr>
<tr><th scope="row">Registro REPSE</th><td>ARR3191/2024, para servicios especializados dentro de su planta.</td></tr>
<tr><th scope="row">Documentos para alta</th><td>Constancia de situación fiscal y opinión de cumplimiento, disponibles a solicitud en <a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a></td></tr>
<tr><th scope="row">Ventas</th><td><a href="tel:+528444311127">(844) 431 11 27</a><br><a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a></td></tr>
</tbody></table></div>
<div><h2 class="h2-m">Condiciones de suministro</h2><table class="specs"><tbody>
<tr><th scope="row">Cotización</th><td>En menos de 24 horas, en días hábiles.</td></tr>
<tr><th scope="row">Presentaciones</th><td>Galón de 4 L, porrón de 20 L, tambo de 200 L y contenedor de 1,000 L, según el producto. Aerosoles por caja de 12.</td></tr>
<tr><th scope="row">Entrega</th><td>Entregamos en Saltillo, Ramos Arizpe y Monterrey, y enviamos por paquetería a otras ciudades.</td></tr>
<tr><th scope="row">Hoja de seguridad (HDS)</th><td>Se entrega con su compra (NOM-018-STPS-2015). Si su planta la requiere antes para aprobar el producto, se envía a solicitud.</td></tr>
<tr><th scope="row">Ficha técnica</th><td>Se envía por correo a solicitud.</td></tr>
<tr><th scope="row">Facturación</th><td>Factura electrónica (CFDI).</td></tr>
<tr><th scope="row">Pago</th><td>Transferencia bancaria. Crédito, previa autorización.</td></tr>
<tr><th scope="row">Horario</th><td>Lunes a viernes de 8:30 a 18:00 y sábado de 9:00 a 14:30.</td></tr>
</tbody></table></div>
</div>
<div class="otros-servicios"><h2 class="h2-m">Productos por industria</h2><div class="cats inds">{"".join(tarjeta_industria(k) for k in DATOS["industrias"])}</div></div>
<div class="otros-servicios"><h2 class="h2-m">Servicios para su planta</h2><div class="cats cats-3">{tarjetas_servicio()}</div></div>
</div>
</section>
""", migas_ld(("Inicio", ""), ("Nosotros", "nosotros.html"), ("Información para compras", "compras.html")))

# Página en inglés de los tratamientos de superficies (24 dic 2026). Al buscar en inglés "black oxide" o "zinc plating"
# en Saltillo la empresa no aparecía. Solo traduce lo que ya está confirmado en las páginas en español; no agrega datos.
# No dice dónde se hace cada proceso: la dirección va como domicilio de la empresa, igual que en español.
EN_PAGINA = "metal-finishing-saltillo-mexico.html"
ES_DE_EN = "tratamiento-de-superficies.html"  # su equivalente en español
EN_NOMBRE = "Metal finishing services"
EN_META = "Black oxide, zinc plating, trivalent yellow chromate, passivation, pickling, phosphating and degreasing of metal parts in Saltillo, Mexico. ISO 9001:2015."
# Las cuatro páginas en inglés y su equivalente en español. Las tres nuevas (versión 25i) solo traducen datos ya publicados en español.
EN_PROD = "industrial-chemicals-saltillo-mexico.html"
EN_LIMP = "industrial-cleaning-saltillo-mexico.html"
EN_AGUA = "water-treatment-saltillo-mexico.html"
EN_PARES = {EN_PAGINA: ES_DE_EN, EN_PROD: "productos.html", EN_LIMP: "limpieza-y-mantenimiento-industrial.html", EN_AGUA: "tratamiento-de-aguas.html"}
_EN_NOMBRES = {EN_PAGINA: EN_NOMBRE, EN_PROD: "Industrial chemical products", EN_LIMP: "Industrial cleaning and maintenance", EN_AGUA: "Water treatment"}


def _en_otras(actual):
    """Cierre de cada página en inglés: enlaza a las otras páginas en inglés."""
    return ('<p class="texto-apoyo en-cierre">More in English: '
            + ", ".join(f'<a href="{a}">{n}</a>' for a, n in _EN_NOMBRES.items() if a != actual) + ".</p>")


def _en_fila(nombre, es, texto, destino=None, enlace="Details in Spanish", h='h2 class="h3"'):
    mas = (f'<p class="mas"><a href="{destino}" hreflang="es-MX">{enlace}<span class="sr">: {nombre.lower()}</span>'
           f'<span class="va" aria-hidden="true">→</span></a></p>' if destino else "")
    return f'<div><{h}>{nombre} <span class="en-es" lang="es">({es})</span></{h.split()[0]}><p>{texto}</p>{mas}</div>'


def _en_empresa(*extra):
    filas = [("Legal name", "Química Magna de México S.A. de C.V."), *extra,
             ("Address", 'Telares #130, Col. La Aurora, 25298 Saltillo, Coahuila, Mexico.<br><a href="https://maps.app.goo.gl/XFxXaTPZkXpVosyT8">Open in Google Maps</a>'),
             ("Hours", "Monday to Friday, 8:30 to 18:00. Saturday, 9:00 to 14:30."),
             ("Sales", '<a href="tel:+528444311127">+52 844 431 11 27</a><br><a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a>')]
    return ('<div><h2 class="h2-m">Company</h2><table class="specs"><tbody>\n'
            + "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>\n' for a, b in filas) + "</tbody></table></div>")


def _en_pagina(archivo, titulo, meta, lead, asunto, filas, cotizar, empresa, migas, mensaje, servicio=True, nota="", extra_cotizar=""):
    nombre, es = _EN_NOMBRES[archivo], EN_PARES[archivo]
    assert len(titulo) <= 70 and len(meta) <= 155, (archivo, len(titulo), len(meta))
    cuerpo = f"""
<nav class="migas contenedor" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li><a href="{migas[1]}">{migas[0]}</a></li><li aria-current="page">{nombre}</li></ol></nav>
<section class="seccion pagina">
<div class="contenedor">
<div class="panel-cab"><div class="pila"><h1>{nombre}</h1><p class="lead">{lead}</p>{nota}<p class="texto-apoyo"><a href="{es}" lang="es" hreflang="es-MX">Versión en español</a></p></div>
<a class="btn" href="mailto:ventas@quimicamagna.com?subject={asunto}">Request a quote</a></div>
{filas}
<div class="dos-col detalle-pie">
<div><h2 class="h2-m">Information needed for a quote</h2><ul class="lista-datos">{"".join(f"<li>{x}</li>" for x in cotizar)}</ul><p class="texto-apoyo">Quote in less than 24 hours, on business days.</p>{extra_cotizar}</div>
{empresa}
</div>
{_en_otras(archivo)}
</div>
</section>
"""
    ld = [migas_ld(("Home", ""), migas, (nombre, archivo))] + ([servicio_ld(nombre, meta, archivo)] if servicio else [])
    return (titulo, meta, archivo, cuerpo, ld, whats(mensaje), "Message us on WhatsApp")


_EN_ITEMS = [  # ancla en español, nombre en inglés (el mismo de «Nombre en inglés» de cada página), traducción del texto de la lista
    ("pavonado", "Black oxide", "Thermochemical process that applies a glossy oxide layer to iron or carbon steel parts. It leaves a blue-black finish that improves appearance and prevents corrosion."),
    ("zincado", "Zinc plating", "Electrolytic zinc deposit with a bright appearance that protects steel from corrosion."),
    ("tropicalizado", "Trivalent yellow chromate", "Final seal applied over zinc plating, highly resistant to water, for parts exposed to the weather."),
    ("pasivado", "Passivation", "Chemically removes metallic contamination from the surface of stainless steel and restores its passive layer. Also performed on carbon steel piping."),
    ("decapado", "Pickling", "Removes impurities or coatings from metal parts."),
    ("despintado", "Paint stripping", "Removes surface paint from parts without affecting their properties."),
    ("fosfatizado", "Phosphating", "Chemical barrier against corrosion that also improves paint adhesion."),
    ("desengrasado", "Degreasing", "Removes grease and oil from the surface with an alkaline degreaser that does not affect the material."),
]
_en_fotos = {slug(it[0]): it[2] for it in next(x for x in SERVICIOS if x[0] == "superficies")[7]}
assert [a for a, _n, _t in _EN_ITEMS] == list(_en_fotos), "la página en inglés debe llevar los mismos tratamientos, en el mismo orden, que la página en español"
PAGINAS[EN_PAGINA] = ("Black oxide and zinc plating in Saltillo, Mexico | Química Magna", EN_META, EN_PAGINA, f"""
<nav class="migas contenedor" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li><a href="servicios.html">Services</a></li><li aria-current="page">{EN_NOMBRE}</li></ol></nav>
<section class="seccion pagina">
<div class="contenedor">
<div class="panel-cab"><div class="pila"><h1>{EN_NOMBRE}</h1><p class="lead">Coatings and finishes that protect metal parts against corrosion.</p><p class="texto-apoyo"><a href="{ES_DE_EN}" lang="es" hreflang="es-MX">Versión en español</a></p></div>
<a class="btn" href="mailto:ventas@quimicamagna.com?subject=Quote%20request%3A%20metal%20finishing">Request a quote</a></div>
<div class="temas">{"".join(f'<div class="con-foto" id="{a}"><img src="{mini(_en_fotos[a])}" alt="" loading="lazy" width="120" height="120"><div><h2 class="h3">{n} <span class="en-es" lang="es">({a})</span></h2><p>{t}</p><p class="mas"><a href="{ENLACE_DETALLE[a][0]}" hreflang="es-MX">Details in Spanish<span class="sr"> about {n.lower()}</span><span class="va" aria-hidden="true">→</span></a></p></div></div>' for a, n, t in _EN_ITEMS)}</div>
<div class="dos-col detalle-pie">
<div><h2 class="h2-m">Information needed for a quote</h2><ul class="lista-datos"><li>Type of part and material.</li><li>Approximate dimensions and weight.</li><li>Number of parts.</li><li>Photo or drawing, if available. You may send it by WhatsApp.</li></ul><p class="texto-apoyo">Quote in less than 24 hours, on business days.</p></div>
<div><h2 class="h2-m">Company</h2><table class="specs"><tbody>
<tr><th scope="row">Legal name</th><td>Química Magna de México S.A. de C.V.</td></tr>
<tr><th scope="row">Certification</th><td>ISO 9001:2015, certified by TÜV NORD since 2016. <a href="assets/docs/certificado-iso-9001-saltillo.pdf">View certificate (PDF)</a></td></tr>
<tr><th scope="row">Scope</th><td>Manufacture and sale of chemical products, and surface treatment service, for the industrial, metalworking, automotive, food and institutional sectors.</td></tr>
<tr><th scope="row">Address</th><td>Telares #130, Col. La Aurora, 25298 Saltillo, Coahuila, Mexico.<br><a href="https://maps.app.goo.gl/XFxXaTPZkXpVosyT8">Open in Google Maps</a></td></tr>
<tr><th scope="row">Hours</th><td>Monday to Friday, 8:30 to 18:00. Saturday, 9:00 to 14:30.</td></tr>
<tr><th scope="row">Sales</th><td><a href="tel:+528444311127">+52 844 431 11 27</a><br><a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a></td></tr>
</tbody></table></div>
</div>
<p class="texto-apoyo en-cierre">Química Magna also manufactures <a href="{EN_PROD}">industrial chemical products</a> and provides <a href="{EN_AGUA}">water treatment</a> and <a href="{EN_LIMP}">industrial cleaning and maintenance</a> services.</p>
</div>
</section>
""", [migas_ld(("Home", ""), ("Services", "servicios.html"), (EN_NOMBRE, EN_PAGINA)), servicio_ld(EN_NOMBRE, EN_META, EN_PAGINA)],
 whats("Hello, I would like a quote for metal finishing."), "Message us on WhatsApp")

_ISO_EN = ("Certification", 'ISO 9001:2015, certified by TÜV NORD since 2016. <a href="assets/docs/certificado-iso-9001-saltillo.pdf">View certificate (PDF)</a>')
_ALCANCE_EN = ("Scope", "Manufacture and sale of chemical products, and surface treatment service, for the industrial, metalworking, automotive, food and institutional sectors.")
_EN_CATS = [  # categoría: nombre en inglés, nombre en español, traducción del texto de productos.html, página en español
    ("Degreasers", "desengrasantes", "Remove mechanical, vegetable and animal grease from engines, machinery and floors.", "desengrasantes.html"),
    ("Acids and rust removers", "ácidos y desoxidantes", "Remove rust, slag and scale, and brighten aluminum and stainless steel.", "acidos-y-desoxidantes.html"),
    ("Cutting fluids and rust inhibitors", "refrigerantes de corte y antioxidantes", "Soluble oils and semi-synthetic and synthetic coolants for cutting and machining, stamping compound and rust inhibitors for metal.", "refrigerantes-de-corte-y-antioxidantes.html"),
    ("Solvents", "solventes", "Solvents for electrical equipment, penetrating oil, and paint and adhesive removers.", "solventes.html"),
    ("Automotive care", "cuidado automotriz", "Antifreeze, glass cleaner and protectants for dashboards, seats and tires.", "cuidado-automotriz.html"),
    ("Aerosols", "aerosoles", "Penetrating oil, dielectric cleaners, lithium grease, mold release agents and foaming cleaner.", "aerosoles.html"),
    ("Disinfectants", "desinfectantes", "For disinfecting and sanitizing floors, surfaces and work areas.", "desinfectantes.html"),
    ("Institutional cleaning", "limpieza institucional", "Products for floors, restrooms, carpets and laundry, as well as disinfectants and air fresheners.", "limpieza-institucional.html"),
    ("Water treatment chemicals", "químicos para tratamiento de agua", "For cooling towers, closed loops, reverse osmosis and wastewater.", "quimicos-para-tratamiento-de-agua.html"),
    ("Pool chemicals", "albercas", "Chlorine, algaecides, clarifiers and pH control.", "albercas.html"),
]
_EN_INDS = [
    ("Metalworking", "metalmecánica", "Heavy-duty degreasers, rust removers, cutting fluids and corrosion inhibitors.", "industria-metalmecanica.html"),
    ("Automotive", "automotriz", "Dielectric solvents, removers, antifreeze and automotive care products.", "industria-automotriz.html"),
    ("Food", "alimenticia", "Cleaners, iodine-based and chlorine-based disinfectants, detergents and dishwashing liquids.", "industria-alimenticia.html"),
    ("Institutional", "institucional", "Disinfectants, floor waxes, shampoos and air fresheners for offices and institutions.", "industria-institucional.html"),
]
assert all(d in PAGINAS for *_x, d in _EN_CATS + _EN_INDS), "las páginas en español que enlaza la página en inglés deben existir"
PAGINAS[EN_PROD] = _en_pagina(
    EN_PROD, "Industrial chemicals supplier in Saltillo, Mexico | Química Magna",
    "Manufacturer of degreasers, rust removers, cutting fluids, solvents, disinfectants and water treatment chemicals in Saltillo, Mexico. ISO 9001:2015.",
    "Chemical products for industrial maintenance and cleaning, manufactured and sold by Química Magna.",
    "Quote%20request%3A%20industrial%20chemicals",
    '<div class="temas">' + "".join(_en_fila(n, e, x, d, "Products in Spanish") for n, e, x, d in _EN_CATS) + "</div>\n"
    + '<h2 class="h2-m">By industry</h2>\n<div class="temas">' + "".join(_en_fila(n, e, x, d, "Products in Spanish", "h3") for n, e, x, d in _EN_INDS) + "</div>",
    ["Product you need, or what you need to clean or protect.", "Container size or approximate volume.", "City where it will be delivered."],
    _en_empresa(_ISO_EN, _ALCANCE_EN), ("Products", "productos.html"), "Hello, I would like a quote for industrial chemicals.", servicio=False,
    extra_cotizar='<h2 class="h2-m">Supply</h2><ul class="lista-datos"><li>Liquid products are supplied in 4 L, 20 L, 200 L and 1,000 L containers, depending on the product.</li>'
                  "<li>Aerosols are sold by the box of 12.</li><li>Delivery in Saltillo, Ramos Arizpe and Monterrey; shipping by parcel carrier to other cities.</li>"
                  "<li>The Safety Data Sheet (SDS, NOM-018-STPS-2015) is delivered with your purchase, or beforehand on request. Technical data sheets are sent by e-mail on request.</li>"
                  "<li>Electronic invoice (CFDI). Payment by bank transfer; credit subject to approval.</li></ul>")

PAGINAS[EN_LIMP] = _en_pagina(
    EN_LIMP, "Industrial cleaning services in Saltillo, Mexico | Química Magna",
    "Deep cleaning and maintenance of factories, industrial buildings, warehouses and their equipment in Saltillo, Mexico. REPSE registration ARR3191/2024.",
    "Deep cleaning and maintenance of factories, industrial buildings and plants, warehouses and their equipment.",
    "Quote%20request%3A%20industrial%20cleaning",
    '<div class="temas">' + "".join(_en_fila(n, e, x) for n, e, x in [
        ("Concrete industrial floors", "pisos industriales de concreto", "Cleaning and decontamination of concrete floors."),
        ("Skylights and exhaust ducts", "domos y ductos de extracción", "Cleaning of skylights and exhaust ducts."),
        ("Chemical spills", "derrames químicos", "Chemical spill cleanup."),
        ("Industrial equipment", "equipos industriales", "Maintenance and repair of equipment, such as heat exchangers."),
        ("Cisterns, tanks and confined spaces", "cisternas, tanques y espacios confinados", "Cleaning and maintenance of cisterns, pits, furnaces and tanks."),
        ("Industrial kitchens and cafeterias", "comedores y cocinas industriales", "Maintenance of exhaust hoods, dishwashers, hot holding cabinets, air curtains, griddles, ovens, stock pot ranges, bains-marie, cold rooms, freezer rooms, refrigerators, water tanks, floors and ice machines."),
    ]) + "</div>",
    ["Area or equipment to be cleaned.", "Approximate dimensions.", "City where the service will be performed.", "Photos, if available. You may send them by WhatsApp."],
    _en_empresa(("REPSE registration", "ARR3191/2024")), ("Services", "servicios.html"), "Hello, I would like a quote for industrial cleaning.",
    nota='<p class="texto-apoyo">REPSE registration ARR3191/2024.</p>')

PAGINAS[EN_AGUA] = _en_pagina(
    EN_AGUA, "Water treatment and water analysis in Saltillo, Mexico | Química Magna",
    "Water analysis laboratory, treatment equipment, maintenance contracts and process water in Saltillo, Mexico. NOM-001, NOM-002, NOM-003 and NOM-127.",
    "Laboratory analysis, equipment, maintenance contracts and process water.",
    "Quote%20request%3A%20water%20treatment",
    '<div class="temas">' + "".join(_en_fila(*f) for f in [
        ("Laboratory analysis", "análisis de laboratorio", "Physicochemical and microbiological water analysis, with the parameters of SEMARNAT standards NOM-001, NOM-002 and NOM-003, and of NOM-127-SSA1 for water for human use and consumption. We also analyze samples from industrial processes. Turnaround time depends on the analysis.", "analisis-de-agua.html"),
        ("Equipment and installation", "equipos e instalación", "Sale and installation of equipment for water treatment plants. A technician assists you during purchase and installation."),
        ("Comprehensive maintenance contract", "póliza integral de mantenimiento", "Technical advice and a weekly visit by qualified personnel. We characterize your water in our laboratory."),
        ("Process water and consumables", "agua de proceso y consumibles", "Distilled, deionized, reverse osmosis and softened water; salt pellets, pH test strips and reverse osmosis consumables.", "agua-destilada-osmosis-suavizada.html"),
    ]) + "</div>\n"
    + '<h2 class="h2-m">Applicable standards</h2>\n<table class="specs"><tbody>\n' + "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>\n' for a, b in [
        ("NOM-001-SEMARNAT", "Wastewater discharges into rivers, lakes and other national bodies of water."),
        ("NOM-002-SEMARNAT", "Wastewater discharges into urban or municipal sewer systems."),
        ("NOM-003-SEMARNAT", "Treated wastewater reused in services to the public."),
        ("NOM-127-SSA1", "Water for human use and consumption (drinking water)."),
    ]) + "</tbody></table>",
    ["Service needed: analysis, equipment, maintenance contract or process water.", "Source of the water and what it is used for.", "Approximate volume or number of samples.", "City where the service will be performed."],
    _en_empresa(), ("Services", "servicios.html"), "Hello, I would like a quote for water treatment.")

PAGINAS["cotizacion.html"] = ("Mi cotización | Química Magna de México",
 "Revise los productos de su lista y envíe su solicitud de cotización.",
 "cotizacion.html", """
<section class="seccion pagina">
<div class="contenedor dos-col">
<div class="pila"><h1>Mi cotización</h1>
<p class="texto-apoyo">Revise su lista, escriba su nombre y envíe la solicitud.</p>
<div id="lista-cotizacion"></div></div>
<div class="pila"><h2 class="h2-m">Sus datos</h2>""" + formulario(con_necesidad=False, con_lista=True, ayuda="Por ejemplo: para qué lo va a usar, a qué ciudad se envía o si necesita la hoja de seguridad (HDS) o la ficha técnica.", campo="Comentarios") + """</div>
</div>
</section>
""", None)

PAGINAS["aviso-de-privacidad.html"] = ("Aviso de privacidad | Química Magna de México",
 "Aviso de privacidad integral conforme a la Ley Federal de Protección de Datos Personales en Posesión de los Particulares.",
 "aviso-de-privacidad.html", """
<section class="seccion pagina">
<div class="contenedor"><div class="prosa">
<h1>Aviso de privacidad integral</h1>
<p class="lead">En resumen: usamos sus datos solo para responder su solicitud y darle seguimiento. No los vendemos ni los usamos para publicidad.</p>
<h2>1. Identidad y domicilio del responsable</h2><p>Química Magna de México S.A. de C.V., con domicilio en Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coahuila.</p>
<h2>2. Datos personales que tratamos</h2><p>Su nombre, su empresa y lo que usted escriba en su solicitud. Si nos escribe por WhatsApp o por correo, también recibimos su número de teléfono o su dirección de correo. No solicitamos datos personales sensibles.</p>
<p>Este sitio no usa cookies ni guarda sus datos en un servidor: la lista de “Mi cotización” se guarda solo en su propio navegador, no en nuestros equipos.""" + (" Las solicitudes que envía por correo desde este sitio se transmiten mediante Web3Forms, un servicio externo de envío de formularios que las entrega a nuestro buzón." if CLAVE_FORM else "") + """</p>
<h2>3. Finalidades</h2><p>Responder su solicitud de cotización o de información y darle seguimiento comercial. No usamos sus datos para otros fines.</p>
<h2>4. Transferencias</h2><p>No transferimos sus datos a terceros, salvo que una ley o una autoridad lo exija.</p>
<h2>5. Cómo limitar el uso o la divulgación</h2><p>Si quiere limitar el uso de sus datos, escriba a <a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a> con el asunto “Datos personales”.</p>
<h2>6. Derechos de acceso, rectificación, cancelación y oposición</h2><p>Puede presentar su solicitud por escrito en nuestro domicilio, a la atención de la Dirección, o al correo <a href="mailto:ventas@quimicamagna.com">ventas@quimicamagna.com</a> con el asunto “Datos personales”. Le responderemos en los plazos que marca la ley.</p>
<h2>7. Cambios a este aviso</h2><p>Publicaremos cualquier cambio en esta página, con su fecha de actualización.</p>
<p class="nota">Última actualización: 16 de diciembre de 2026.</p>
</div></div>
</section>
""", None)

PAGINAS["404.html"] = ("Página no encontrada | Química Magna de México", "Página no encontrada.", "404.html", """
<section class="seccion"><div class="contenedor pila"><h1>No encontramos esta página</h1><p>Puede que la dirección haya cambiado. Busque un producto arriba o elija una de estas páginas:</p>
<div class="acciones"><a class="btn" href="productos.html">Ver productos</a><a class="btn btn-sec" href="servicios.html">Ver servicios</a><a class="btn btn-sec" href="contacto.html">Contacto</a></div></div></section>
""", None)


def main():
    # 1) datos para el navegador (incluye los nombres de servicios, para que el buscador también los encuentre)
    DATOS["paginas"] = {"": ["productos.html", TITULO_PRODUCTOS, H1_PRODUCTOS]}
    DATOS["paginas"].update({"l:" + n: [url_linea(n), titulo_linea(n), h1_linea(n)] for n in DATOS["lineas"]})
    DATOS["paginas"].update({"i:" + k: [url_industria(k), titulo_industria(k), h1_industria(k)] for k in DATOS["industrias"] if url_industria(k) in PAGINAS})
    DATOS["servicios"] = [{"id": sid, "pagina": url_servicio(sid), "nombre": nombre, "texto": _d, "img": _i, "palabras": " ".join([nombre, _d, EN_INGLES.get(sid, "")] + [it[0] + " " + it[1] for it in items])} for sid, nombre, _i, _u, _d, _t, _e, items in SERVICIOS]
    # "texto" e "img" son para mostrar el servicio como resultado cuando lo buscado es un servicio y no un producto
    _foto = lambda a: next((b[2][0] for b in DETALLES[a][6] if b[2]), next(s[3] for s in SERVICIOS if s[0] == DETALLES[a][0]))
    DATOS["detalles"] = [{"pagina": a, "nombre": n, "texto": DETALLES[a][5], "img": _foto(a), "palabras": w} for a, n, w in (
        ("pavonado.html", "Pavonado", "pavonado pavonar pavon empavonado empavonar oxide blackening"), ("zincado-galvanizado.html", "Zincado y tropicalizado", "zincado galvanizado galvanizar galvanizada zinc tropicalizado tropicalizar cincado electrozincado electrocincado electrogalvanizado galvanoplastia cromatizado iridiscente plating chromate trivalente trivalent"),
        ("pasivado.html", "Pasivado", "pasivado pasivar pasivacion passivation passivated"), ("decapado.html", "Decapado", "decapado decapar pickling"), ("fosfatizado.html", "Fosfatizado", "fosfatizado fosfatado fosfatacion fosfatar fosfatizar fosfato parkerizado phosphating phosphate"),
        ("despintado.html", "Despintado", "despintado despintar stripping"), ("desengrasado.html", "Desengrasado", "desengrasado desengrasar degreasing"), ("analisis-de-agua.html", "Análisis de agua", "analisis laboratorio fisicoquimico microbiologico norma nom nom001 nom002 nom003 nom127 potable residual pozo"),
        ("agua-destilada-osmosis-suavizada.html", "Agua destilada, desionizada, de ósmosis y suavizada", "destilada desionizada osmosis suavizada suavizador pellet desmineralizada tiras indicadoras"))]
    # La política de seguridad solo permite conectarse al servicio de formularios cuando el envío directo está activo
    cab = RAIZ / "_headers"
    if cab.exists():
        t = re.sub(r" connect-src [^;]*;", "", cab.read_text(encoding="utf-8"))
        if CLAVE_FORM:
            t = t.replace("default-src 'self';", "default-src 'self'; connect-src 'self' https://api.web3forms.com;")
        cab.write_text(t, encoding="utf-8")
        # Los mismos encabezados de seguridad para un servidor Apache (el hospedaje de la empresa, por FTP)
        reglas = [l.strip() for l in t.split("/assets/*")[0].splitlines() if ":" in l and not l.startswith("/")]
        ht = ["# Archivo generado por src/build.py. No lo edite a mano.", "ErrorDocument 404 /404.html",
              "# Los archivos de texto (llms.txt) llevan acentos: se avisa que están en UTF-8",
              "<IfModule mod_mime.c>", "  AddCharset utf-8 .txt", "</IfModule>", "<IfModule mod_headers.c>"]
        ht += ['  Header always set {} "{}"'.format(*[x.strip() for x in l.split(":", 1)]) for l in reglas]
        ht += ["  # Las páginas se confirman con el servidor en cada visita: así los cambios se ven de inmediato",
               '  <FilesMatch "\\.html$">', '    Header set Cache-Control "no-cache"', "  </FilesMatch>",
               "  # El sitio anterior les pedía a los navegadores guardar sus páginas 30 días. Quien entró antes del cambio puede seguir",
               "  # viendo la portada vieja; esa portada pide archivos que ya no existen y, con esta respuesta, el navegador borra lo guardado.",
               "  # Se puede quitar después de febrero de 2027.",
               '  <Files "404.html">', "    Header always set Clear-Site-Data '\"cache\"'", "  </Files>"]
        ht += ["</IfModule>", "",
               "# Direcciones de la página anterior: llevan a su lugar en la nueva, para no perder lo que Google ya conoce",
               "<IfModule mod_rewrite.c>", "  RewriteEngine On",
               "  # Una sola dirección para Google: quimicamagna.com (sin www) pasa a https://www.quimicamagna.com",
               "  # (hoy las dos responden con el mismo contenido). No toca sub.quimicamagna.com ni otras.",
               "  RewriteCond %{HTTP_HOST} ^quimicamagna\\.com$ [NC]",
               "  RewriteRule ^(.*)$ https://www.quimicamagna.com/$1 [R=301,L]",
               "  # La carpeta con que se genera el sitio y sus notas no son para el público",
               "  RewriteRule ^(src/|README\\.md$) - [R=404,L]"]
        viejas = [
            (r"^empresa/?$", "nosotros.html"),
            (r"^contacto/?$", "contacto.html"),
            # Página del laboratorio que tuvo el sitio nuevo en sus primeros días: ahora es Análisis de agua
            (r"^laboratorio\.html$", "analisis-de-agua.html"),
            # Subpáginas viejas que Google todavía muestra (revisado el 18 de diciembre de 2026 con site:quimicamagna.com)
            (r"^productos/industria/au[tr]+omotriz/estetica", url_linea("Cuidado automotriz")),
            (r"^productos/industria/au[tr]+omotriz/solventes", url_linea("Solventes")),
            (r"^productos/industria/metal-mecanica/acidos", url_linea("Ácidos y desoxidantes")),
            (r"^productos/industria/institucional/acidos-aceites-desinfectantes", url_linea("Desinfectantes")),
            (r"^productos/industria/institucional/.+", url_linea("Limpieza institucional")),
            (r"^productos/industria/metal-mecanica(/|$)", url_industria("mm")),
            # Esta salía en 2.º lugar en Google al buscar "desengrasante industrial saltillo": va a Desengrasantes
            (r"^productos/industria/au[tr]+omotriz(/|$)", url_linea("Desengrasantes")),
            (r"^productos/industria/institucional/?$", url_industria("in")),
            (r"^productos/industria/alimenticia(/|$)", url_industria("al")),
            (r"^productos/industria/aerosoles(/|$)", url_linea("Aerosoles")),
            (r"^productos(/|$)", "productos.html"),
            (r"^pdf/", "productos.html"),
            (r"^tratamientos-de-agua/?$", url_servicio("aguas")),
            # Cada tratamiento viejo llega a su lugar dentro de la página nueva
            (r"^tratamiento-de-superficies/pavonado", "pavonado.html"),
            (r"^tratamiento-de-superficies/galvanizado", "zincado-galvanizado.html"),
            (r"^tratamiento-de-superficies/tropicalizado", "zincado-galvanizado.html#tropicalizado"),
            (r"^tratamiento-de-superficies/pasivado", "pasivado.html"),
            (r"^tratamiento-de-superficies/", url_servicio("superficies")),
            (r"^servicios-especializados/?$", url_servicio("mantenimiento")),
            (r"^servicios-industriales/Laboratorio", "analisis-de-agua.html"),
            (r"^servicios-industriales/", url_servicio("mantenimiento")),
            (r"^linea-de-transportes\.html$", "cuidado-automotriz.html"),
            (r"^refrigerantes-y-antioxidantes\.html$", "refrigerantes-de-corte-y-antioxidantes.html"),
            (r"^acidos-y-decapantes\.html$", "acidos-y-desoxidantes.html"),
        ]
        ht += ["  RewriteRule {} /{} [R=301,L,NE]".format(a, b) for a, b in viejas]
        ht += ["</IfModule>", ""]
        (RAIZ / ".htaccess").write_text("\n".join(ht), encoding="utf-8")
    for _p in DATOS["productos"]:
        if _p.get("foto") and mini(_p["foto"]) != _p["foto"]:
            _p["mini"] = mini(_p["foto"])
    (RAIZ / "assets" / "js" / "datos.js").write_text(
        "/* Archivo generado por src/build.py a partir de src/datos.json. No lo edite a mano. */\nwindow.QM = "
        + json.dumps(DATOS, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    # 2) páginas generales y 3) una página por producto
    paginas = dict(PAGINAS)
    for viejo in list(RAIZ.glob("producto-*.html")) + [RAIZ / "laboratorio.html"]:
        viejo.unlink(missing_ok=True)
    for p in PRODUCTOS:
        paginas[url_producto(p["id"])] = pagina_producto(p)
    # Páginas que ya no se generan (por ejemplo, una categoría que cambió de nombre): se borran para que no queden copias viejas
    for viejo in RAIZ.glob("*.html"):
        if viejo.name not in paginas:
            viejo.unlink()
    for archivo, (titulo, desc, ruta, cuerpo, datos, *resto) in paginas.items():
        activo = archivo if archivo in dict(NAV) else ("productos.html" if archivo.startswith("producto") or archivo in CATALOGO or archivo == EN_PROD else "servicios.html" if archivo in DETALLES or archivo in (GUIA, EN_PAGINA, EN_LIMP, EN_AGUA) or archivo in [v[0] for v in PAGINA_SERVICIO.values()] else "nosotros.html" if archivo == "compras.html" else "")
        html = head(titulo, desc, ruta, datos) + encabezado(activo) + cuerpo + pie(*resto)
        # Un solo acceso a WhatsApp por pantalla: sin botón flotante donde la página ya trae el suyo
        if archivo in ("cotizacion.html", "contacto.html") or "Preguntar por WhatsApp" in cuerpo:
            html = re.sub(r'<a class="whats-flotante".*?</a>\n', "", html, flags=re.S)
            assert "whats-flotante" not in html, archivo
        assert 'style="' not in html, archivo
        # Lo que sale del sitio (Google Maps, WhatsApp) se abre en otra pestaña, para que la página de la empresa siga abierta.
        # Se avisa a quien usa lector de pantalla, y rel=noopener evita que la otra página controle esta.
        html = re.sub(r'<a ([^>]*href="https?://[^"]*"[^>]*)>(.*?)</a>',
                      lambda m: m.group(0) if "target=" in m.group(1) else f'<a {m.group(1)} target="_blank" rel="noopener noreferrer">{m.group(2)}<span class="sr"> (se abre en otra pestaña)</span></a>',
                      html, flags=re.S)
        # Las dos versiones de tratamiento de superficies (español e inglés) se señalan entre sí para Google
        _par = next(((e_, s_) for e_, s_ in EN_PARES.items() if archivo in (e_, s_)), None)
        if _par:
            canon = f'<link rel="canonical" href="{DOMINIO}/{ruta}">\n'
            assert html.count(canon) == 1, archivo
            html = html.replace(canon, canon + "".join(f'<link rel="alternate" hreflang="{h}" href="{DOMINIO}/{u}">\n' for h, u in (("es-MX", _par[1]), ("en", _par[0]), ("x-default", _par[1]))))
        # La página en inglés declara su idioma; el encabezado y el pie, que siguen en español, declaran el suyo
        if archivo in EN_PARES:
            for viejo_, nuevo_ in (('<html lang="es-MX">', '<html lang="en">'), ('content="es_MX"', 'content="en_US"'),
                                   ('href="#contenido">Saltar al contenido</a>', 'href="#contenido">Skip to content</a>'),
                                   ('<header class="encabezado"', '<header class="encabezado" lang="es-MX"'), ('<footer class="pie"', '<footer class="pie" lang="es-MX"'),
                                   ('<a class="whats-flotante"', '<a class="whats-flotante" lang="en"')):
                assert html.count(viejo_) == 1, (archivo, viejo_)
                html = html.replace(viejo_, nuevo_)
            ini, fin = html.index("<main"), html.index("</main>")
            html = html[:ini] + html[ini:fin].replace("(se abre en otra pestaña)", "(opens in a new tab)") + html[fin:]
        # El inicio tiene una sola dirección, la misma que ve Google (sin index.html)
        html = html.replace('href="index.html"', 'href="./"')
        # La clave de una norma no se parte en dos renglones (NOM- / 001): solo en el texto visible, no en etiquetas ni en datos
        ini, fin = html.index("<main"), html.index("</main>")
        html = html[:ini] + "".join(
            t if t.startswith("<") else re.sub(r"NOM-\d{3}(?:-[A-Z0-9]+)*", r'<span class="nb">\g<0></span>', t)
            for t in re.split(r"(<script.*?</script>|<[^>]+>)", html[ini:fin], flags=re.S)) + html[fin:]
        # La página de error se muestra en cualquier dirección (también /carpeta/algo): en el dominio, sus rutas empiezan en la raíz
        if archivo == "404.html" and FINAL:
            html = re.sub(r'((?:href|src|action)=")(?![a-z]+:|#|/)(?:\./)?', r'\1/', html)
        (RAIZ / archivo).write_text(html, encoding="utf-8")
    # Comprobante de Google Search Console (cuenta ventas@quimicamagna.com). Si se borra del servidor, se pierde el acceso.
    if FINAL:
        (RAIZ / GOOGLE_VERIFICA).write_text("google-site-verification: " + GOOGLE_VERIFICA, encoding="utf-8")
    # 4) mapa del sitio
    fuera = {"404.html", "producto.html", "cotizacion.html"}
    urls = [("" if a == "index.html" else a) for a in paginas if a not in fuera]
    # Fecha del último cambio de cada página: solo se mueve cuando cambia su título, su descripción o su contenido.
    # Google la usa para saber cuáles volver a visitar; una fecha que se mueve sin cambios deja de tomarla en cuenta.
    libro = Path(__file__).with_name("fechas.json")
    fechas = json.loads(libro.read_text(encoding="utf-8")) if libro.exists() else {}
    hoy = datetime.now(timezone(timedelta(hours=-6))).strftime("%Y-%m-%d")
    for a in paginas:
        huella = hashlib.sha1("|".join(str(x) for x in paginas[a][:4]).encode("utf-8")).hexdigest()[:12]
        if fechas.get(a, [None])[0] != huella:
            fechas[a] = [huella, hoy]
    fechas = {a: fechas[a] for a in paginas}
    libro.write_text(json.dumps(fechas, ensure_ascii=False, indent=1), encoding="utf-8")
    (RAIZ / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{DOMINIO}/{u}</loc><lastmod>{fechas[u or 'index.html'][1]}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    # 5) llms.txt: resumen de la empresa y sus páginas principales para los asistentes de IA (formato de llmstxt.org).
    # Solo repite datos ya publicados en el sitio; los nombres salen del encabezado visible de cada página.
    def _h1(a):
        m = re.search(r"<h1[^>]*>(.*?)</h1>", paginas[a][3], flags=re.S)
        return html_lib.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else a

    def _tipos(a):
        return json.dumps(paginas[a][4], ensure_ascii=False) if paginas[a][4] else ""

    def _lista(archivos):
        return "".join(f"- [{_h1(a)}]({DOMINIO}/{'' if a == 'index.html' else a})\n" for a in archivos)

    productos_ = ["productos.html"] + [a for a in paginas if '"ItemList"' in _tipos(a) and a != "productos.html"]
    servicios_ = ["servicios.html"] + [a for a in paginas if '"Service"' in _tipos(a) and a not in EN_PARES]
    servicios_.insert(servicios_.index("tratamiento-de-superficies.html") + 1, GUIA)
    empresa_ = [a for a in ("nosotros.html", "contacto.html", "compras.html", "preguntas-frecuentes.html") if a in paginas]
    (RAIZ / "llms.txt").write_text(
        "# Química Magna de México\n\n"
        "> Fabricante de productos químicos para mantenimiento y limpieza industrial en Saltillo, Coahuila, México. "
        "Ofrece tratamiento de superficies, limpieza y mantenimiento industrial y tratamiento de aguas. Certificación ISO 9001:2015.\n\n"
        "- Dirección: Telares #130, Col. La Aurora, C.P. 25298, Saltillo, Coahuila, México.\n"
        "- Teléfono: (844) 431 11 27. WhatsApp: (844) 594 05 45. Correo: ventas@quimicamagna.com.\n"
        "- Horario: lunes a viernes de 8:30 a 18:00; sábado de 9:00 a 14:30.\n"
        "- Entregas en Saltillo, Ramos Arizpe y Monterrey; envíos por paquetería a otras ciudades.\n"
        "- Los precios se dan por cotización, con respuesta en menos de 24 horas, en días hábiles.\n"
        "- La hoja de datos de seguridad (HDS, NOM-018-STPS-2015) se entrega con la compra, o antes a solicitud. La ficha técnica se envía a solicitud.\n"
        "- Factura electrónica (CFDI). Pago por transferencia bancaria; crédito, previa autorización.\n\n"
        "## Productos\n\n" + _lista(productos_) + "\n## Servicios\n\n" + _lista(servicios_)
        + "\n## Empresa\n\n" + _lista(empresa_) + "\n## English\n\n" + _lista(list(EN_PARES)), encoding="utf-8")
    print("ok:", len(paginas), "páginas,", len(PRODUCTOS), "productos")


if __name__ == "__main__":
    main()
