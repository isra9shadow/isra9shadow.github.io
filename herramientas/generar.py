"""Genera el sitio desde contenido/*.json. Uso: python herramientas/generar.py (necesita Pillow para los rótulos)."""
import base64
import html
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
URL = "https://isra9shadow.github.io/"
PORTADA = "index.html"
CURRICULUM = "cv.html"
P_PROYECTOS = "proyectos.html"
P_INFRA = "infraestructura.html"
P_DECISIONES = "decisiones.html"
P_LABORATORIO = "laboratorio.html"
P_ENLACES = "enlaces.html"
P_404 = "404.html"
LINKEDIN, GITHUB = "https://www.linkedin.com/in/israelmp92/", "https://github.com/isra9shadow"
PROYECTOS = json.loads((RAIZ / "contenido/proyectos.json").read_text(encoding="utf8"))
DECISIONES = json.loads((RAIZ / "contenido/decisiones.json").read_text(encoding="utf8"))
CV = json.loads((RAIZ / "contenido/cv.json").read_text(encoding="utf8"))
LABORATORIO = json.loads((RAIZ / "contenido/laboratorio.json").read_text(encoding="utf8"))
POR_ID = {p["id"]: p for p in PROYECTOS}
FUENTE = ImageFont.load_default_imagefont()
REDES = [("LinkedIn", LINKEDIN, "Perfil profesional"), ("GitHub", GITHUB, "Perfil técnico"), ("Instagram", "https://www.instagram.com/isra9shadow/", "Personal"), ("X", "https://x.com/isra9shadow", "Personal"), ("Facebook", "https://www.facebook.com/israel.pulpon", "Personal")]
MENU = [(CURRICULUM, "Experiencia"), (P_PROYECTOS, "Proyectos"), (P_INFRA, "Infraestructura"), (P_DECISIONES, "Decisiones")]
SALUDO = r"""<!--
   /\_/\    Hola, tú que miras el código fuente. Me caes bien.
  ( o.o )   Esta es Mei. Está revisando tu indentación.
   > ^ <    GUIÑO
            Hay más cosas en la consola. Y un truco de los de siempre: arriba, arriba, abajo, abajo...
-->"""
GUINOS = {
    PORTADA: "Una sola descarga: estilos, dibujos y script van aquí dentro. No busques el node_modules, no hay.",
    CURRICULUM: "Si trabajas en selección y has llegado hasta aquí, la entrevista técnica la estás haciendo tú.",
    P_PROYECTOS: "Son doce proyectos. El trece era dormir y sigue «Sin empezar».",
    P_INFRA: "La IP del servidor no está aquí. Taro se ha tumbado encima.",
    P_DECISIONES: "Falta la de tabuladores o espacios. Mei ha votado las dos veces por encima del teclado.",
    P_LABORATORIO: "Ningún gato ha participado en las pruebas. En el teclado, sí.",
    P_ENLACES: "Recolector de correos: aquí no hay ninguno. Prueba en la pizzería.",
    P_404: "Gato no encontrado. Mira dentro de la caja.",
}
GUINO_CASO = "Has venido a ver cómo está hecho y has abierto el código. Así se hace."
GUINO_TRAMPA = "TODO: quitar esto antes de publicar. Usuario: taro. Contraseña: la caja de cartón de siempre."
CSS = re.sub(r"/\*.*?\*/|\n", "", (RAIZ / "estilo.css").read_text(encoding="utf8"), flags=re.S)
e = html.escape


