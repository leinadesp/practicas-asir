#!/usr/bin/env python3
# =====================================================================
# build.py  -  Versión 3.0
# Genera la web (varias páginas, tema oscuro, sin dependencias externas
# en el navegador) a partir de los README.md del repositorio:
#
#   _sitio/index.html                portada: presentación, panel por temas, los dos cursos y una pregunta
#   _sitio/repaso.html               todas las preguntas
#   _sitio/segundo/index.html        2º: prácticas (con filtro por tema), material de apoyo y proyecto
#   _sitio/segundo/sss/pNN.html      una página por práctica
#   _sitio/segundo/pi/piNN.html      una página por parte del proyecto intermodular (carpeta piNN/)
#   _sitio/segundo/apoyo/TEMA.html   material de apoyo (carpeta extras/)
#   _sitio/primero/index.html        1º: guías por asignatura
#   _sitio/primero/ASIG/GUIA.html    una página por guía (carpeta guias/)
#   .../img/CARPETA/                 capturas (carpeta img/ junto al README; en el texto:
#                                    ![descripción](img/x.png "pie de la captura"))
#   _sitio/404.html, .htaccess       página de error y redirecciones de las direcciones antiguas
#   _sitio/assets/                   estilos, scripts, fuente y buscador
#
# Los README.md son la única fuente: se edita el README y se vuelve a generar.
#
# Uso (desde la raíz del repositorio; hace falta pip install markdown pygments):
#           python3 web/build.py
#           y se copia el contenido de _sitio/ a la carpeta practicas/ del servidor
# Para verla desde el disco sin la cabecera de danielcastilla.es:  --base /
# Opciones: --salida CARPETA   (por defecto _sitio)
# Permisos: chmod 644 (se ejecuta con python3, no hace falta permiso x)
#
# Etiquetas de una práctica: una línea invisible bajo el título del
# README, por ejemplo   <!-- etiquetas: SSH, ufw, Debian -->
#
# Guías anteriores (carpeta guias/): cada guía es guias/SLUG/README.md con
#   # Título
#   <!-- etiquetas: Windows Server, RAID -->
#   <!-- fecha: 2026-05-12 -->
# y sus capturas en guias/SLUG/img/ (en el texto: ![](img/captura.png)).
#   (la fecha puede llevar hora, 2025-11-16 18:26, para ordenar las del mismo día)
# La descripción de la tarjeta sale de la sección «## Objetivo» de la guía.
# Si la carpeta guias/ no existe, la web se genera igual, sin esa sección.
#
# Proyecto intermodular (carpetas pi01, pi02…): cada una es piNN/README.md con
#   # PI-1. Título
#   <!-- etiquetas: Docs as Code, Docker -->
#   <!-- repo: https://github.com/USUARIO/REPO_PROPIO -->   (opcional: su repositorio aparte)
# y una fila en el README principal, dentro de «## Proyecto intermodular»:
#   | PI-1 | [Título](pi01/README.md) | Descripción |
# Si no hay carpetas piNN, la web sale igual, sin esa sección.
#
# Secciones de la portada (se buscan en el README por el principio del título «## …»):
#   S&S&S … (prácticas y su tabla), Material de apoyo, PI … (proyecto intermodular),
#   ISO … (guías anteriores).
#
# Historial de cambios:
#   v3.0 (29-12-2026) Diseño nuevo: panel de parcheo por temas, tema claro y oscuro,
#                     índice de cada página, página de repaso y buscador sin servidor.
#   v2.6 (21-12-2026) Buscador en todas las páginas (buscador.json) y versión imprimible / PDF.
#   v2.5 (02-12-2026) Tres bloques: S&S&S (prácticas), PI (proyecto intermodular)
#                     e ISO (guías anteriores). Sin SAD, SRI y ADA en la portada.
#   v2.4 (02-12-2026) Sección «Proyecto intermodular» (carpetas piNN) y
#                     títulos generales «Prácticas de 2º de ASIR».
#   v2.3 (02-12-2026) Sección «Guías anteriores» (carpeta guias/) con
#                     imágenes, tarjetas en la portada y panel lateral.
#   v1.0 (26-11-2026) Una sola página.
#   v2.2 (26-11-2026) Enlace a danielcastilla.es en la barra superior.
#   v2.1 (26-11-2026) Diagramas Mermaid (se dibujan en el navegador) y
#                     carpeta extras/ para material de apoyo.
#   v2.0 (26-11-2026) Varias páginas, tema oscuro, menú lateral, filtro,
#                     botón de copiar y resaltado de código.
# =====================================================================
import argparse, datetime, html, json, re, shutil, sys
from html.parser import HTMLParser
from pathlib import Path
from string import Template

import markdown
from pygments.formatters import HtmlFormatter

sys.path.insert(0, str(Path(__file__).parent))
import qr

RAIZ = Path(__file__).resolve().parent.parent
WEB = RAIZ / "web"
PLANTILLA_REPO = "https://github.com/TU_USUARIO/TU_REPOSITORIO"

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default="https://github.com/leinadesp/practicas-asir", help="URL del repositorio de GitHub")
ap.add_argument("--salida", default=str(RAIZ / "_sitio"), help="carpeta de salida")
ap.add_argument("--base", default="/practicas/", help="ruta donde se publica: / o, dentro de otra web, /practicas/")
ap.add_argument("--dominio", default="danielcastilla.es", help="dominio de la web, para el QR")
args = ap.parse_args()
BASE_URL = "/" + args.base.strip("/") + "/" if args.base.strip("/") else "/"
if args.repo == PLANTILLA_REPO:
    print("AVISO: falta --repo con tu URL real; el QR apunta a una dirección de ejemplo.", file=sys.stderr)
REPO = args.repo.rstrip("/")
SALIDA = Path(args.salida)

# --- Markdown -------------------------------------------------------------
md = markdown.Markdown(
    extensions=["tables", "fenced_code", "sane_lists", "toc", "codehilite"],
    extension_configs={
        "codehilite": {"guess_lang": False, "css_class": "codehilite"},
        "toc": {"toc_depth": "2-2", "permalink": False},
    },
)


