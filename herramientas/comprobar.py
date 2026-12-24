"""Comprueba el sitio generado: enlaces, anclas, encabezados, metadatos y datos que no deben publicarse."""
import gzip
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROHIBIDO = {
    "IP privada": r"\b(?:10|127|192\.168|172\.(?:1[6-9]|2\d|3[01]))(?:\.\d{1,3}){2,3}\b",
    "correo": r"[\w.+-]+@[\w-]+\.\w+",
    "dominio propio": r"izumiportal|ts\.net",
    "clave": r"-----BEGIN|gh[pousr]_\w{20}|sk-\w{20}|AKIA\w{16}",
    "ruta del servidor": r"/mnt/|C:[\\/]Users",
}


class Pagina(HTMLParser):
    def __init__(self, texto):
        super().__init__()
        self.ids, self.enlaces, self.titulos, self.meta, self.fallos = [], [], [], {}, []
        self.feed(texto)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        for k in ("href", "src"):
            if k in a:
                self.enlaces.append(a[k])
        if re.fullmatch("h[1-6]", tag):
            self.titulos.append(int(tag[1]))
        if tag == "meta" and "name" in a:
            self.meta[a["name"]] = a["content"]
        if tag == "img" and "alt" not in a:
            self.fallos.append("imagen sin alt")


def main():
    paginas = {p: Pagina(p.read_text(encoding="utf8")) for p in [*RAIZ.glob("*.html"), *RAIZ.glob("*/*.html")]}
    fallos = []
    for ruta, p in paginas.items():
        n = ruta.relative_to(RAIZ).as_posix()
        fallos += [f"{n}: {f}" for f in p.fallos]
        if p.titulos.count(1) != 1 or any(b - a > 1 for a, b in zip(p.titulos, p.titulos[1:])):
            fallos.append(f"{n}: encabezados desordenados {p.titulos}")
        if len(p.ids) != len(set(p.ids)):
            fallos.append(f"{n}: id repetido")
        if n in {"404.html"} or n.endswith("/index.html"):
            pass
        elif not 50 <= len(p.meta.get("description", "")) <= 170:
            fallos.append(f"{n}: descripción de {len(p.meta.get('description', ''))} caracteres")
        for h in p.enlaces:
            if re.match("https?:|/$", h):
                continue
            destino, _, ancla = h.partition("#")
            f = (ruta.parent / destino).resolve() if destino else ruta
            if not f.is_file():
                fallos.append(f"{n}: enlace roto {h}")
            elif ancla and ancla not in paginas[f].ids:
                fallos.append(f"{n}: ancla inexistente {h}")
        if (peso := len(gzip.compress(ruta.read_bytes()))) > 14600:
            fallos.append(f"{n}: pesa {peso} bytes y no cabe en la primera tanda de 10 paquetes")
        if re.search(r'rel="stylesheet"|<script src="(?!https:)', ruta.read_text(encoding="utf8")):
            fallos.append(f"{n}: depende de un fichero que la caché puede tener viejo")
    publicos = [f for f in RAIZ.rglob("*") if f.suffix in {".html", ".json", ".css", ".js", ".md", ".xml", ".txt", ".svg", ".yml", ".sql"} and ".git" not in f.relative_to(RAIZ).parts]
    for f in publicos:
        texto = f.read_text(encoding="utf8")
        fallos += [f"{f.relative_to(RAIZ)}: {que} ({m.group()})" for que, r in PROHIBIDO.items() for m in re.finditer(r, texto)]
    print("\n".join(fallos) or f"{len(paginas)} páginas y {len(publicos)} ficheros: todo bien")
    return bool(fallos)


sys.exit(main())