def estilos(cuerpo):
    """Solo las reglas que usa la página, con los dibujos dentro. Así no hay hoja de estilos vieja que valga en la caché."""
    clases = {"petalo"} | {c for grupo in re.findall(r'class="([^"]+)"', cuerpo) for c in grupo.split()}

    reglas = []
    for trozo in CSS.split("}")[:-1]:
        cabeza, regla, declaraciones = trozo.rpartition("{")
        media, abre, selectores = cabeza.rpartition("{")
        quedan = [s for s in selectores.split(",") if clases.issuperset(re.findall(r"\.([a-z][\w-]*)", s))]
        if abre:
            reglas.append(media + "{")
        if not regla:  # cierra un @media: si no le queda nada dentro, fuera entero
            reglas = reglas[:-1] if reglas[-1].endswith("{") else [*reglas, "}"]
        elif quedan:
            reglas.append(f"{','.join(quedan)}{{{declaraciones}}}")
    css = "".join(reglas)
    return re.sub(r"url\((img/[^)]+)\)", lambda m: f"url(data:image/webp;base64,{base64.b64encode((RAIZ / m[1]).read_bytes()).decode()})", css)


def rotulo(texto):
    """Título en pixel art: un SVG con los píxeles y el texto real para lectores y buscadores."""
    x1, y1 = FUENTE.getbbox(texto)[2:]
    im = Image.new("L", (x1 + 1, y1 + 1))
    ImageDraw.Draw(im).text((0, 0), texto, font=FUENTE, fill=255)
    im = im.crop(im.getbbox())
    w, h = im.size
    d = ""
    for y in range(h):
        x = 0
        while x < w:
            n = 0
            while x + n < w and im.getpixel((x + n, y)) > 90:
                n += 1
            if n:
                d += f"M{x} {y}h{n}v1h-{n}z"
            x += n or 1
    return f'<svg class="rotulo" style="--w:{w};--h:{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges" aria-hidden="true"><path fill="currentColor" d="{d}"/></svg><span class="solo-voz">{e(texto)}</span>'


def lista(xs, clase="fichas"):
    return f'<ul class="{clase}">' + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"


def pagina(ruta, titulo, descripcion, cuerpo, cabecera="", datos=None, indexar=True):
    raiz = "../" * ruta.count("/")
    canonica = URL + ("" if ruta == PORTADA else ruta)
    menu = "".join(f'<li><a href="{raiz}{h}"{" aria-current=page" if h == ruta else ""}>{t}</a></li>' for h, t in MENU)
    pie = "".join(f'<li><a href="{raiz}{h}">{t}</a></li>' for h, t in MENU + [(P_LABORATORIO, "Laboratorio")])
    ld = f'<script type="application/ld+json">{json.dumps(datos, ensure_ascii=False)}</script>\n' if datos else ""
    robots = '<meta name="robots" content="noindex">\n' if not indexar else f'<link rel="canonical" href="{canonica}">\n'
    base = '<base href="/">\n' if ruta == P_404 else ""
    destino = RAIZ / ruta
    destino.parent.mkdir(exist_ok=True)
    nav = f'<nav aria-label="Principal"><a class="marca" href="{raiz}index.html"><span class="cara" aria-hidden="true"></span>Israel Molina</a><ul>{menu}</ul></nav>'
    guino = GUINO_TRAMPA if ruta.endswith("/index.html") else GUINOS.get(ruta, GUINO_CASO)
    guiones = "\n".join((RAIZ / f).read_text(encoding="utf8") for f in (["filtro.js"] if ruta == P_PROYECTOS else []) + ["sitio.js"])
    documento = f"""<!doctype html>
{SALUDO.replace("GUIÑO", guino)}
<html lang="es">
<head>
<meta charset="utf-8">
{base}<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descripcion)}">
{robots}<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descripcion)}">
<meta property="og:url" content="{canonica}">
<meta property="og:image" content="{URL}img/compartir.png">
<meta property="og:image:alt" content="Avatar de Israel Molina en pixel art delante de un lago japonés">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#1c1740">
<link rel="icon" type="image/png" href="{raiz}img/icono.png">
<style>/* Mei ha tirado al suelo las reglas que esta página no usaba. Las demás están en /estilo.css */
ESTILOS</style>
<script type="speculationrules">{{"prefetch":[{{"where":{{"and":[{{"href_matches":"/*"}},{{"not":{{"href_matches":"/*.pdf"}}}}]}},"eagerness":"moderate"}}]}}</script>
{ld}</head>
<body>
<a class="saltar" href="{raiz if ruta != P_404 else ''}{ruta if ruta != P_404 else '404.html'}#contenido">Ir al contenido</a>
{nav}
{cabecera}<main id="contenido">
{cuerpo}
</main>
<footer><div class="pie"><div><p class="firma">Israel Molina Pulpón</p><p>Desarrollador full stack con foco en backend. Castilla-La Mancha, España.</p></div>
<nav aria-label="Páginas"><p class="rotulo-pie">Páginas</p><ul>{pie}</ul></nav>
<nav aria-label="Contacto"><p class="rotulo-pie">Contacto</p><ul><li><a href="{LINKEDIN}">LinkedIn</a></li><li><a href="{GITHUB}">GitHub</a></li><li><a href="{raiz}israel-molina-cv.pdf">CV en PDF</a></li><li><a href="{raiz}enlaces.html">Todas mis redes</a></li></ul></nav></div>
<p class="visitas">Visitas medidas con Cloudflare Web Analytics, sin cookies.</p></footer>
<script>
{guiones}</script>
<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token":"6493ed456b2c41afafa61d6bca53f22e"}}'></script>
</body>
</html>
"""
    destino.write_text(documento.replace("ESTILOS", estilos(documento), 1), encoding="utf8", newline="\n")


