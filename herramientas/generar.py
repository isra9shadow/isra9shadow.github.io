"""Genera el sitio desde contenido/*.json. Uso: python herramientas/generar.py (necesita Pillow para los rótulos)."""
import html
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
URL = "https://isra9shadow.github.io/"
LINKEDIN, GITHUB = "https://www.linkedin.com/in/israelmp92/", "https://github.com/isra9shadow"
PROYECTOS = json.loads((RAIZ / "contenido/proyectos.json").read_text(encoding="utf8"))
DECISIONES = json.loads((RAIZ / "contenido/decisiones.json").read_text(encoding="utf8"))
CV = json.loads((RAIZ / "contenido/cv.json").read_text(encoding="utf8"))
LABORATORIO = json.loads((RAIZ / "contenido/laboratorio.json").read_text(encoding="utf8"))
POR_ID = {p["id"]: p for p in PROYECTOS}
FUENTE = ImageFont.load_default_imagefont()
MENU = [("proyectos.html", "Proyectos"), ("infraestructura.html", "Infraestructura"), ("decisiones.html", "Decisiones"), ("cv.html", "CV")]
SALUDO = r"""<!--
   /\_/\    Hola, tú que miras el código fuente. Me caes bien.
  ( o.o )   Esta es Mei. Está revisando tu indentación.
   > ^ <    Hay más cosas en la consola. Y un truco de los de siempre: arriba, arriba, abajo, abajo...
-->"""
e = html.escape


def rotulo(texto):
    """Título en pixel art: un SVG con los píxeles y el texto real para lectores y buscadores."""
    x0, y0, x1, y1 = FUENTE.getbbox(texto)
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
    canonica = URL + ("" if ruta == "index.html" else ruta)
    menu = "".join(f'<li><a href="{raiz}{h}"{" aria-current=page" if h == ruta else ""}>{t}</a></li>' for h, t in MENU)
    ld = f'<script type="application/ld+json">{json.dumps(datos, ensure_ascii=False)}</script>\n' if datos else ""
    robots = '<meta name="robots" content="noindex">\n' if not indexar else f'<link rel="canonical" href="{canonica}">\n'
    base = '<base href="/">\n' if ruta == "404.html" else ""
    destino = RAIZ / ruta
    destino.parent.mkdir(exist_ok=True)
    nav = f'<nav aria-label="Principal"><a class="marca" href="{raiz}index.html"><span class="cara" aria-hidden="true"></span>Israel Molina</a><ul>{menu}</ul></nav>'
    destino.write_text(f"""<!doctype html>
{SALUDO}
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
<link rel="stylesheet" href="{raiz}estilo.css">
{ld}</head>
<body>
<a class="saltar" href="{raiz if ruta != '404.html' else ''}{ruta if ruta != '404.html' else '404.html'}#contenido">Ir al contenido</a>
{nav}
{cabecera}<main id="contenido">
{cuerpo}
</main>
<footer><p>¿Buscas a alguien para tu equipo?</p><p><a href="{LINKEDIN}">Escríbeme por LinkedIn</a><a href="{raiz}cv.html">CV</a><a href="{GITHUB}">GitHub</a></p><p class="visitas">Cuento visitas con Cloudflare Web Analytics, sin cookies.</p></footer>
<script src="{raiz}sitio.js" defer></script>
<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token":"6493ed456b2c41afafa61d6bca53f22e"}}'></script>
</body>
</html>
""", encoding="utf8", newline="\n")


def fila(p, raiz=""):
    enlace = f"{raiz}proyectos/{p['id']}.html" if "caso" in p else raiz + p["enlace"] if "enlace" in p else ""
    leer = f'<p><a class="ir" href="{enlace}">{e(p.get("enlace_texto", "Ver cómo está hecho"))}<span class="solo-voz">: {e(p["titulo"])}</span></a></p>' if enlace else ""
    return (f'<li data-areas="{e("|".join(p["areas"]))}"><div><h3>{e(p["titulo"])}</h3><p class="estado">{e(p["estado"])}</p></div>'
            f'<div><p>{e(p["resumen"])}</p><p class="pila">{e(", ".join(p["stack"]))}</p>{leer}</div></li>')