MERMAID = re.compile(r"```mermaid\n(.*?)```", re.S)


def quitar_comentarios(texto):
    """Quita los comentarios HTML que empiezan una línea (como las etiquetas),
    sin tocar los bloques de código ni el código en línea."""
    partes = re.split(r"(^```.*?^```[^\n]*$)", texto, flags=re.S | re.M)
    for i in range(0, len(partes), 2):
        partes[i] = re.sub(r"(?m)^<!--.*?-->\n?", "", partes[i], flags=re.S)
    return "".join(partes)


def convertir(texto):
    # Los diagramas Mermaid se sacan antes de convertir y se devuelven como
    # <pre class="mermaid">: los dibuja el navegador (assets/mermaid.min.js).
    bloques = []

    def guarda(m):
        bloques.append(m.group(1))
        return f"\n\nMERMAIDBLOQUE{len(bloques) - 1}X\n\n"

    texto = MERMAID.sub(guarda, texto)
    md.reset()
    h = md.convert(texto)
    for i, b in enumerate(bloques):
        h = h.replace(f"<p>MERMAIDBLOQUE{i}X</p>", f'<pre class="mermaid">{html.escape(b)}</pre>')
    # enlaces a carpetas del repositorio -> páginas de la web
    h = re.sub(r'href="p(\d\d)/README\.md"', r'href="p\1.html"', h)
    h = re.sub(r'href="pi(\d\d)/README\.md"', r'href="pi\1.html"', h)
    h = re.sub(r'href="extras/([a-z0-9-]+)/README\.md"', r'href="\1.html"', h)
    h = re.sub(r'href="(?:guias/|\.\./)([a-z0-9-]+)/README\.md"', r'href="guia-\1.html"', h)
    # las tablas van dentro de una caja con desplazamiento horizontal
    h = h.replace("<table>", '<div class="tabla"><table>').replace("</table>", "</table></div>")
    return h


def esc(t):
    return html.escape(t, quote=True)


# --- Lectura de los README --------------------------------------------------
principal = (RAIZ / "README.md").read_text(encoding="utf-8")
titulo_sitio = re.match(r"# (.*)\n", principal).group(1)
principal = re.sub(r"^# .*\n", "", principal, count=1)
trozos = re.split(r"(?m)^## ", principal)
intro_md = trozos[0]
otras = {t.split("\n", 1)[0].strip(): "## " + t for t in trozos[1:]}


def clave(prefijo):
    """Título de la sección del README que empieza por ese texto."""
    return next((k for k in otras if k.startswith(prefijo)), "")


filas = re.findall(r"(?m)^\| (P\d+) \| \[(.+?)\]\((p\d\d)/README\.md\) \| (.+?) \|\s*$", principal)
if not filas:
    sys.exit("No encuentro la tabla de prácticas en README.md")
trata = {carpeta: (cod, nombre, desc) for cod, nombre, carpeta, desc in filas}

practicas = []
for d in sorted(RAIZ.glob("p[0-9][0-9]")):
    texto = (d / "README.md").read_text(encoding="utf-8")
    m = re.match(r"# (P\d+)\. (.*)\n", texto)
    codigo, titulo = (m.group(1), m.group(2)) if m else (d.name.upper(), d.name)
    et = re.search(r"<!--\s*etiquetas:\s*(.*?)\s*-->", texto)
    etiquetas = [t.strip() for t in et.group(1).split(",") if t.strip()] if et else []
    limpio = quitar_comentarios(texto)
    cuerpo = convertir(re.sub(r"^# .*\n", "", limpio, count=1))
    secciones = [(t["id"], t["name"]) for t in md.toc_tokens]
    ob = re.search(r"## Objetivo\n(.+?)(?:\n\n|\n#|\Z)", limpio, flags=re.S)
    objetivo = ob.group(1).strip().replace("\n", " ") if ob else ""
    objetivo = re.sub(r"[`*_]", "", objetivo)
    pendiente = "Pendiente de redactar" in texto or "En curso" in texto
    practicas.append(dict(
        carpeta=d.name, codigo=codigo, titulo=titulo, etiquetas=etiquetas, cuerpo=cuerpo,
        secciones=secciones, objetivo=objetivo, pendiente=pendiente,
        desc=trata.get(d.name, ("", "", ""))[2],
    ))

filas_pi = re.findall(r"(?m)^\| (PI-\d+) \| \[(.+?)\]\((pi\d\d)/README\.md\) \| (.+?) \|\s*$", principal)
trata_pi = {carpeta: desc for cod, nombre, carpeta, desc in filas_pi}

proyecto = []
for d in sorted(RAIZ.glob("pi[0-9][0-9]")):
    if not (d / "README.md").exists():
        continue
    texto = (d / "README.md").read_text(encoding="utf-8")
    m = re.match(r"# (PI-\d+)\. (.*)\n", texto)
    codigo, titulo = (m.group(1), m.group(2)) if m else (d.name.upper(), d.name)
    et = re.search(r"<!--\s*etiquetas:\s*(.*?)\s*-->", texto)
    etiquetas = [t.strip() for t in et.group(1).split(",") if t.strip()] if et else []
    rp = re.search(r"<!--\s*repo:\s*(\S+)\s*-->", texto)
    limpio = quitar_comentarios(texto)
    cuerpo = convertir(re.sub(r"^# .*\n", "", limpio, count=1))
    secciones = [(t["id"], t["name"]) for t in md.toc_tokens]
    ob = re.search(r"## Objetivo\n(.+?)(?:\n\n|\n#|\Z)", limpio, flags=re.S)
    objetivo = re.sub(r"[`*_]", "", ob.group(1).strip().replace("\n", " ")) if ob else ""
    proyecto.append(dict(carpeta=d.name, codigo=codigo, titulo=titulo, etiquetas=etiquetas, cuerpo=cuerpo,
                         secciones=secciones, objetivo=objetivo, repo_propio=rp.group(1) if rp else "",
                         desc=trata_pi.get(d.name, "")))