def fila(p, raiz=""):
    enlace = raiz + p["enlace"] if "enlace" in p else ""
    if "caso" in p:
        enlace = f"{raiz}proyectos/{p['id']}.html"
    leer = f'<p><a class="ir" href="{enlace}">{e(p.get("enlace_texto", "Ver cómo está hecho"))}<span class="solo-voz">: {e(p["titulo"])}</span></a></p>' if enlace else ""
    return (f'<li data-areas="{e("|".join(p["areas"]))}"><div><h3>{e(p["titulo"])}</h3><p class="estado">{e(p["estado"])}</p></div>'
            f'<div><p>{e(p["resumen"])}</p><p class="pila">{e(", ".join(p["stack"]))}</p>{leer}</div></li>')


def capas(partes):
    return '<ol class="capas">' + "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in partes) + "</ol>"


def puesto(x, entero=True):
    """Un puesto de la experiencia. En la portada va resumido; en su página, con proyectos y tareas."""
    lugar = f'<br><span>{e(x["lugar"])}</span>' if x["lugar"] else ""
    detalle = lista(x["logros"], "puntos") if not entero and x.get("logros") else ""
    if entero:
        detalle = lista(x["puntos"], "puntos") if x.get("puntos") else ""
        detalle += '<p class="nota-proyectos">Los proyectos principales:</p>' if "proyectos" in x else ""
        detalle += "".join(f'<div class="encargo"><h4>{e(y["titulo"])}</h4><p class="pila">{e(", ".join(y["stack"]))}</p>{lista(y["puntos"], "puntos")}</div>' for y in x.get("proyectos", []))
    pila = f'<p class="pila"><span class="solo-voz">Tecnologías: </span>{e(", ".join(x["stack"]))}</p>' if x["stack"] and not (entero and "proyectos" in x) else ""
    return f'<article class="puesto"><p class="cuando"><b>{e(x["empresa"])}</b><br>{e(x["fechas"])}{lugar}</p><div><h3>{e(x["puesto"])}</h3><p>{e(x["resumen"])}</p>{detalle}{pila}</div></article>'