def capas(partes):
    return '<ol class="capas">' + "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in partes) + "</ol>"


def curriculum():
    puestos = "".join(f'<article class="puesto"><h3>{e(x["puesto"])}</h3><p class="pila">{e(x["empresa"])}. {e(x["fechas"])}</p>{lista(x["puntos"], "puntos")}</article>' for x in CV["experiencia"])
    estudios = "".join(f"<li><b>{e(a)}</b><br>{e(b)}</li>" for a, b in CV["formacion"])
    pagina("cv.html", "CV de Israel Molina Pulpón, desarrollador full stack", "Currículum de Israel Molina: experiencia con Symfony, Laravel, Spring Boot y React, resultados medidos y formación.", f"""<h1>{rotulo("Currículum")}</h1>
<p class="solo-papel"><b>Israel Molina Pulpón</b> Desarrollador full stack con foco en backend. linkedin.com/in/israelmp92 y {URL[8:-1]}</p>
<p class="intro">{e(CV["resumen"])}</p>
<p class="acciones"><a class="boton" href="israel-molina-cv.pdf" download>Descargar en PDF</a><a class="boton claro" href="{LINKEDIN}">Hablar conmigo</a></p>
<section><h2>Experiencia</h2>{puestos}</section>
<section><h2>Formación</h2><ul class="puntos">{estudios}</ul></section>
<section><h2>Con qué trabajo</h2><p><b>A diario:</b> PHP, Symfony, Laravel, Java, Spring Boot, MySQL, React, TypeScript y Docker.</p><p><b>En proyectos propios:</b> PostgreSQL, Redis, Go, Python, Jenkins, SonarQube, Traefik y Prometheus.</p></section>""")


def trampa(puerta):
    """Puerta falsa: un sitio estático no tiene administración. No pide ni guarda datos."""
    pagina(f"{puerta}/index.html", "Acceso restringido", "No hay nada que administrar.", f"""<h1>{rotulo("Acceso denegado")}</h1>
<p class="intro">O concedido. Da igual: detrás de esta puerta no hay servidor, solo ficheros estáticos y dos gatos.</p>
<ol class="capas"><li><b>&gt; buscando base de datos</b><span>No hay.</span></li><li><b>&gt; probando admin / admin</b><span>Clásico, pero no hay dónde escribirlo.</span></li><li><b>&gt; escalando privilegios</b><span>Taro ya está en lo más alto del armario.</span></li><li><b>&gt; logro desbloqueado</b><span>«Curiosidad profesional». Si te dedicas a esto, igual tenemos de qué hablar.</span></li></ol>
<p class="acciones"><a class="boton" href="../index.html">Salir con dignidad</a><a class="boton claro" href="../infraestructura.html">Ver cómo cuido un servidor de verdad</a></p>""", indexar=False)


