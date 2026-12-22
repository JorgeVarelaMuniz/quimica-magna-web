"""Pone en la página las fotos de producto que la empresa guarda en Google Drive (carpeta PAGINA WEB).

Uso:  python3 src/fotos_drive.py DESCARGA.zip [OTRA.zip ...] [--probar]

Drive descarga la carpeta como uno o varios .zip con un .docx por producto. Cada .docx trae la foto
recortada (PNG con fondo transparente). Este programa:
  1. abre cada .docx y toma su imagen más grande,
  2. recorta lo transparente (o el blanco) que sobra alrededor,
  3. la reduce a 720 px como máximo y la guarda en assets/img/prod/<id>.webp, con fondo transparente,
  4. anota la foto y su tamaño en src/datos.json.
Con --probar solo dice qué haría, sin escribir nada.

Los documentos que no están en NOMBRES se reportan y no se usan: o no son productos de la página
o falta confirmar algo con la empresa (ver el documento de preguntas).
"""
import io, json, os, re, sys, unicodedata, zipfile
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LADO = 720  # pixeles como máximo: la foto se ve a unos 360 px, el doble para pantallas nítidas

# Nombre del documento en Drive (sin acentos ni mayúsculas) -> id del producto en la página
NOMBRES = {
    "aflojatodo": "aflojatodo", "antispatter": "antispatter", "dielectnf": "dielect-nf",
    "electroklyn": "electroklyn", "espumact": "espum-act",
    "magno roll f1": "magno-roll-f1", "magno roll f2": "magno-roll-f2",
    "magno clean mdi": "magno-clean-mdi", "magno grass sw": "magno-grass-sw",
    "magno kloro": "magno-kloro", "magno pin 50 maybe": "magno-pin-50", "magno pin 50": "magno-pin-50",
    "aceite polish": "aceite-polish", "lustra pisos con aroma": "lustra-pisos", "magno sarr": "magno-sarr",
    "shampoo para manos": "shampoo-para-manos",
    "alto brillo": "alto-brillo", "desmosil": "desmosil", "grasa litio": "grasa-litio", "solvetronico": "solvetronico",
    "magno germ": "magno-germ", "magno biocida 20": "magno-biocida-20",
    "magno coolant sm": "magno-coolant-sm", "mango coolant sm": "magno-coolant-sm",  # así viene escrito en Drive
    "compuesto aflojatodo": "aflojatodo-magno",
    "tcc3-magno": "tcc-3-magno", "antiox t-ol": "antiox-t-ol", "antioxidante sf-900": "antiox-sf900",
    "magno coolant s": "magno-coolant-s", "magno coolant smd02": "magno-coolant-smd02",
    "acido para baterias": "acido-baterias", "magno bright fc": "magno-bright-fc", "magno dex 5000": "magno-dex-5000",
}
# Se dejan fuera a propósito hasta que la empresa conteste
APARTE = {
    "magno grass super mini maybe": "salen botellas de 1 L y 500 ml; la página dice que no se vende por litro",
    "antichispa": "no está en la página", "antispatter a": "no está en la página",
    "citrisol v": "no está en la página", "lubricon mf1 magno": "no está en la página",
    "shampoo para manos a": "es el amarillo, con clave de cliente en la etiqueta; se usa 'Shampoo para manos'",
    "copy of magno germ": "copia repetida",
    "limpiador de inyectores 1": "no está en la página", "limpiador industrial aromatico": "no está en la página",
}


def clave(nombre):
    n = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\.docx$", "", n)
    n = re.sub(r"\s*\(\d+\)$", "", n)  # "Antichispa (1)" cuando Drive repite nombres
    return re.sub(r"\s+", " ", n).strip()


def documentos(rutas):
    """(nombre del .docx, bytes) de cada documento dentro de los .zip de Drive (o .docx sueltos)."""
    for r in rutas:
        if r.lower().endswith(".docx"):
            yield os.path.basename(r), open(r, "rb").read()
            continue
        with zipfile.ZipFile(r) as z:
            for i in z.infolist():
                if i.filename.lower().endswith(".docx") and not i.is_dir():
                    yield os.path.basename(i.filename), z.read(i)