extras = []
for d in sorted((RAIZ / "extras").glob("*/README.md")) if (RAIZ / "extras").exists() else []:
    texto = d.read_text(encoding="utf-8")
    titulo = re.match(r"# (.*)\n", texto).group(1)
    et = re.search(r"<!--\s*etiquetas:\s*(.*?)\s*-->", texto)
    etiquetas = [t.strip() for t in et.group(1).split(",") if t.strip()] if et else []
    limpio = quitar_comentarios(texto)
    cuerpo = convertir(re.sub(r"^# .*\n", "", limpio, count=1))
    secciones = [(t["id"], t["name"]) for t in md.toc_tokens]
    ob = re.search(r"\n(?!#)(.+?)\n\n", limpio)
    extras.append(dict(carpeta=d.parent.name, titulo=titulo, etiquetas=etiquetas, cuerpo=cuerpo,
                       secciones=secciones, objetivo=re.sub(r"[`*_]", "", ob.group(1)) if ob else ""))



def acortar(texto, limite=170):
    """Recorta en una palabra entera y añade «…» si hace falta."""
    if len(texto) <= limite:
        return texto
    return texto[:limite].rsplit(" ", 1)[0].rstrip(",;:.") + "…"


def primer_parrafo(texto, limite=170):
    """Primer párrafo de texto corrido (sin imágenes, listas, tablas ni código)."""
    for bloque in re.split(r"\n\s*\n", texto):
        b = bloque.strip()
        if not b or b[0] in "#!|>-*`<+" or re.match(r"\d+[.)] ", b):
            continue
        b = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", b)
        b = re.sub(r"\s+", " ", re.sub(r"[`*_]", "", b)).strip()
        return acortar(b, limite)
    return ""


def fecha_larga(iso):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", iso)
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else ""


guias = []
GUIAS = RAIZ / "guias"
for d in sorted(GUIAS.glob("*/README.md")) if GUIAS.exists() else []:
    texto = d.read_text(encoding="utf-8")
    slug = d.parent.name
    m = re.match(r"# (.*)\n", texto)
    titulo = m.group(1).strip() if m else slug
    et = re.search(r"<!--\s*etiquetas:\s*(.*?)\s*-->", texto)
    etiquetas = [t.strip() for t in et.group(1).split(",") if t.strip()] if et else []
    fe = re.search(r"<!--\s*fecha:\s*(\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?)\s*-->", texto)
    limpio = quitar_comentarios(texto)
    cuerpo = convertir(re.sub(r"^# .*\n", "", limpio, count=1))
    secciones = [(t["id"], t["name"]) for t in md.toc_tokens]
    ob = re.search(r"## Objetivo\n(.+?)(?:\n\n|\n#|\Z)", limpio, flags=re.S)
    desc = re.sub(r"[`*_]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", ob.group(1))).replace("\n", " ").strip() if ob else primer_parrafo(limpio)
    guias.append(dict(carpeta=slug, titulo=titulo, etiquetas=etiquetas, cuerpo=cuerpo, secciones=secciones,
                      fecha=fe.group(1) if fe else "", desc=acortar(desc)))
guias.sort(key=lambda g: (g["fecha"], g["carpeta"]), reverse=True)   # de más nueva a más antigua

fecha = datetime.date.today().strftime("%d-%m-%Y")

# --- Asignaturas de primero --------------------------------------------------
# Cada guía de guias/ puede llevar bajo el título:  <!-- asignatura: PAR -->
# Sin esa línea es de ISO. Solo salen las asignaturas que ya tienen alguna página.
PRIMERO = {
    "ISO": "Implantación de Sistemas Operativos", "PAR": "Planificación y Administración de Redes",
    "GBD": "Gestión de Bases de Datos", "FH": "Fundamentos de Hardware", "LM": "Lenguajes de Marcas",
}
for g in guias:
    t = re.search(r"<!--\s*asignatura:\s*(\w+)\s*-->", (GUIAS / g["carpeta"] / "README.md").read_text(encoding="utf-8"))
    g["asig"] = t.group(1).upper() if t else "ISO"
    if g["asig"] not in PRIMERO:
        sys.exit(f'{g["carpeta"]}: asignatura «{g["asig"]}» desconocida; añádela a PRIMERO en build.py')
primero = {a: [g for g in guias if g["asig"] == a] for a in PRIMERO if any(g["asig"] == a for g in guias)}

# --- Temas (colores de cable de la portada) ---------------------------------
# Cada práctica los declara bajo el título:  <!-- temas: ssh, redes -->
# El primero es el principal: de ese color es su cable en el panel.
TEMAS = {
    "ssh": "SSH y acceso", "redes": "Redes", "seguridad": "Seguridad", "docker": "Docker",
    "nube": "Nube", "bd": "Bases de datos", "web": "Web y proxy", "auto": "Automatización",
}
for p in practicas:
    t = re.search(r"<!--\s*temas:\s*(.*?)\s*-->", (RAIZ / p["carpeta"] / "README.md").read_text(encoding="utf-8"))
    p["temas"] = [x.strip() for x in t.group(1).split(",") if x.strip() in TEMAS] if t else []
    if not p["temas"]:
        print(f'AVISO: {p["carpeta"]} no tiene temas; añade <!-- temas: ... -->', file=sys.stderr)
        p["temas"] = ["auto"]


# --- Preguntas: de la tabla o lista del README a desplegables ----------------
def sacar_preguntas(cuerpo):
    """Devuelve (cuerpo con las preguntas como desplegables, [(pregunta, respuesta)])."""
    m = re.search(r'(<h2 id="[^"]*">Preguntas que pueden salir</h2>)(.*?)(?=<h2|\Z)', cuerpo, flags=re.S)
    if not m:
        return cuerpo, []
    sec = m.group(2)
    pares = re.findall(r"<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>", sec, flags=re.S)
    if not pares:
        pares = re.findall(r"<(?:li|p)>\s*(?:<p>)?<strong>(.*?)</strong>\s*(.*?)</(?:li|p)>", sec, flags=re.S)
    if not pares:
        return cuerpo, []
    pares = [(q.strip(), r.strip()) for q, r in pares]
    h = "".join(f"<details class=\"pregunta\"><summary>{q}</summary><div>{r}</div></details>" for q, r in pares)
    return cuerpo[:m.start(2)] + h + cuerpo[m.end(2):], pares