TECNOLOGIAS = [
    ("Backend", ["PHP 8", "Symfony", "Laravel", "Java 17", "Spring Boot", "Doctrine", "API REST", "OpenAPI", "JWT", "OAuth 2.0"]),
    ("Frontend", ["React", "TypeScript", "JavaScript", "Tailwind CSS", "Twig", "Blade", "Thymeleaf"]),
    ("Datos", ["MySQL", "MariaDB", "Modelado", "Índices y consultas", "Migraciones"]),
    ("Calidad", ["PHPUnit", "JUnit 5", "Vitest", "PHPStan", "Deptrac", "JaCoCo", "k6"]),
    ("Despliegue", ["Docker", "Linux", "Bitbucket Pipelines", "AWS", "Google Cloud"]),
    ("En proyectos propios", ["PostgreSQL", "Redis", "Jenkins", "SonarQube", "Trivy", "Dependency-Track", "Traefik", "Prometheus", "Go", "Python", "MCP"])]


def tecnologias():
    return '<dl class="tecnologias">' + "".join(f"<div><dt>{a}</dt><dd>{lista(b)}</dd></div>" for a, b in TECNOLOGIAS) + "</dl>"


def curriculum():
    estudios = "".join(f"<li><b>{e(a)}</b><br>{e(b)}</li>" for a, b in CV["formacion"])
    pagina(CURRICULUM, "Experiencia de Israel Molina Pulpón, desarrollador full stack", "Experiencia de Israel Molina con Symfony, Laravel, Spring Boot y React: empresas, proyectos, resultados medidos y formación.", f"""<h1>{rotulo("Experiencia")}</h1>
<p class="solo-papel"><b>Israel Molina Pulpón</b> Desarrollador full stack con foco en backend. linkedin.com/in/israelmp92 y {URL[8:-1]}</p>
<p class="intro">{e(CV["resumen"])}</p>
<p class="acciones"><a class="boton" href="israel-molina-cv.pdf" download>Descargar CV en PDF</a><a class="boton claro" href="{LINKEDIN}">Contactar por LinkedIn</a></p>
<section><h2>Trayectoria</h2>{"".join(puesto(x) for x in CV["experiencia"])}</section>
<section><h2>Tecnologías</h2>{tecnologias()}</section>
<section class="columnas"><div><h2>Formación</h2><ul class="puntos">{estudios}</ul></div><div><h2>Idiomas</h2><p>{e(CV["idiomas"])}</p></div></section>""")


def enlaces():
    filas = "".join(f'<li><a href="{h}" rel="me"><b>{n}</b><span>{q}</span></a></li>' for n, h, q in REDES)
    pagina(P_ENLACES, "Redes y enlaces de Israel Molina", "Enlaces a los perfiles de Israel Molina en LinkedIn, GitHub, Instagram, X y Facebook.", f"""<h1>{rotulo("Mis redes")}</h1>
<p class="intro">Para temas de trabajo, mejor por LinkedIn.</p>
<ul class="redes">{filas}</ul>""")


def trampa(puerta):
    """Puerta falsa: un sitio estático no tiene administración. No pide ni guarda datos."""
    pagina(f"{puerta}/index.html", "Acceso restringido", "No hay nada que administrar.", f"""<h1>{rotulo("Acceso denegado")}</h1>
<p class="intro">O concedido. Da igual: detrás de esta puerta no hay servidor, solo ficheros estáticos y dos gatos.</p>
<ol class="capas"><li><b>&gt; buscando base de datos</b><span>No hay.</span></li><li><b>&gt; probando admin / admin</b><span>Clásico, pero no hay dónde escribirlo.</span></li><li><b>&gt; escalando privilegios</b><span>Taro ya está en lo más alto del armario.</span></li><li><b>&gt; logro desbloqueado</b><span>«Curiosidad profesional». Si te dedicas a esto, igual tenemos de qué hablar.</span></li></ol>
<p class="acciones"><a class="boton" href="../index.html">Salir con dignidad</a><a class="boton claro" href="../infraestructura.html">Ver cómo cuido un servidor de verdad</a></p>""", indexar=False)