def inicio():
    marcador = "".join(f"<li><b>{e(a)}</b><p>{e(b)}</p><p class=\"pila\">{e(c)}</p></li>" for a, b, c in CV["marcador"])
    destacados = "".join(fila(p) for p in PROYECTOS if p.get("destacado"))
    bichos = "".join(f'<figure><span class="bicho {c}" role="img" aria-label="{a}"></span><figcaption><b>{n}</b>{t}</figcaption></figure>' for c, a, n, t in (
        ("mei", "Mei, gata gris con un ojo azul y otro amarillo", "Mei", "Revisa el código sentándose encima."),
        ("taro", "Taro, gato siamés de ojos azules", "Taro", "Seguridad física del servidor.")))
    cuerpo = f"""<section class="presentacion panel"><span class="retrato" role="img" aria-label="Israel Molina en pixel art: pelo castaño, barba pelirroja y gafas negras"></span><div>
<p class="lema">Diseño, construyo, despliego y mantengo aplicaciones completas.</p>
<p>Trabajo con PHP (Symfony y Laravel), Java (Spring Boot), React y TypeScript. Las aplicaciones que hago para mí las pruebo, las publico y las cuido en mi propio servidor.</p>
<p>Voy por el nivel 4: uno por año a jornada completa, desde 2022. Antes estuve en soporte y sistemas, donde aprendí que un programa puede hacer todo lo que se pidió y aun así estorbar.</p>
<p class="acciones"><a class="boton" href="proyectos.html">Ver proyectos</a><a class="boton claro" href="{LINKEDIN}">Hablar conmigo</a></p></div></section>

<section><h2>{rotulo("Misiones")}</h2>
<p class="intro">Tres proyectos propios contados por dentro: qué problema había, qué decidí y qué falta.</p>
<ul class="proyectos">{destacados}</ul>
<p><a class="ir" href="proyectos.html">Ver los {len(PROYECTOS)} proyectos</a></p></section>

<section><h2>{rotulo("Marcador")}</h2>
<p class="intro">Resultados medidos en el trabajo, no en una presentación. El resto está en <a href="cv.html">mi CV</a>, y las pruebas de mis proyectos, en <a href="laboratorio.html">el laboratorio</a>.</p>
<ul class="marcador">{marcador}</ul></section>

<section><h2>{rotulo("Inventario")}</h2>
<div class="inventario">
<div><h3>Backend</h3><p>lo que más uso</p>{lista(["PHP 8", "Symfony", "Laravel", "Java 17", "Spring Boot", "Doctrine", "API REST", "OpenAPI"])}</div>
<div><h3>Frontend</h3><p>también, y sin llorar</p>{lista(["React", "TypeScript", "Tailwind CSS", "Twig", "Blade"])}</div>
<div><h3>Datos</h3><p>PostgreSQL y Redis, en proyectos propios</p>{lista(["MySQL", "MariaDB", "PostgreSQL", "Redis"])}</div>
<div><h3>Calidad</h3><p>para dormir bien</p>{lista(["PHPUnit", "JUnit 5", "Vitest", "PHPStan", "Deptrac", "SonarQube", "k6"])}</div>
<div><h3>Operaciones</h3><p>y que no sea un viernes</p>{lista(["Docker", "Jenkins", "Bitbucket Pipelines", "Linux", "Traefik", "Prometheus"])}</div>
<div><h3>En proyectos propios</h3><p>aprendiendo con uso real</p>{lista(["Go", "Python", "MCP", "Ollama"])}</div>
</div></section>

<section><h2>{rotulo("Modo de juego")}</h2>
<ul class="reglas"><li><b>Pregunto antes de programar.</b> Quién lo va a usar y cómo trabaja.</li><li><b>Entrego pronto y mejoro después.</b> Lo perfecto que no sale no le sirve a nadie.</li><li><b>Si alguien se atasca, lo miramos juntos.</b> En cooperativo se avanza más.</li><li><b>Apunto por qué decidí algo.</b> <a href="decisiones.html">Aquí hay {len(DECISIONES)} decisiones</a>, con lo que descarté.</li></ul></section>

<section><h2>{rotulo("Cooperativo con Claude")}</h2>
<p class="intro">Uso Claude Code a diario. Escribe rápido; el criterio lo pongo yo.</p>
<ul class="reglas"><li><b>Primero el plan.</b> En lo grande, no se escribe código hasta que lo apruebo.</li><li><b>Reglas por escrito.</b> Cada proyecto tiene sus normas, y valen para los dos.</li><li><b>Reviso antes de integrar.</b> Pruebas, análisis estático y revisión del cambio.</li><li><b>Los secretos no se comparten.</b> Lo delicado necesita mi permiso.</li></ul></section>

<section><h2>{rotulo("Equipo de guardia")}</h2>
<div class="equipo">{bichos}</div></section>"""
    cabecera = f'<header class="portada"><div class="cielo" role="img" aria-label="Lago japonés al anochecer en pixel art, con un torii, una pagoda, un cerezo y un monte nevado"></div><div class="titulo"><h1>{rotulo("Israel Molina")}</h1><p>Desarrollador full stack con foco en backend</p></div></header>\n'
    persona = {"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {"@type": "Person", "name": "Israel Molina Pulpón", "alternateName": "isra9shadow", "jobTitle": "Desarrollador full stack",
               "url": URL, "image": URL + "img/compartir.png", "sameAs": [LINKEDIN, GITHUB], "knowsAbout": ["PHP", "Symfony", "Laravel", "Java", "Spring Boot", "React", "TypeScript", "Docker", "Integración continua"]}}
    pagina("index.html", "Israel Molina Pulpón, desarrollador full stack y backend", "Desarrollador full stack con foco en backend: Symfony, Laravel, Spring Boot y React. Proyectos, infraestructura y decisiones técnicas explicadas.", cuerpo, cabecera, persona)


