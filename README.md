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
producto-NOMBRE.html       Una página por producto (71), generada sola: presentaciones y ficha técnica, sin precios; la hoja de seguridad se entrega con la compra
producto.html              Solo redirige los enlaces viejos
servicios.html             Tratamiento de superficies y mantenimiento industrial
tratamiento-de-aguas.html  Torres, ósmosis, albercas, equipos y pólizas
laboratorio.html           Análisis fisicoquímicos y microbiológicos
nosotros.html              Empresa, certificados ISO 9001:2015 (Saltillo y Arteaga), política de calidad
contacto.html              Datos de contacto y formulario
cotizacion.html            Lista de cotización (sin crear cuenta)
aviso-de-privacidad.html   Borrador según art. 15 de la LFPDPPP 2025
assets/css/styles.css      Estilos y tokens de diseño (colores, tipografía, espaciado)
src/datos.json             ÚNICA fuente de datos: empresa, categorías y los 71 productos. Aquí se edita.
assets/js/datos.js         Copia generada para el navegador. No se edita a mano.
assets/js/app.js           Buscador, filtros, lista de cotización y formularios
assets/js/tema.js          Versión de color elegida (solo mientras se decide; ver abajo)
assets/fonts/              Tipografías Archivo e Inter (licencia SIL Open Font License), servidas desde el propio sitio
assets/docs/               Certificados ISO 9001 (TÜV NORD)
src/build.py               Genera los .html (encabezado y pie comunes). No se sube al hosting.
_headers                   Encabezados de seguridad para Netlify / Cloudflare Pages
```

## Cómo editar

- **Productos:** `src/datos.json`, un renglón por producto. Puede agregarle `"foto"`, `"ficha"` (PDF), `"aspecto"`, `"ph"`, `"dilucion"`, `"base"`, `"biodegradable": true` o `"presentaciones"`. Lo que no se llene no se muestra. Después ejecute `python src/build.py`: se regeneran las 71 páginas, el catálogo y el mapa del sitio.
- **Fotos en las tarjetas:** una tarjeta muestra foto solo si el producto o tratamiento tiene la suya. Para usar mientras tanto la foto de la categoría en todas, ponga `"fotoDeCategoriaEnTarjetas": true` en `src/datos.json`.
- **Hojas de seguridad:** la empresa las entrega con la compra; la página solo lo informa en cada producto.
- **Textos de las páginas, encabezado y pie:** `src/build.py`, luego ejecutar `python src/build.py`.
- **Colores y tipografía:** variables al inicio de `assets/css/styles.css`.
- **Regla:** no usar `style="..."` dentro del HTML. La política de seguridad (`_headers`) los bloquea.

## Versiones de color

La franja de prueba trae un selector con cuatro versiones: Blanco, Hielo, Arena y Marino. También se puede abrir una versión directa agregando `?tema=hielo`, `?tema=arena` o `?tema=marino` a la dirección.
Cuando la empresa elija una, se copian sus valores al bloque `:root` de `assets/css/styles.css`, se borran los bloques `html[data-tema=...]` y se quita el selector junto con la franja de prueba.

## Qué se revisó (15 de diciembre de 2026)

- 82 páginas (11 generales y 71 de producto) en escritorio (1280 px) y celular (390 px): sin desbordes ni errores de JavaScript.
- Política de seguridad de contenido estricta: 0 bloqueos.
- Buscador, filtros, lista de cotización, formularios y enlaces internos: 45 pruebas automáticas, todas aprobadas.
- Contraste de color: 16 combinaciones, todas cumplen WCAG 2.2 AA.
- Cada página tiene un solo título principal, textos alternativos en las imágenes y etiquetas en todos los campos.

## Antes de publicar en el dominio real

1. Reemplazar las fotos por fotos propias en alta resolución (mínimo 1600 px de ancho) y tomar una foto de cada producto.
2. Subir las fichas técnicas (opcional).
3. Completar las especificaciones de cada producto y marcar los biodegradables.
4. Conectar los formularios a un servicio de correo (Netlify Forms, Formspree o el servidor de la empresa). Hoy preparan el mensaje y lo mandan por WhatsApp o correo.
5. Revisar con un abogado el aviso de privacidad.
6. Quitar la franja “Versión de prueba” en `src/build.py` (variable AVISO_PRUEBA) y volver a generar.
7. Apuntar el dominio quimicamagna.com al nuevo hosting.

Guía de diseño completa: documento “Química Magna — Guía de diseño del sitio web”.