def inicio():
    marcador = "".join(f"<li><b>{e(a)}</b><p>{e(b)}</p><p class=\"pila\">{e(c)}</p></li>" for a, b, c in CV["marcador"])
    destacados = "".join(fila(p) for p in PROYECTOS if p.get("destacado"))
    puestos = "".join(puesto(x, False) for x in CV["experiencia"] if x.get("destacado"))
    cuerpo = f"""<section class="presentacion panel"><span class="retrato" role="img" aria-label="Israel Molina en pixel art: pelo castaño, barba pelirroja y gafas negras"></span><div>
<p class="lema">Hago aplicaciones web, sobre todo la parte de backend.</p>
<p>Trabajo con PHP (Symfony y Laravel), Java (Spring Boot), React y TypeScript. Llevo desde 2022 a jornada completa.</p>
<p>Antes estuve en soporte y sistemas. Allí vi programas que hacían todo lo que se había pedido y aun así estorbaban, así que ahora pregunto quién los va a usar antes de escribir código.</p>
<p class="acciones"><a class="boton" href="{CURRICULUM}">Ver experiencia</a><a class="boton claro" href="{LINKEDIN}">Contactar por LinkedIn</a></p></div></section>

<section><h2>Experiencia</h2>
{puestos}
<p class="mas"><a class="ir" href="{CURRICULUM}">Ver la experiencia completa, proyecto a proyecto</a></p></section>

<section><h2>Resultados</h2>
<ul class="marcador">{marcador}</ul></section>

<section><h2>Tecnologías</h2>
{tecnologias()}</section>

<section><h2>Proyectos propios</h2>
<p class="intro">Los hago fuera del trabajo. En estos tres explico cómo están construidos y qué les falta.</p>
<ul class="proyectos">{destacados}</ul>
<p class="mas"><a class="ir" href="{P_PROYECTOS}">Ver los {len(PROYECTOS)} proyectos</a></p></section>

<section><h2>Forma de trabajar</h2>
<p>Antes de empezar repaso con el cliente los casos del día a día. Prefiero entregar pronto algo que funcione y mejorarlo cuando ya se está usando. Si veo una mejora, la propongo.</p>
<p>Escribo pruebas, paso análisis estático y busco vulnerabilidades en las dependencias también cuando no hay cambios. <a href="{P_INFRA}">Así lo hago en mis proyectos</a>. Anoto las decisiones que cuesta deshacer. <a href="{P_DECISIONES}">Aquí hay {len(DECISIONES)}</a>, con lo que descarté en cada una.</p>
<p>Uso Claude Code a diario. La solución la decido yo, y reviso lo que escribe antes de integrarlo. En equipo, si un compañero se atasca, lo miramos juntos.</p></section>

<section><h2>Equipo de guardia</h2>
<div class="equipo"><figure><span class="bicho mei" role="img" aria-label="Mei, gata gris con un ojo azul y otro amarillo"></span><figcaption><b>Mei</b>Revisa el código sentándose encima.</figcaption></figure>
<figure><span class="bicho taro" role="img" aria-label="Taro, gato siamés de ojos azules"></span><figcaption><b>Taro</b>Seguridad física del servidor.</figcaption></figure></div></section>"""
    cabecera = f'<header class="portada"><div class="cielo" role="img" aria-label="Lago japonés al anochecer en pixel art, con un torii, una pagoda, un cerezo y un monte nevado"></div><div class="titulo"><h1>{rotulo("Israel Molina")}</h1><p>Desarrollador full stack con foco en backend</p></div></header>\n'
    persona = {"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {"@type": "Person", "name": "Israel Molina Pulpón", "alternateName": "isra9shadow", "jobTitle": "Desarrollador full stack",
               "url": URL, "image": URL + "img/compartir.png", "sameAs": [LINKEDIN, GITHUB], "knowsAbout": ["PHP", "Symfony", "Laravel", "Java", "Spring Boot", "React", "TypeScript", "Docker", "Integración continua"]}}
    pagina(PORTADA, "Israel Molina Pulpón, desarrollador full stack y backend", "Desarrollador full stack con foco en backend: Symfony, Laravel, Spring Boot y React. Experiencia, resultados medidos, proyectos y decisiones técnicas.", cuerpo, cabecera, persona)