for grupo in (practicas, proyecto, extras, guias):
    for p in grupo:
        p["cuerpo"], p["preguntas"] = sacar_preguntas(p["cuerpo"])


def figuras(cuerpo, carpeta, origen):
    """Capturas: img/x.png -> img/CARPETA/x.png, con su tamaño, carga diferida, enlace a tamaño real y pie (el título)."""
    def una(m):
        at = dict(re.findall(r'(\w+)="([^"]*)"', m.group(0)))
        if not at["src"].startswith("img/"):
            return m.group(0)
        f = origen / at["src"]
        if not f.exists():
            sys.exit(f"Falta la captura {f}")
        d = f.read_bytes()[:24]
        tam = f' width="{int.from_bytes(d[16:20], "big")}" height="{int.from_bytes(d[20:24], "big")}"' if d[1:4] == b"PNG" else ""
        url = f'img/{carpeta}/{at["src"][4:]}'
        pie = f'<figcaption>{at["title"]}</figcaption>' if at.get("title") else ""
        return f'<figure><a href="{url}"><img src="{url}" alt="{at.get("alt", "")}"{tam} loading="lazy"></a>{pie}</figure>'
    return re.sub(r"<p>\s*<img [^>]*>\s*</p>", una, cuerpo)


for grupo, base in ((practicas, RAIZ), (proyecto, RAIZ), (extras, RAIZ / "extras"), (guias, GUIAS)):
    for p in grupo:
        p["origen"] = base / p["carpeta"]
        p["cuerpo"] = figuras(p["cuerpo"], p["carpeta"], p["origen"])

# --- Plantillas -------------------------------------------------------------
SITIO = "https://" + args.dominio + BASE_URL.rstrip("/")

BASE = Template("""<!DOCTYPE html>
<html lang="es" data-raiz="$raiz">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$titulo</title>
<meta name="description" content="$descripcion">
<meta property="og:title" content="$titulo">
<meta property="og:description" content="$descripcion">
<meta property="og:type" content="website">
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
<script>try{var t=localStorage.getItem("tema");if(t)document.documentElement.dataset.tema=t}catch(e){}</script>
<link rel="preload" href="assets/fuentes/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/code.css">
</head>
<body class="$clase">
<a class="saltar" href="#contenido">Ir al contenido</a>
<header class="barra">
  <button class="menu" type="button" aria-expanded="false" aria-controls="indice">Índice</button>
  $casa<a class="marca" href="index.html">Prácticas de ASIR</a>
  <nav class="secciones" aria-label="Secciones">
    <a href="segundo.html"$en_segundo>Segundo</a>
    <a href="primero.html"$en_primero>Primero</a>
    <a href="repaso.html"$en_repaso>Repaso</a>
  </nav>
  <form class="buscar" role="search" onsubmit="return false">
    <input id="buscar" type="search" placeholder="Buscar" autocomplete="off" aria-label="Buscar en toda la web" title="Atajo: tecla /">
    <div id="resultados" hidden></div>
  </form>
  <button class="tema" type="button" aria-label="Cambiar entre tema claro y oscuro" title="Tema claro u oscuro"><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="10" cy="10" r="7.2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10 2.8a7.2 7.2 0 0 1 0 14.4z" fill="currentColor"/></svg></button>
</header>
$cuerpo
<footer class="pie"><p>Daniel Castilla, ASIR. Actualizado el $fecha.</p>
<p><a href="https://danielcastilla.es">danielcastilla.es</a> <a href="$repo">Código en GitHub</a></p></footer>
<div class="velo" hidden></div>
$scripts<script src="assets/buscador.js" defer></script>
<script src="assets/app.js" defer></script>
</body>
</html>
""")

SCRIPT_MERMAID = '<script src="assets/mermaid.min.js" defer></script>'


def pagina(titulo, descripcion, cuerpo, clase="", donde=""):
    return BASE.safe_substitute(
        casa=('<a class="casa" href="/" title="Ir a danielcastilla.es"><img src="/assets/dclogo.png" width="34" height="34" alt="Daniel Castilla, inicio"></a>'
              if args.dominio == "danielcastilla.es" and BASE_URL != "/" else ""),
        titulo=esc(titulo), descripcion=esc(descripcion), repo=REPO, cuerpo=cuerpo, fecha=fecha, clase=clase,
        **{"en_" + x: ' aria-current="true"' if x == donde else "" for x in ("segundo", "primero", "repaso")},
        scripts=SCRIPT_MERMAID if 'class="mermaid"' in cuerpo else "")


def puntos(temas):
    """Un trozo de cable de color por tema, con su nombre."""
    return '<span class="temas">' + "".join(
        f'<span class="cable t-{t}">{TEMAS[t]}</span>' for t in temas) + "</span>"


def indice(actual):
    """Índice lateral de todas las páginas."""
    def lista(titulo, elementos, abierto=True):
        if not elementos:
            return ""
        li = "".join(
            f'<li><a href="{u}"{" aria-current=page" if c == actual else ""}>'
            f'{f"<b>{esc(n)}</b>" if n else ""}<span>{esc(t)}</span></a></li>' for c, u, n, t in elementos)
        dentro = any(c == actual for c, *_ in elementos)
        return f'<details{" open" if abierto or dentro else ""}><summary>{titulo}</summary><ul>{li}</ul></details>'
    return ('<nav class="indice" id="indice" aria-label="Índice de la web">'
            + lista("2º: S&amp;S&amp;S", [(p["carpeta"], p["carpeta"] + ".html", p["codigo"], p["titulo"]) for p in practicas])
            + lista("2º: material de apoyo", [(e["carpeta"], e["carpeta"] + ".html", "", e["titulo"]) for e in extras])
            + lista("2º: proyecto intermodular", [(p["carpeta"], p["carpeta"] + ".html", p["codigo"], p["titulo"]) for p in proyecto])
            + "".join(lista(f"1º: {PRIMERO[a]}", [(g["carpeta"], f'guia-{g["carpeta"]}.html', "", g["titulo"]) for g in gs], False)
                      for a, gs in primero.items())
            + "</nav>")