def imagen_mayor(docx):
    with zipfile.ZipFile(io.BytesIO(docx)) as z:
        medios = [i for i in z.infolist() if i.filename.startswith("word/media/")]
        if not medios:
            return None
        mejor, area = None, 0
        for i in medios:
            try:
                im = Image.open(io.BytesIO(z.read(i)))
                im.load()
            except Exception:
                continue  # emf, wmf u otro formato que no es foto
            if im.width * im.height > area:
                mejor, area = im, im.width * im.height
        return mejor


def quitar_fondo(im):
    """Para fotos con fondo blanco: deja solo el envase. Necesita `pip install "rembg[cpu]"`."""
    import cv2, numpy as np
    from rembg import new_session, remove
    global SESION
    SESION = SESION or new_session("isnet-general-use")
    a = np.array(remove(im.convert("RGB"), session=SESION, only_mask=True))
    # Se queda con la figura más grande y rellena huecos: un envase blanco no debe quedar agujerado
    contornos, _ = cv2.findContours((a > 127).astype("uint8"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m = np.zeros_like(a)
    cv2.drawContours(m, [max(contornos, key=cv2.contourArea)], -1, 255, -1)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), "uint8")), (5, 5), 0)
    im = im.convert("RGBA")
    im.putalpha(Image.fromarray(m))
    return im


SESION = None


def preparar(im):
    im = im.convert("RGBA")
    if im.getchannel("A").resize((64, 64)).getextrema()[0] > 200:
        im = quitar_fondo(im)
    caja = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if caja and caja != (0, 0, im.width, im.height):
        im = im.crop(caja)
    else:  # sin transparencia: recorta el blanco de alrededor
        gris = im.convert("L").point(lambda v: 255 if v < 245 else 0)
        caja = gris.getbbox()
        if caja:
            im = im.crop(caja)
    im.thumbnail((LADO, LADO), Image.LANCZOS)
    return im


def main(args):
    probar = "--probar" in args
    rutas = [a for a in args if not a.startswith("--")]
    if not rutas:
        sys.exit(__doc__)
    datos_ruta = os.path.join(RAIZ, "src", "datos.json")
    datos = json.load(open(datos_ruta, encoding="utf-8"))
    por_id = {p["id"]: p for p in datos["productos"]}
    hechos, fuera, sin_foto = [], [], []
    for nombre, docx in documentos(rutas):
        k = clave(nombre)
        if k in APARTE:
            fuera.append(f"{nombre}: {APARTE[k]}")
            continue
        pid = NOMBRES.get(k)
        if not pid or pid not in por_id:
            fuera.append(f"{nombre}: no sé a qué producto corresponde")
            continue
        im = imagen_mayor(docx)
        if im is None:
            sin_foto.append(nombre)
            continue
        im = preparar(im)
        destino = f"assets/img/prod/{pid}.webp"
        antes = "reemplaza" if por_id[pid].get("foto") else "nueva"
        if not probar:
            im.save(os.path.join(RAIZ, destino), "WEBP", quality=80, method=6)
            p = por_id[pid]
            p["foto"], p["fotoAncho"], p["fotoAlto"] = destino, im.width, im.height
        hechos.append(f"{pid}: {im.width}x{im.height} ({antes})")
    if not probar and hechos:
        with open(datos_ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(("PRUEBA, no se escribió nada\n" if probar else "") + f"fotos: {len(hechos)}")
    for x in hechos: print("  " + x)
    if fuera: print(f"no usados: {len(fuera)}"); [print("  " + x) for x in fuera]
    if sin_foto: print(f"documentos sin imagen: {sin_foto}")
    faltan = [p["nombre"] for p in datos["productos"] if not p.get("foto")]
    print(f"productos que siguen sin foto: {len(faltan)} de {len(datos['productos'])}")


if __name__ == "__main__":
    main(sys.argv[1:])