def proyectos():
    areas = sorted({a for p in PROYECTOS for a in p["areas"]})
    filtros = '<button type="button" aria-pressed="true" data-area="">Todos</button>' + "".join(f'<button type="button" aria-pressed="false" data-area="{e(a)}">{e(a)}</button>' for a in areas)
    pagina(P_PROYECTOS, "Proyectos de Israel Molina", "Proyectos propios de backend, full stack, DevOps e IA, con su estado real y las decisiones que hay detrás.", f"""<h1>{rotulo("Proyectos")}</h1>
<p class="intro">El código es privado, porque son aplicaciones para otras personas o de uso personal.</p>
<div class="filtros" id="filtros" role="group" aria-label="Filtrar por área" hidden>{filtros}</div>
<p class="solo-voz" id="cuenta" role="status"></p>
<h2 class="solo-voz">Lista de proyectos</h2>
<ul class="proyectos" id="lista">{"".join(fila(p) for p in PROYECTOS)}</ul>""")
    for p in PROYECTOS:
        if "caso" not in p:
            continue
        c = p["caso"]
        estado = "".join(f"<div><h3>{t}</h3>{lista(c[k], 'puntos')}</div>" for k, t in (("hecho", "Hecho"), ("curso", "En curso"), ("pendiente", "Sin empezar")) if c[k])
        pruebas = '\n<section><h2>Pruebas</h2><p>El motor fiscal y los contratos tienen sus resultados en <a href="../laboratorio.html">el laboratorio</a>.</p></section>' if p["id"] == "tpv" else ""
        dec = "".join(f'<li><a class="ir" href="../decisiones.html#{d["id"]}">{e(d["titulo"])}</a></li>' for d in DECISIONES if d["id"] in c["decisiones"])
        pagina(f"proyectos/{p['id']}.html", f"{p['titulo']}: cómo está hecho", p["resumen"], f"""<p class="migas"><a href="../proyectos.html">Proyectos</a></p>
<h1>{rotulo(p["titulo"])}</h1>
<p class="intro">{e(p["resumen"])}</p>
<p><span class="estado">{e(p["estado"])}</span></p>{lista(p["stack"])}
<section><h2>El problema</h2><p>{e(c["problema"])}</p></section>
<section><h2>Cómo lo resolví</h2>{lista(c["solucion"], "puntos")}</section>
<section><h2>Las piezas</h2>{capas(c["partes"])}</section>
<section><h2>En qué punto está</h2><div class="columnas">{estado}</div></section>
<section><h2>Lo difícil</h2><p>{e(c["reto"])}</p></section>{pruebas}
<section><h2>Decisiones</h2><ul class="enlaces">{dec}</ul></section>""")


def decisiones():
    indice = "".join(f'<li><a href="#{d["id"]}">{e(d["titulo"])}</a></li>' for d in DECISIONES)
    fichas = ""
    for d in DECISIONES:
        p = POR_ID[d["proyecto"]]
        origen = f'<a href="proyectos/{p["id"]}.html">{e(p["titulo"])}</a>' if "caso" in p else e(p["titulo"])
        anio, mes = d["fecha"].split("-")
        alt = "".join(f"<li><b>{e(a)}.</b> {e(b)}</li>" for a, b in d["alternativas"])
        fichas += f"""<article class="decision" id="{d['id']}"><h2>{e(d['titulo'])}</h2><p class="pila">{origen}, <time datetime="{d['fecha']}">{mes}/{anio}</time></p>
<dl><dt>Problema</dt><dd>{e(d['problema'])}</dd><dt>Descarté</dt><dd><ul class="puntos">{alt}</ul></dd><dt>Decidí</dt><dd class="elegida">{e(d['decision'])}</dd><dt>Comprobación</dt><dd>{e(d['validacion'])}</dd><dt>Límite</dt><dd>{e(d['limite'])}</dd></dl></article>"""
    pagina(P_DECISIONES, "Decisiones técnicas de Israel Molina", "Siete decisiones de ingeniería explicadas: el problema, lo que descarté, lo que elegí, cómo lo comprobé y qué límite tiene.", f"""<h1>{rotulo("Decisiones")}</h1>
<p class="intro">Notas de mis proyectos sobre por qué elegí una solución y qué descarté.</p>
<nav class="indice" aria-label="Decisiones"><ol>{indice}</ol></nav>
{fichas}""")