def proyectos():
    areas = sorted({a for p in PROYECTOS for a in p["areas"]})
    filtros = '<button type="button" aria-pressed="true" data-area="">Todos</button>' + "".join(f'<button type="button" aria-pressed="false" data-area="{e(a)}">{e(a)}</button>' for a in areas)
    pagina("proyectos.html", "Proyectos de Israel Molina", "Proyectos propios de backend, full stack, DevOps e IA, con su estado real y las decisiones que hay detrás.", f"""<h1>{rotulo("Proyectos")}</h1>
<p class="intro">Son proyectos propios. El código es privado porque es para terceros o de uso personal, así que cuento qué resuelve cada uno y en qué estado está.</p>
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
    pagina("decisiones.html", "Decisiones técnicas de Israel Molina", "Siete decisiones de ingeniería explicadas: el problema, lo que descarté, lo que elegí, cómo lo comprobé y qué límite tiene.", f"""<h1>{rotulo("Decisiones")}</h1>
<p class="intro">En mis proyectos dejo escrito por qué elegí algo. Estas son algunas de esas notas, resumidas y sin datos privados.</p>
<nav class="indice" aria-label="Decisiones"><ol>{indice}</ol></nav>
{fichas}""")


def laboratorio():
    fichas = ""
    for x in LABORATORIO:
        anio, mes, dia = x["fecha"].split("-")
        enlace = f'<p><a class="ir" href="{x["enlace"][0]}">{e(x["enlace"][1])}</a></p>' if "enlace" in x else ""
        fichas += f"""<article class="decision"><h2>{e(x["titulo"])}</h2><div class="marcador"><div><b>{e(x["resultado"])}</b><p>{e(x["que"])}</p><p class="pila"><time datetime="{x["fecha"]}">{dia}/{mes}/{anio}</time></p></div></div>
<dl><dt>Reto</dt><dd>{e(x["reto"])}</dd><dt>Qué se prueba</dt><dd>{lista(x["pruebas"], "puntos")}</dd><dt>Límite</dt><dd>{e(x["limite"])}</dd><dt>Contexto</dt><dd>{e(x["contexto"])}{enlace}</dd></dl></article>"""
    pagina("laboratorio.html", "Laboratorio de pruebas de Israel Molina", "Resultados de pruebas reales con su fecha, su contexto y lo que no demuestran.", f"""<h1>{rotulo("Laboratorio")}</h1>
<p class="intro">Resultados que he vuelto a ejecutar antes de publicarlos. Cada uno dice cuándo, sobre qué y qué no demuestra.</p>
{fichas}""")


def infraestructura():
    pagina("infraestructura.html", "Infraestructura y servidor propio de Israel Molina", "Un servidor propio con Unraid y Docker: red, despliegue con Jenkins, control de calidad, copias comprobadas y monitorización.", f"""<h1>{rotulo("La base secreta")}</h1>
<p class="intro">Un servidor en casa con usuarios de verdad: mi familia, que avisa antes que cualquier monitor. Lo administro entero, desde los discos hasta el despliegue.</p>
<p class="nota">Aquí no hay direcciones, versiones ni accesos. Lo cuento por capas a propósito.</p>
<section><h2>De la calle al disco</h2>{capas([("Entrada", "Un túnel cifrado. Lo privado pide identificarse antes de llegar a la aplicación."), ("Proxy", "Traefik reparte cada nombre a su aplicación."), ("Aplicaciones", "Un proyecto, un Docker Compose. Cada uno con su red y sus límites de memoria."), ("Datos", "MySQL, PostgreSQL y Redis compartidos, con una base de datos y un usuario por proyecto."), ("Almacenamiento", "Discos con paridad para lo grande y NVMe para lo rápido.")])}</section>
<section><h2>Del commit a producción</h2>{capas([("Subo el cambio", "Jenkins lo recoge."), ("Pruebas", "Con cobertura y resultados. Si no llegan, falla."), ("Análisis", "SonarQube, dependencias, secretos y configuración."), ("Despliegue", "Solo si todo lo anterior pasa."), ("Comprobación", "La aplicación tiene que responder antes de darla por buena.")])}
<p>Lo del informe que falta tiene su historia: <a href="decisiones.html#control-sin-datos">un control sin datos también suspende</a>.</p></section>
<section><h2>Qué cuido cada día</h2>
<dl class="cuidados"><dt>Copias</dt><dd>Cifradas y con restic, varias veces al día, con otra copia en un segundo equipo que solo deja añadir. Restauré bases de datos en contenedores desechables para comprobar que servían (octubre de 2026).</dd>
<dt>Monitorización</dt><dd>Prometheus, Loki y Grafana. Lo importante avisa al móvil; lo demás espera en un panel.</dd>
<dt>Seguridad</dt><dd>Secretos fuera de los repositorios, permisos mínimos por servicio y análisis de vulnerabilidades en las imágenes propias.</dd>
<dt>Recursos</dt><dd>Límites por contenedor y tareas pesadas de noche. Seis núcleos dan para mucho si nadie acapara.</dd>
<dt>IA local</dt><dd>Modelos con Ollama en la gráfica, por turnos con el resto de servicios que la usan.</dd></dl></section>
<section><h2>El equipo</h2>{lista(["Unraid", "6 núcleos y 12 hilos", "32 GB de RAM", "RTX 4060", "NVMe", "Discos con paridad"])}</section>
<section><h2>Para qué sirve</h2><p>Fotos y nube de la familia, domótica, biblioteca multimedia, correo archivado y mis propias aplicaciones, con su integración continua.</p></section>
<section><h2>Lo que falta</h2><p>Es un solo servidor, sin alta disponibilidad. En <a href="{GITHUB}/isra9shadow/blob/main/plataforma-devops.md">este caso técnico</a> cuento el recorrido completo de un cambio, lo que aprendí por las malas y los límites que conozco.</p></section>""")


def main():
    inicio(); curriculum(); proyectos(); decisiones(); laboratorio(); infraestructura()
    pagina("404.html", "Página no encontrada", "Esta página no existe.", f'<h1>{rotulo("404")}</h1><p class="intro">Aquí no hay nada. Taro jura que no ha tocado ningún cable.</p><p><a class="boton" href="index.html">Volver al inicio</a></p>', indexar=False)
    for puerta in ("admin", "wp-admin", "phpmyadmin"):
        trampa(puerta)
    rutas = ["", "proyectos.html", "infraestructura.html", "decisiones.html", "laboratorio.html", "cv.html"] + [f"proyectos/{p['id']}.html" for p in PROYECTOS if "caso" in p]
    (RAIZ / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{URL}{r}</loc></url>\n" for r in rutas) + "</urlset>\n", encoding="utf8", newline="\n")
    (RAIZ / "robots.txt").write_text(f"# Hola, robot. Lo interesante para ti está en /llms.txt\n# En /admin/ no hay nada. De verdad. No mires.\nUser-agent: *\nDisallow: /admin/\nDisallow: /wp-admin/\nDisallow: /phpmyadmin/\nSitemap: {URL}sitemap.xml\n", encoding="utf8", newline="\n")


main()