def en_esta_pagina(p):
    if len(p["secciones"]) < 3:
        return ""
    li = "".join(f'<li><a href="#{i}">{esc(html.unescape(n))}</a></li>' for i, n in p["secciones"])
    return f'<nav class="toc" aria-label="En esta página"><details open><summary>En esta página</summary><ul>{li}</ul></details></nav>'


def pasar(ant, sig):
    """Enlaces a la página anterior y la siguiente: cada uno es (dirección, texto) o None."""
    a = f'<a rel="prev" href="{ant[0]}"><small>Anterior</small>{esc(ant[1])}</a>' if ant else "<span></span>"
    s = f'<a rel="next" href="{sig[0]}"><small>Siguiente</small>{esc(sig[1])}</a>' if sig else ""
    return f'<nav class="pasar" aria-label="Otras páginas">{a}{s}</nav>'


def pagina_contenido(p, codigo, subtitulo, extra, fuente, ant=None, sig=None, migas=()):
    minutos = max(1, round(len(re.sub(r"<[^>]+>", " ", p["cuerpo"]).split()) / 200))
    cab = '<nav class="migas" aria-label="Estás en">' + " / ".join(f'<a href="{u}">{t}</a>' for u, t in migas) + "</nav>"
    cab += f'<span class="puerto-n">{codigo}</span>' if codigo else ""
    aviso = '<p class="en-curso">En curso: el resumen se completará cuando la práctica esté cerrada.</p>' if p.get("pendiente") else ""
    etq = ", ".join(esc(t) for t in p["etiquetas"])
    cuerpo = (
        f'<div class="marco">{indice(p["carpeta"])}<main id="contenido">'
        f'<header class="cabecera">{cab}<h1>{esc(p["titulo"])}</h1>{subtitulo}'
        f'<dl><div><dt>Lectura</dt><dd>{minutos} min</dd></div><div><dt>Herramientas</dt><dd>{etq}</dd></div>{extra}</dl>'
        f'<button class="imprimir" type="button" onclick="window.print()">Imprimir o guardar en PDF</button></header>'
        f'{aviso}<article>{p["cuerpo"]}</article>'
        f'<p class="fuente">El texto de esta página está en <a href="{REPO}/tree/main/{fuente}">GitHub</a>.</p>'
        f'{pasar(ant, sig)}</main>{en_esta_pagina(p)}</div>')
    return cuerpo


def vecinos(lista, i, prefijo="", codigo=True):
    def uno(x):
        return (f'{prefijo}{x["carpeta"]}.html', (f'{x["codigo"]}. ' if codigo else "") + x["titulo"])
    return (uno(lista[i - 1]) if i > 0 else None, uno(lista[i + 1]) if i < len(lista) - 1 else None)


def pagina_practica(i, p):
    ant, sig = vecinos(practicas, i)
    return pagina(f'{p["codigo"]}. {p["titulo"]} | Prácticas de ASIR', (p["objetivo"] or p["desc"])[:200],
                  pagina_contenido(p, p["codigo"], puntos(p["temas"]), "", p["carpeta"], ant, sig,
                                   (("segundo.html", "Segundo curso"), ("segundo.html#practicas", "S&amp;S&amp;S"))), "lectura", "segundo")


def pagina_proyecto(i, p):
    ant, sig = vecinos(proyecto, i)
    extra = (f'<div><dt>Documentación completa</dt><dd><a href="{p["repo_propio"]}">Repositorio del proyecto</a></dd></div>'
             if p["repo_propio"] else "")
    return pagina(f'{p["codigo"]}. {p["titulo"]} | Prácticas de ASIR', (p["objetivo"] or p["desc"])[:200],
                  pagina_contenido(p, p["codigo"], "", extra, p["carpeta"], ant, sig,
                                   (("segundo.html", "Segundo curso"), ("segundo.html#proyecto", "Proyecto intermodular"))), "lectura", "segundo")


def pagina_extra(e):
    return pagina(f'{e["titulo"]} | Prácticas de ASIR', e["objetivo"][:200],
                  pagina_contenido(e, "", "", "", f'extras/{e["carpeta"]}',
                                   migas=(("segundo.html", "Segundo curso"), ("segundo.html#apoyo", "Material de apoyo"))), "lectura", "segundo")


def pagina_guia(i, g):
    suyas = primero[g["asig"]]
    ant, sig = vecinos(suyas, suyas.index(g), "guia-", False)
    extra = f'<div><dt>Fecha</dt><dd>{fecha_larga(g["fecha"])}</dd></div>' if g["fecha"] else ""
    return pagina(f'{g["titulo"]} | Prácticas de ASIR', g["desc"],
                  pagina_contenido(g, "", "", extra, f'guias/{g["carpeta"]}', ant, sig,
                                   (("primero.html", "Primer curso"), (f'primero.html#{g["asig"].lower()}', PRIMERO[g["asig"]]))), "lectura", "primero")


# --- Portada ----------------------------------------------------------------
def botones_temas():
    usados = [t for t in TEMAS if any(t in p["temas"] for p in practicas)]
    return "".join(
        f'<li><button type="button" class="toma t-{t}" data-tema="{t}" aria-pressed="false">{TEMAS[t]}'
        f' <span>{sum(t in p["temas"] for p in practicas)}</span></button></li>' for t in usados)