def laboratorio():
    fichas = ""
    for x in LABORATORIO:
        anio, mes, dia = x["fecha"].split("-")
        enlace = f'<p><a class="ir" href="{x["enlace"][0]}">{e(x["enlace"][1])}</a></p>' if "enlace" in x else ""
        fichas += f"""<article class="decision"><h2>{e(x["titulo"])}</h2><div class="marcador"><div><b>{e(x["resultado"])}</b><p>{e(x["que"])}</p><p class="pila"><time datetime="{x["fecha"]}">{dia}/{mes}/{anio}</time></p></div></div>
<dl><dt>Reto</dt><dd>{e(x["reto"])}</dd><dt>Qué se prueba</dt><dd>{lista(x["pruebas"], "puntos")}</dd><dt>Límite</dt><dd>{e(x["limite"])}</dd><dt>Contexto</dt><dd>{e(x["contexto"])}{enlace}</dd></dl></article>"""
    pagina(P_LABORATORIO, "Laboratorio de pruebas de Israel Molina", "Resultados de pruebas reales con su fecha, su contexto y lo que no demuestran.", f"""<h1>{rotulo("Laboratorio")}</h1>
<p class="intro">Pruebas de mis proyectos que he vuelto a pasar antes de publicarlas, con su fecha y sus límites.</p>
{fichas}""")


