# Sitio web de Química Magna de México

Sitio estático (HTML, CSS y JavaScript, sin dependencias externas). Funciona en cualquier hosting: Netlify, GitHub Pages, Cloudflare Pages o el servidor actual.

## Cómo verlo en la computadora

Abra `index.html` con doble clic. Para verlo igual que en internet:

```
python -m http.server 8000
```

y abra http://localhost:8000

## Estructura

```
index.html                 Inicio
productos.html             Catálogo: primero las categorías; al elegir una aparecen abajo sus productos
producto-NOMBRE.html       Una página por producto (89), generada sola: presentaciones y ficha técnica, sin precios; la hoja de seguridad se entrega con la compra
producto.html              Solo redirige los enlaces viejos
servicios.html             Los 3 servicios en una sola página: superficies, limpieza y mantenimiento, y tratamiento de aguas (con laboratorio)
nosotros.html              Empresa, certificado ISO 9001:2015 (Saltillo), política de calidad
contacto.html              Datos de contacto y formulario
cotizacion.html            Lista de cotización (sin crear cuenta)
aviso-de-privacidad.html   Borrador según art. 15 de la LFPDPPP 2025
assets/css/styles.css      Estilos y tokens de diseño (colores, tipografía, espaciado)
src/datos.json             ÚNICA fuente de datos: empresa, categorías y los 89 productos (catálogo 2026). Aquí se edita.
assets/js/datos.js         Copia generada para el navegador. No se edita a mano.
assets/js/app.js           Buscador, filtros, lista de cotización y formularios
assets/fonts/              Tipografías Archivo e Inter (licencia SIL Open Font License), servidas desde el propio sitio
assets/docs/               Certificados ISO 9001 (TÜV NORD)
src/build.py               Genera los .html (encabezado y pie comunes). No se sube al hosting.
_headers                   Encabezados de seguridad para Netlify / Cloudflare Pages
```

## Cómo editar

- **Productos:** `src/datos.json`, un renglón por producto. Puede agregarle `"foto"`, `"ficha"` (PDF), `"aspecto"`, `"ph"`, `"dilucion"`, `"base"`, `"biodegradable": true` o `"presentaciones"`. Lo que no se llene no se muestra. Después ejecute `python src/build.py`: se regeneran las páginas de producto, el catálogo y el mapa del sitio.
- **Fotos de producto:** van en `assets/img/prod/` y se anotan en el producto con `"foto"`, `"fotoAncho"` y `"fotoAlto"`. Hoy 17 productos tienen la foto de su envase, tomada del catálogo 2026 y verificada contra la etiqueta. Son recortes con fondo transparente (WebP): el sitio les pone a todas el mismo fondo gris azulado claro y una sombra suave (variables `--fondo-foto` y `--sombra-foto` en `assets/css/styles.css`), para que los envases blancos se distingan y todas las fotos se vean iguales. Una foto nueva debe venir recortada igual, sin fondo. En las listas, los que tienen foto salen primero. Una tarjeta sin foto propia no muestra imagen; para usar mientras tanto la foto de la categoría en todas, ponga `"fotoDeCategoriaEnTarjetas": true` en `src/datos.json`.
- **Fotos de tratamientos:** `assets/img/serv/`; se anotan como tercer dato de cada tratamiento en la lista `SERVICIOS` de `src/build.py`.
- **Hojas de seguridad:** la empresa las entrega con la compra; la página solo lo informa en cada producto.
- **Textos de las páginas, encabezado y pie:** `src/build.py`, luego ejecutar `python src/build.py`.
- **Colores y tipografía:** variables al inicio de `assets/css/styles.css`.
- **Regla:** no usar `style="..."` dentro del HTML. La política de seguridad (`_headers`) los bloquea.

## Reglas para no saturar (revisión del 15 de diciembre de 2026)

- **Cada cosa, una sola vez.** Un menú de 5 destinos, un buscador (el de arriba; en Productos filtra al escribir), un botón de WhatsApp (el flotante) y una acción principal por pantalla.
- **Un tema, un lugar.** Lo que se compra va en Productos; lo que se contrata, en Servicios. Los químicos para agua y albercas son productos; el servicio de Tratamiento de aguas solo lista laboratorio, equipos, pólizas y agua de proceso, y enlaza a esos productos.
- **Ninguna foto dos veces.** Las categorías de producto usan la foto recortada de un envase de esa categoría; las fotos de industria y de servicio no se repiten entre páginas.
- **El inicio solo orienta:** portada, cuatro datos de confianza, productos por industria, servicios y un cierre con una acción. El formulario está en Contacto y en Mi cotización.
- **No repetir un dato en la misma pantalla.** En la página de producto, la tabla “Datos del producto” aparece solo cuando hay datos propios (aspecto, pH, dilución, base, biodegradable).
- **Antes de agregar algo, preguntar qué se quita.** Si un enlace nuevo lleva a donde ya lleva otro en la misma pantalla, sobra uno.