def panel():
    """Panel de parcheo: un puerto por práctica y una toma por tema. Los cables los dibuja app.js."""
    puertos = "".join(
        f'<li><a class="puerto t-{p["temas"][0]}" href="{p["carpeta"]}.html" data-temas="{" ".join(p["temas"])}" '
        f'data-titulo="{esc(p["codigo"] + ". " + p["titulo"])}" aria-label="{esc(p["codigo"] + ". " + p["titulo"])}">'
        f'<i class="led"></i><b>{p["codigo"][1:]}</b><svg viewBox="0 0 48 40" aria-hidden="true"><path class="hueco" d="M4 4h40v24h-8v5h-6v4H18v-4h-6v-5H4z"/>'
        f'<path class="pines" d="M11 5v7M15 5v7M19 5v7M23 5v7M27 5v7M31 5v7M35 5v7M39 5v7"/>'
        f'<path class="clavija" d="M10 12h28v28H10z"/></svg></a></li>' for p in practicas)
    tomas = botones_temas()
    return (f'<div class="panel" id="panel"><svg class="cables" aria-hidden="true"></svg>'
            f'<p class="rotulo" aria-live="polite" data-defecto="Cada puerto es una práctica de segundo. Elige un tema para ver cuáles lo usan.">'
            f'Cada puerto es una práctica de segundo. Elige un tema para ver cuáles lo usan.</p>'
            f'<ol class="puertos">{puertos}</ol><ul class="tomas" aria-label="Filtrar por tema">{tomas}</ul></div>')


def filas_practicas():
    return "".join(
        f'<li data-temas="{" ".join(p["temas"])}"><a href="{p["carpeta"]}.html"><b>{p["codigo"]}</b>'
        f'<div><h3>{esc(p["titulo"])}</h3><p>{esc(re.sub(r"[_*`]", "", p["desc"]))}{" (en curso)" if p["pendiente"] else ""}</p></div>'
        f'{puntos(p["temas"])}</a></li>' for p in practicas)


def seccion(ident, titulo, intro, elementos):
    li = "".join(f'<li><a href="{u}"><h3>{esc(t)}</h3><p>{esc(d)}</p></a>{x}</li>' for u, t, d, x in elementos)
    return (f'<section class="bloque" id="{ident}"><div><h2>{titulo}</h2>{f"<p>{intro}</p>" if intro else ""}</div>'
            f'<ul class="enlaces">{li}</ul></section>') if elementos else ""


def pagina_segundo():
    filas_ap = dict((c, d) for c, d in re.findall(r"(?m)^\| \[.+?\]\(extras/([a-z0-9-]+)/README\.md\) \| (.+?) \|\s*$", principal))
    numeracion = convertir(re.sub(r"^## .*\n", "", otras.get(clave("Sobre la numeración"), "")))
    cuerpo = (
        f'{indice("")}<main id="contenido"><section class="entrada"><h1>Segundo curso</h1>'
        f'<p>Las prácticas de servicios en red, seguridad y bases de datos (S&amp;S&amp;S, que se dan como una sola asignatura) '
        f'y el proyecto intermodular.</p></section>'
        f'<section id="practicas" class="practicas"><div class="titulo-lista"><h2>S&amp;S&amp;S</h2>'
        f'<p class="cuenta" aria-live="polite">{len(practicas)} prácticas</p></div>'
        f'<ul class="tomas filtro" aria-label="Filtrar por tema">{botones_temas()}</ul>'
        f'<ol class="filas">{filas_practicas()}</ol></section>'
        + seccion("apoyo", "Material de apoyo", "Lo que se repite en varias prácticas o las completa.",
                  [(e["carpeta"] + ".html", e["titulo"], filas_ap.get(e["carpeta"], e["objetivo"]), "") for e in extras])
        + seccion("proyecto", "Proyecto intermodular", "El resumen de cada parte. La documentación que se entrega va en su propio repositorio.",
                  [(p["carpeta"] + ".html", f'{p["codigo"]}. {p["titulo"]}', p["desc"] or p["objetivo"], "") for p in proyecto])
        + f'<section class="bloque" id="numeracion"><div><h2>Numeración</h2></div><div>{numeracion}</div></section></main>')
    return pagina("Segundo curso | Prácticas de ASIR", "Prácticas de 2º de ASIR: servicios en red, seguridad, bases de datos y proyecto intermodular.",
                  cuerpo, "portada", "segundo")


def pagina_primero():
    cuerpo = (
        f'{indice("")}<main id="contenido"><section class="entrada"><h1>Primer curso</h1>'
        f'<p>Instalaciones y configuraciones de primero, asignatura por asignatura.</p></section>'
        + "".join(seccion(a.lower(), PRIMERO[a], f"{len(gs)} guías" if len(gs) > 1 else "1 guía",
                          [(f'guia-{g["carpeta"]}.html', g["titulo"], g["desc"], "") for g in gs]) for a, gs in primero.items())
        + '</main>')
    return pagina("Primer curso | Prácticas de ASIR", "Guías de 1º de ASIR: " + ", ".join(PRIMERO[a] for a in primero) + ".",
                  cuerpo, "portada", "primero")