def infraestructura():
    pagina(P_INFRA, "Infraestructura y servidor propio de Israel Molina", "Un servidor propio con Unraid y Docker: red, despliegue con Jenkins, control de calidad, copias comprobadas y monitorización.", f"""<h1>{rotulo("Infraestructura")}</h1>
<p class="intro">Tengo un servidor en casa con mis aplicaciones y las de mi familia. Lo instalé y lo mantengo yo.</p>
<p class="nota">Por seguridad no publico direcciones ni versiones.</p>
<section><h2>Arquitectura por capas</h2>{capas([("Entrada", "Un túnel cifrado. Lo privado pide identificarse antes de llegar a la aplicación."), ("Proxy", "Traefik reparte cada nombre a su aplicación."), ("Aplicaciones", "Un proyecto, un Docker Compose. Cada uno con su red y sus límites de memoria."), ("Datos", "MySQL, PostgreSQL y Redis compartidos, con una base de datos y un usuario por proyecto."), ("Almacenamiento", "Discos con paridad para lo grande y NVMe para lo rápido.")])}</section>
<section><h2>Del commit a producción</h2>{capas([("Subo el cambio", "Jenkins lo recoge."), ("Pruebas", "Con cobertura y resultados. Si no llegan, falla."), ("Análisis", "SonarQube, dependencias, secretos y configuración."), ("Despliegue", "Solo si todo lo anterior pasa."), ("Comprobación", "La aplicación tiene que responder antes de darla por buena.")])}
<p>Si falta un informe, no se despliega. <a href="decisiones.html#control-sin-datos">Aquí explico por qué</a>.</p></section>
<section><h2>Vulnerabilidades y actualizaciones</h2>
<p>Una aplicación que ayer era segura puede no serlo hoy sin que nadie toque su código. Por eso no espero al siguiente cambio para revisarla.</p>
<ul class="puntos"><li>En cada despliegue, Trivy analiza la imagen y sus dependencias. En la mayoría de mis aplicaciones, una vulnerabilidad alta o crítica que ya tiene arreglo impide publicar.</li><li>Cada noche se analizan otra vez las aplicaciones que ya están publicadas, y los avisos me llegan sin tener que ir a buscarlos.</li><li>Dependency-Track guarda qué componentes lleva cada aplicación. Cuando sale un fallo nuevo, sé a cuáles afecta.</li><li>Para aplazar un arreglo hay que escribir el motivo y una fecha de caducidad. Al vencer, vuelve a avisar.</li><li>CrowdSec bloquea las direcciones que se comportan como un ataque.</li></ul></section>
<section><h2>Mantenimiento</h2>
<dl class="cuidados"><dt>Copias</dt><dd>Cifradas y con restic, varias veces al día, con otra copia en un segundo equipo que solo deja añadir. Restauré bases de datos en contenedores desechables para comprobar que servían (octubre de 2026).</dd>
<dt>Monitorización</dt><dd>Prometheus, Loki y Grafana. Los fallos importantes me llegan al móvil.</dd>
<dt>Accesos</dt><dd>Secretos fuera de los repositorios y permisos mínimos por servicio.</dd>
<dt>Recursos</dt><dd>Límites por contenedor y tareas pesadas de noche.</dd>
<dt>IA local</dt><dd>Modelos con Ollama en la gráfica, por turnos con el resto de servicios que la usan.</dd></dl></section>
<section><h2>Hardware</h2>{lista(["Unraid", "6 núcleos y 12 hilos", "32 GB de RAM", "RTX 4060", "NVMe", "Discos con paridad"])}</section>
<section><h2>Para qué sirve</h2><p>Fotos y nube de la familia, domótica, biblioteca multimedia, correo archivado y mis propias aplicaciones, con su integración continua.</p></section>
<section><h2>Lo que falta</h2><p>Es un solo servidor, sin alta disponibilidad. En <a href="{GITHUB}/isra9shadow/blob/main/plataforma-devops.md">este caso técnico</a> cuento el recorrido completo de un cambio, los fallos que corregí y los límites que conozco.</p></section>""")


def main():
    inicio()
    curriculum()
    enlaces()
    proyectos()
    decisiones()
    laboratorio()
    infraestructura()
    pagina(P_404, "Página no encontrada", "Esta página no existe.", f'<h1>{rotulo("404")}</h1><p class="intro">Esta página no existe o ha cambiado de sitio.</p><p><span class="bicho taro" role="img" aria-label="Taro, gato siamés de ojos azules"></span></p><p><a class="boton" href="{PORTADA}">Volver al inicio</a></p>', indexar=False)
    for puerta in ("admin", "login", "wp-admin", "phpmyadmin"):
        trampa(puerta)
    rutas = ["", P_PROYECTOS, P_INFRA, P_DECISIONES, P_LABORATORIO, CURRICULUM, P_ENLACES] + [f"proyectos/{p['id']}.html" for p in PROYECTOS if "caso" in p]
    (RAIZ / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{URL}{r}</loc></url>\n" for r in rutas) + "</urlset>\n", encoding="utf8", newline="\n")
    (RAIZ / "robots.txt").write_text(f"# Hola, robot. Lo interesante para ti está en /llms.txt\n# En /admin/ no hay nada. De verdad. No mires.\nUser-agent: *\nDisallow: /admin/\nDisallow: /login/\nDisallow: /wp-admin/\nDisallow: /phpmyadmin/\n# La copia de seguridad tampoco la mires.\nDisallow: /backup.sql\nSitemap: {URL}sitemap.xml\n", encoding="utf8", newline="\n")


main()