## Decisiones de uso (revisión del 15 de diciembre de 2026)

- **Buscar:** al escribir, los resultados ocupan el lugar de las categorías, para que se vean de inmediato. Entiende varias palabras en cualquier orden, sin acentos y en singular o plural. Si no hay resultados, lo dice, deja las categorías a la vista y ofrece WhatsApp. También entiende palabras del cliente que el catálogo dice de otra forma (lista `sinonimos` en `src/datos.json`: sanitizante, sarro, piscina, quitagrasa…) y, si lo buscado es un servicio (galvanizado, laboratorio), ofrece el enlace a Servicios.
- **Orden de las categorías:** por uso, no alfabético: industrial (desengrasantes, ácidos, refrigerantes), automotriz (solventes, transportes) y aerosoles, higiene (desinfectantes, limpieza institucional) y agua (químicos, albercas). Dentro de cada categoría, el orden del catálogo, con los que tienen foto primero.
- **Listas de producto en renglones** (foto chica, nombre, descripción y acciones): se leen más rápido que las tarjetas y en celular caben varios por pantalla. Por industria o “todos”, van agrupados por categoría, como en el catálogo impreso.
- **Confirmaciones:** el aviso de “se agregó” sale arriba, dice producto, presentación y cantidad, y no tapa botones. En la página de producto la confirmación queda junto al botón.
- **Formularios:** piden nombre (obligatorio), empresa y detalles. No piden correo ni teléfono: quien escribe queda identificado por el medio que usa (WhatsApp o correo). El error aparece junto al campo y el cursor se coloca ahí.
- **Envío:** como el sitio no tiene servidor, abre WhatsApp o el correo del cliente con la solicitud escrita. Si no se abre, hay un botón para copiar la solicitud. La lista de Mi cotización solo viaja desde esa página.
- **WhatsApp:** un solo acceso por pantalla. No hay botón flotante en Contacto, Mi cotización ni en las páginas de producto.
- **Celular:** botón de WhatsApp redondo y chico, servicios en renglones, enlaces con área suficiente para el dedo.
- **Celular (360 a 412 px, los tamaños más comunes):** logotipo y “Mi cotización” en un solo renglón; en un producto sin foto propia, primero van el nombre, la descripción y cómo pedirlo, y la imagen ilustrativa queda abajo; al abrir una categoría se llega directo a sus productos, sin una animación larga.
- **Botón Atrás:** al volver de un producto, la lista queda donde la persona estaba (Baymard: el 13 % de los sitios no lo hace y estorba).
- **Botón de WhatsApp:** se aparta solo mientras taparía la franja de datos del inicio o el aviso de privacidad; en lo demás siempre está.
- **Sin animaciones al desplazar ni videos de fondo:** NN/g encontró que el texto que aparece animado al bajar retrasa la lectura, y los videos de fondo hacen lenta la página. Solo hay transiciones breves entre páginas, apagadas para quien pide menos movimiento. Los videos y antes/después de tratamientos se agregarán cuando la empresa mande material propio.
- **Google (18 de diciembre):** títulos cortos con "| Química Magna" al final y descripciones de 155 caracteres o menos, sin frases cortadas; nombre del sitio (WebSite) y coordenadas en los datos del negocio; sin marcado Product (Google lo pide con precio o reseñas). El .htaccess redirige las 25 direcciones viejas que Google tiene indexadas y pasa quimicamagna.com sin www a https://www.quimicamagna.com.
- **Listas abiertas, no plegadas:** las guías de NN/g y de diseño de gobiernos (GOV.UK, Unión Europea) piden no esconder en acordeones lo que casi todos necesitan ver. Por eso los productos se muestran abiertos; solo los grupos de la vista por industria se pueden plegar, y empiezan abiertos.

## De dónde sale cada dato (para no inventar)