def portada():
    """Presentación: qué es esto, el panel, los dos cursos y una pregunta de muestra."""
    n_preg = sum(len(p["preguntas"]) for g in (practicas, proyecto, extras, guias) for p in g)
    enlaces = convertir(re.sub(r"^## .*\n", "", otras.get(clave("Enlaces importantes"), "")))
    enlaces = re.sub(r"<td>(https://[^<]+)</td>", r'<td><a href="\1">\1</a></td>', enlaces)

    def cuantos(n, uno, varios):
        return f"{n} {uno if n == 1 else varios}"

    def curso(url, titulo, texto, partes):
        li = "".join(f'<li><a href="{u}"><span>{esc(t)}</span><span class="n">{c}</span></a></li>' for u, t, c in partes)
        return f'<section class="curso"><h2><a href="{url}">{titulo}</a></h2><p>{texto}</p><ul>{li}</ul><a class="boton" href="{url}">Ver {titulo.lower()}</a></section>'

    segundo = [("segundo.html#practicas", "Servicios en red, seguridad y bases de datos", cuantos(len(practicas), "práctica", "prácticas"))]
    if proyecto:
        segundo.append(("segundo.html#proyecto", "Proyecto intermodular", cuantos(len(proyecto), "parte", "partes")))
    if extras:
        segundo.append(("segundo.html#apoyo", "Material de apoyo", cuantos(len(extras), "página", "páginas")))
    muestra = "".join(
        f'<li{" hidden" if i else ""}><details class="pregunta"><summary>{p["preguntas"][0][0]}</summary><div>{p["preguntas"][0][1]}'
        f'<p class="de"><a href="{p["carpeta"]}.html">{esc(p["codigo"] + ". " + p["titulo"])}</a></p></div></details></li>'
        for i, p in enumerate([p for p in practicas if p["preguntas"]]))
    cuerpo = (
        f'{indice("")}<main id="contenido"><section class="entrada"><h1>Prácticas de ASIR</h1>'
        f'<p>Soy Daniel Castilla y aquí guardo lo que voy montando en el ciclo de Administración de Sistemas Informáticos en Red: '
        f'cómo funciona cada cosa, con qué comandos se hace, qué falló y cómo lo arreglé.</p>{panel()}</section>'
        f'<div class="cursos">'
        + curso("segundo.html", "Segundo curso", "Servidores de verdad: SSH, redes, Docker, bases de datos, nube y seguridad.", segundo)
        + curso("primero.html", "Primer curso", "La base: máquinas virtuales, discos, copias e instalación de sistemas.",
                [(f"primero.html#{a.lower()}", PRIMERO[a], cuantos(len(gs), "guía", "guías")) for a, gs in primero.items()])
        + f'</div><section class="bloque" id="repaso"><div><h2>¿Te la sabes?</h2><p>Una de las {n_preg} preguntas del repaso.</p></div>'
          f'<div><ul class="muestra">{muestra}</ul><div class="mandos"><button class="boton sec" type="button" id="otra">Otra pregunta</button>'
          f'<a class="boton" href="repaso.html">Empezar a repasar</a></div></div></section>'
          f'<section class="bloque" id="sobre"><div><h2>Sobre esta web</h2><div class="qr">{qr.svg(SITIO, modulo=6, borde=2)}</div>'
          f'<p>Escanéalo para abrir la web en el móvil.</p></div><div>'
          f'<p>Aquí no hay direcciones IP reales, contraseñas, claves ni datos personales. Donde hace falta una dirección se usan valores '
          f'genéricos, como <code>IP_DEL_SERVIDOR</code> o <code>192.168.X.X</code>.</p>{enlaces}</div></section></main>')
    return pagina("Prácticas de ASIR", "Prácticas de ASIR de Daniel Castilla, de primero y segundo: cómo funciona cada cosa, "
                  "comandos, problemas y soluciones.", cuerpo, "portada")


# --- Repaso -----------------------------------------------------------------
def pagina_repaso():
    ops, preg = [], []
    for grupo, prefijo in ((practicas, ""), (proyecto, ""), (extras, ""), (guias, "guia-")):
        for p in grupo:
            if not p["preguntas"]:
                continue
            nombre = (f'{p["codigo"]}. ' if "codigo" in p else "") + p["titulo"]
            ops.append((p["carpeta"], nombre, len(p["preguntas"]), "2º: S&amp;S&amp;S" if grupo is practicas else
                        "2º: proyecto intermodular" if grupo is proyecto else "2º: material de apoyo" if grupo is extras else "1º: " + PRIMERO[p["asig"]]))
            for q, r in p["preguntas"]:
                preg.append(f'<li data-de="{p["carpeta"]}"><details class="pregunta"><summary>{q}</summary><div>{r}'
                            f'<p class="de"><a href="{prefijo}{p["carpeta"]}.html">{esc(nombre)}</a></p></div></details></li>')
    grupos = ""
    for g in dict.fromkeys(o[3] for o in ops):
        grupos += f'<optgroup label="{g}">' + "".join(f'<option value="{c}">{esc(n)} ({k})</option>' for c, n, k, x in ops if x == g) + "</optgroup>"
    cuerpo = (
        f'{indice("")}<main id="contenido" class="repaso"><h1>Repaso</h1>'
        f'<p>Piensa la respuesta y pulsa la pregunta para comprobarla.</p>'
        f'<div class="mandos"><label>De <select id="de"><option value="">Todas las páginas ({len(preg)})</option>{grupos}</select></label>'
        f'<button class="boton" type="button" id="diez">Diez al azar</button>'
        f'<button class="boton sec" type="button" id="todas">Ver todas</button></div>'
        f'<p class="cuenta" aria-live="polite">{len(preg)} preguntas</p><ol class="preguntas">{"".join(preg)}</ol></main>')
    return pagina("Repaso | Prácticas de ASIR", "Preguntas que pueden salir en los exámenes de ASIR, con su respuesta.", cuerpo, "", "repaso")


def pagina_404():
    return pagina("Página no encontrada", "Página no encontrada",
                  '<main id="contenido" class="repaso"><h1>Esta página no existe</h1><p>Puede que haya cambiado de sitio. '
                  'Búscala arriba o empieza desde la portada.</p><a class="boton" href="index.html">Ir a la portada</a></main>')


# --- Índice del buscador ------------------------------------------------------
class _Troceador(HTMLParser):
    """Parte una página en secciones (cada h1/h2/h3 con id) y saca su texto plano."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = ""; self.secs = []; self.act = None
        self.en_main = 0; self.saltar = 0; self.cab = None; self.cab_txt = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main": self.en_main += 1
        if not self.en_main: return
        if tag in ("script", "style") or (tag == "pre" and "mermaid" in a.get("class", "")): self.saltar += 1
        if tag in ("h1", "h2", "h3"):
            self.cab = tag; self.cab_txt = []
            self.act = {"id": a.get("id", ""), "s": "", "x": []} if tag != "h1" else self.act
    def handle_endtag(self, tag):
        if tag == "main" and self.en_main: self.en_main -= 1
        if tag in ("script", "style") or tag == "pre" and self.saltar: self.saltar = max(0, self.saltar - 1)
        if tag == self.cab:
            t = " ".join("".join(self.cab_txt).split())
            if tag == "h1" and not self.h1: self.h1 = t
            elif tag != "h1" and self.act is not None:
                self.act["s"] = t; self.secs.append(self.act)
            self.cab = None
    def handle_data(self, d):
        if not self.en_main or self.saltar: return
        if self.cab: self.cab_txt.append(d)
        if self.act is not None and self.cab is None: self.act["x"].append(d)


def construir_indice():
    entradas = []
    for f in sorted(SALIDA.rglob("*.html")):
        if f.name in ("404.html", "index.html", "repaso.html"): continue
        t = _Troceador(); t.feed(f.read_text(encoding="utf-8"))
        if not t.h1: continue
        for sec in t.secs:
            texto = " ".join(" ".join(sec["x"]).split())
            if not texto and not sec["s"]: continue
            entradas.append({"u": f.relative_to(SALIDA).as_posix() + ("#" + sec["id"] if sec["id"] else ""), "p": t.h1,
                             "s": sec["s"], "x": texto})
    # Va como script y no como JSON para que funcione también abriendo la web desde el disco
    (SALIDA / "assets" / "buscador.js").write_text("window.INDICE=" + json.dumps(entradas, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8")
    return len(entradas)


# --- Escritura --------------------------------------------------------------
if SALIDA.exists():
    shutil.rmtree(SALIDA)
(SALIDA / "assets").mkdir(parents=True)
for f in (WEB / "assets").iterdir():
    if f.is_dir():
        shutil.copytree(f, SALIDA / "assets" / f.name)
    else:
        shutil.copy(f, SALIDA / "assets" / f.name)
claro = HtmlFormatter(style="default").get_style_defs(".codehilite")
oscuro = HtmlFormatter(style="github-dark").get_style_defs(".codehilite")
def bajo(css, prefijo):
    return "\n".join(prefijo + " " + l for l in css.splitlines() if l.startswith(".codehilite"))
(SALIDA / "assets" / "code.css").write_text(
    bajo(claro, ":root") + "\n@media screen {\n" + bajo(oscuro, ':root[data-tema="oscuro"]') +
    "\n@media (prefers-color-scheme: dark) {\n" + bajo(oscuro, ':root:not([data-tema="claro"])') + "\n}}\n", encoding="utf-8")

# --- Dónde va cada página -----------------------------------------------------
# Por dentro las páginas se nombran en plano (p01.html, guia-SLUG.html); al escribirlas se
# reparten en carpetas por curso y asignatura, y aquí se arreglan todos los enlaces.
CARPETA, RUTA = {}, {"segundo.html": "segundo/index.html", "primero.html": "primero/index.html"}
for grupo, sitio, prefijo in ((practicas, "segundo/sss", ""), (proyecto, "segundo/pi", ""), (extras, "segundo/apoyo", "")):
    for p in grupo:
        CARPETA[p["carpeta"]] = sitio
        RUTA[f'{p["carpeta"]}.html'] = f'{sitio}/{p["carpeta"]}.html'
for g in guias:
    CARPETA[g["carpeta"]] = f'primero/{g["asig"].lower()}'
    RUTA[f'guia-{g["carpeta"]}.html'] = f'primero/{g["asig"].lower()}/{g["carpeta"]}.html'


def publicar(nombre, contenido):
    destino = RUTA.get(nombre, nombre)
    # La página de error se sirve desde cualquier carpeta: necesita rutas absolutas
    raiz = BASE_URL if nombre == "404.html" else "../" * destino.count("/")

    def arregla(m):
        atributo, url, ancla = m.group(1), m.group(2), m.group(3) or ""
        if url in RUTA or url in ("index.html", "repaso.html"):
            url = RUTA.get(url, url)
        elif url.startswith("img/"):
            url = f'{CARPETA[url.split("/")[1]]}/{url}'
        elif not url.startswith("assets/"):
            return m.group(0)
        return f'{atributo}="{raiz}{url}{ancla}"'

    contenido = re.sub(r'\b(href|src)="([^":#]+)(#[^"]*)?"', arregla, contenido).replace("$raiz", raiz)
    f = SALIDA / destino
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(contenido, encoding="utf-8")


publicar("index.html", portada())
for i, p in enumerate(practicas):
    publicar(f'{p["carpeta"]}.html', pagina_practica(i, p))
for i, p in enumerate(proyecto):
    publicar(f'{p["carpeta"]}.html', pagina_proyecto(i, p))
for e in extras:
    publicar(f'{e["carpeta"]}.html', pagina_extra(e))
for i, g in enumerate(guias):
    publicar(f'guia-{g["carpeta"]}.html', pagina_guia(i, g))
for p in practicas + proyecto + extras + guias:
    if (p["origen"] / "img").is_dir():
        shutil.copytree(p["origen"] / "img", SALIDA / CARPETA[p["carpeta"]] / "img" / p["carpeta"])
publicar("segundo.html", pagina_segundo())
publicar("primero.html", pagina_primero())
publicar("repaso.html", pagina_repaso())
publicar("404.html", pagina_404())
n_indice = construir_indice()
# Apache: direcciones antiguas, carpetas de asignatura y página de error
(SALIDA / ".htaccess").write_text(
    f"ErrorDocument 404 {BASE_URL}404.html\n"
    + "".join(f"Redirect 301 {BASE_URL}{v} {BASE_URL}{n}\n" for v, n in RUTA.items() if v not in ("segundo.html", "primero.html"))
    + f"RedirectMatch 302 ^{BASE_URL}segundo/(sss|pi|apoyo)/?$ {BASE_URL}segundo/\n"
    + "".join(f"RedirectMatch 302 ^{BASE_URL}primero/{a.lower()}/?$ {BASE_URL}primero/\n" for a in primero), encoding="utf-8")
print(f"Índice del buscador: {n_indice} secciones")
print(f"Generadas {len(practicas) + len(proyecto) + len(extras) + len(guias) + 5} páginas en {SALIDA}")