- **Productos, descripciones y sector de cada uno:** catálogo 2026. Un producto lleva la etiqueta de un sector solo si el catálogo lo lista en esa sección; en el catálogo los aerosoles son una línea aparte, sin sector; cuatro llevan sector por su uso (Aflojatodo, Carboklyn y Espum Act en Automotriz, Antispatter en Metalmecánica), pendiente de confirmar por la empresa.
- **Categorías:** salen de las secciones del catálogo, con el nombre que usa el cliente al buscar (16 dic 2026): “Ácidos” del catálogo es **Ácidos y desoxidantes** (“decapante” también se entiende como quitar pintura, que está en Solventes); “Líneas de transportes” es **Cuidado automotriz** (el nombre que usa Mercado Libre México); **Refrigerantes de corte y antioxidantes** junta Refrigerantes de maquinado y Antioxidantes (“refrigerante” solo se confunde con el anticongelante o el gas del aire acondicionado); **Limpieza institucional** junta Aceites y ácidos, Shampoos, Aromas y Desinfectantes del sector institucional. Desengrasantes, Solventes, Aerosoles, Desinfectantes, Albercas y Químicos para tratamiento de agua (en el catálogo, “Productos industriales”) conservan su nombre. Los enlaces y direcciones con los nombres anteriores siguen funcionando.
- **Presentaciones:** galón, porrón, tambo y contenedor (confirmado por la empresa el 15-dic-2026). El litro no se ofrece en el sitio: solo se vende en mostrador.
- **Política, misión, visión y valores:** texto del catálogo 2026, tal cual.
- **El año de fundación no se publica. Cotización en menos de 24 horas, sin precios, hoja de seguridad con la compra:** respuestas de la dirección.
- **Certificados ISO:** los dos PDF de TÜV NORD.
- **Redacción propia del sitio:** el titular de la portada (“Líder en soluciones químicas”, elegido por la dirección) y los textos cortos de cada categoría e industria, que resumen los productos que contienen.

## Color

La empresa eligió la versión Blanco: fondo blanco suave (`#F7F9FB`), con encabezado, campos y botones en blanco puro. Las versiones Hielo y Marino y el selector de colores se quitaron. La franja "Versión de prueba para revisión interna" (`AVISO_PRUEBA` en `src/build.py`) se quita al publicar en el dominio definitivo.

## Catálogo 2026

Los productos y servicios siguen el archivo “CATALOGO ultimo 2026”. Respecto al catálogo 2021:

- **Salieron** (no aparecen en 2026): Magno Clean M 500, Magno Bright FC Plus, Desincrustante Magno K, Magno Coolant ALC1 M, Magno Drawsint 33, Sanitec Magno, Sanitec en aerosol y Sanitec base aceite.
- **Cambiaron de nombre:** Magna Crema → Limpia Manos Exfoliante; Citrisolv → Limpiador Magno; Antiadherente → Antiadherente LS.
- **Entraron 26:** Magno Clean MDI, Magno Clean OX, Magno Dex 3000, ácido sulfúrico, ácido para baterías, Nital 5%, Magno Coolant SMD02, Stamp Press Magno, Agua Glicol Magno, Antiox SF900, T-OL, LPU y SF/PR, Aflojatodo Magno, Anticongelante concentrado, Espum Act, Aceite Polish, Alto Brillo, ácido muriático, Shampoo para manos, Shampoo Minsa, Softly Magno, Deter H Plus Magno, Aromas, Jarciería y Alguicida L.
- **Biodegradables** (así lo dice el catálogo): Magno Grass Super, Magno Clean MDI y Magno Coolant SMD02.
- **Fotos que no se usaron:** las de uso (manos, motores, albercas) parecen fotos de internet y una trae marca de agua de Shutterstock. Solo se usaron los envases con etiqueta de la empresa y las piezas de los tratamientos.

## Qué se revisó (15 de diciembre de 2026)

- 98 páginas (9 generales y 89 de producto) en escritorio (1280 px) y celular (390 px): sin desbordes ni errores de JavaScript.
- Política de seguridad de contenido estricta: 0 bloqueos.
- Buscador, categorías, lista de cotización, formularios y enlaces internos: 121 pruebas automáticas (más 18 de casos raros en la cotización), todas aprobadas.
- El inicio en celular pasó de 8,840 px de alto a 4,020 px.
- Contraste de color revisado: cumple WCAG 2.2 AA.
- Cada página tiene un solo título principal, textos alternativos en las imágenes y etiquetas en todos los campos.

## Antes de publicar en el dominio real

1. Reemplazar las fotos de portada, industrias y categorías por fotos propias en alta resolución (mínimo 1600 px de ancho), tomar la foto de los 72 productos que aún no la tienen y confirmar el derecho de uso de las fotos de tratamientos.
2. Subir las fichas técnicas (opcional).
3. Completar las especificaciones de cada producto y marcar los biodegradables.
4. Conectar los formularios a un servicio de correo (Netlify Forms, Formspree o el servidor de la empresa). Hoy preparan el mensaje y lo mandan por WhatsApp o correo.
5. Revisar con un abogado el aviso de privacidad.
6. Quitar la franja “Versión de prueba” en `src/build.py` (variable AVISO_PRUEBA) y volver a generar.
7. Apuntar el dominio quimicamagna.com al nuevo hosting.

Guía de diseño completa: documento “Química Magna — Guía de diseño del sitio web”.

## Fotos

Las fotos de la portada, las cuatro industrias y nueve categorías son de Unsplash (licencia gratuita, uso comercial permitido). El autor y la página de cada una están en `assets/img/CREDITOS.md`. Las fotos de envases son de la empresa. Las de servicios vienen del catálogo y del volante en baja resolución: falta que la empresa entregue las originales.

## Cambios del 16 de diciembre de 2026

- **Logotipo:** el encabezado usa el logotipo completo de la empresa (`assets/img/logo-quimica-magna.png`), tomado de la portada del catálogo 2026 y con fondo transparente. El icono de la pestaña (`icono.png`) es el recuadro QM recortado al marco azul, sin cuadro blanco.
- **Teléfono principal:** (844) 431 11 27 (indicado por la empresa; coincide con su ficha de Google Maps). El (844) 193 01 05 queda como segundo.
- **Ubicación:** Contacto y el pie enlazan la ficha de la empresa en Google Maps.
- **Tarjetas:** al pasar el cursor o llegar con el teclado se marca la tarjeta completa (un solo destino por tarjeta).
- **Movimiento:** solo para avisar qué cambió (panel que se abre, producto agregado, cambio de página), entre 0.15 y 0.35 s, y apagado con "reducir movimiento".
- **Antes y después:** en Limpieza y mantenimiento industrial, con dos pares de fotos reales del sitio actual de la empresa. Son de baja resolución; falta que la empresa entregue las originales.
- **Envío directo al correo de ventas (preparado, apagado):** se enciende escribiendo la clave de Web3Forms en `src/datos.json` → `empresa.claveFormulario` y volviendo a generar. Con la clave, los formularios piden "Correo o teléfono" solo para el envío por correo, la política de seguridad permite únicamente `api.web3forms.com` y el aviso de privacidad menciona el servicio. Sin la clave todo queda como antes. Pruebas: `python3 qa/directo.py sitio`.
- **Servidor de la empresa (FTP):** se suben todos los archivos de la carpeta del sitio menos `src/` y `README.md`. El archivo `.htaccess` lleva los encabezados de seguridad para Apache.
- **Pruebas:** 134 funcionales, 18 de casos raros y 16 del envío directo.

## Páginas de categoría e industria

Cada categoría (`desengrasantes.html`, `albercas.html`…) y cada industria (`industria-metalmecanica.html`…) tiene su propia página, generada por `src/build.py` con la lista ya escrita en el HTML, su título y su dirección. Es el mismo catálogo de `productos.html`; al elegir una categoría la dirección cambia a la de su página. El orden de los productos dentro de cada categoría es el orden en que aparecen en `src/datos.json`: primero lo que más se busca (según los más vendidos de Mercado Libre México y reportes de la industria, diciembre de 2026), tenga foto o no. Cuando la empresa diga cuáles son sus más vendidos, se reordena ahí.

## Productos en dos categorías

Cuando el catálogo pone un producto en dos secciones, el producto tiene su categoría principal (`linea`) y aparece también en la otra (`tambienEn`). Hoy son los seis desinfectantes del sector institucional (pág. 20 del catálogo), que también salen en Limpieza institucional. Magno Bright FC sale solo en Ácidos y desoxidantes: la empresa pidió quitarlo de Cuidado automotriz el 24 de diciembre de 2026, aunque el catálogo lo pone en las dos (pág. 13). Su ficha, su ruta y las vistas por industria usan solo la categoría principal, para que nada salga repetido. Una categoría que recibe productos de otra lleva su lista `orden` en `src/datos.json`; `src/build.py` se detiene si no coincide.

`python3 qa/catalogo.py sitio` compara la categoría e industrias de los 90 productos con las secciones del catálogo 2026.

## Cambios del 21 de diciembre (versión 2026-12-21a)

- Inicio: se quitó el enlace "Ver todos los servicios" porque los tres servicios ya se ven ahí.
- Productos: se quitó la frase "Agregue a su lista lo que le interese…".
- Páginas de industria: las categorías empiezan cerradas, cada una como caja con "Ver N productos" y flecha (al abrir dice "Cerrar"). Si hay una sola categoría, se abre sola. Lo que la persona abre se recuerda al volver con Atrás, y Ctrl+F encuentra productos aunque su categoría esté cerrada (`hidden="until-found"`).
- 22 de diciembre: 32 fotos de Drive puestas (41 productos con foto). Las que traen fondo blanco se recortan solas; para eso hace falta `pip install "rembg[cpu]"`.
- Fotos de Drive: `python3 src/fotos_drive.py <descarga de Drive>.zip` toma la foto de cada .docx, la recorta, la reduce a 720 px y la anota en `src/datos.json`. Con `--probar` solo muestra qué haría.
