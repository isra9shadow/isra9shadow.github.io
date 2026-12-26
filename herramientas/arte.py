"""Dibuja el avatar y los gatos en pixel art. Uso: python herramientas/arte.py (necesita Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw

IMG = Path(__file__).resolve().parent.parent / "img"
K = "#17131f"  # contorno, el mismo en todos los dibujos


def hoja(nombre, dibujar, lado, fotogramas):
    """Guarda los fotogramas en fila; el CSS los pasa con steps()."""
    tira = Image.new("RGBA", (lado * fotogramas, lado))
    for i in range(fotogramas):
        im = Image.new("RGBA", (lado, lado))
        dibujar(ImageDraw.Draw(im), i)
        tira.paste(im, (lado * i, 0))
    tira.save(IMG / f"{nombre}.webp", lossless=True, quality=100, method=6)


def filas(d, color, tramos):
    """tramos: {y: [(x0, x1), ...]}"""
    for y, xs in tramos.items():
        for a, b in xs:
            d.line((a, y, b, y), fill=color)


def avatar(d, f):
    pelo, pelo_l, pelo_o = "#7b4126", "#ad6638", "#4f2717"
    barba, barba_l, barba_o = "#9c4f26", "#c9753a", "#6b3218"
    piel, piel_l, piel_o = "#f1c4a2", "#ffdcc0", "#d6977a"
    ropa, ropa_l, ropa_o = "#2f4a78", "#44659c", "#1f3357"
    # hombros y sudadera
    filas(d, K, {33: [(9, 30)], 34: [(6, 33)], 35: [(4, 35)], 36: [(3, 36)], 37: [(2, 37)], 38: [(2, 37)], 39: [(2, 37)]})
    filas(d, ropa, {34: [(10, 29)], 35: [(7, 32)], 36: [(5, 34)], 37: [(4, 35)], 38: [(3, 36)], 39: [(3, 36)]})
    filas(d, ropa_l, {35: [(7, 11)], 36: [(5, 9)], 37: [(4, 6)]})
    filas(d, ropa_o, {36: [(30, 34)], 37: [(29, 35)], 38: [(28, 36)], 39: [(28, 36)]})
    filas(d, piel_o, {33: [(15, 24)], 34: [(16, 23)], 35: [(17, 22)]})
    d.line((16, 36, 16, 39), fill=ropa_l)
    d.line((23, 36, 23, 39), fill=ropa_l)
    # cabeza: contorno, piel y orejas
    filas(d, K, {**{y: [(9, 30)] for y in range(9, 27)}, 27: [(10, 29)], 28: [(10, 29)], 29: [(11, 28)], 30: [(12, 27)], 31: [(13, 26)], 32: [(15, 24)]})
    filas(d, K, {y: [(7, 32)] for y in range(16, 22)})
    filas(d, piel, {y: [(10, 29)] for y in range(9, 27)})
    filas(d, piel_o, {y: [(8, 9), (30, 31)] for y in range(17, 21)})
    filas(d, piel, {y: [(8, 8)] for y in range(17, 20)})
    filas(d, piel_l, {11: [(14, 21)], 12: [(13, 22)], 13: [(13, 20)]})
    filas(d, piel_o, {y: [(28, 29)] for y in range(12, 23)})
    # pelo: lados cortos, tupé revuelto
    filas(d, K, {1: [(15, 18), (22, 25)], 2: [(12, 27)], 3: [(10, 29)], 4: [(9, 30)], 5: [(8, 31)], 6: [(8, 31)], 7: [(8, 31)], 8: [(8, 31)], 9: [(8, 31)], 10: [(8, 31)], 11: [(8, 31)]})
    filas(d, pelo, {2: [(15, 18), (22, 25)], 3: [(12, 27)], 4: [(10, 29)], 5: [(9, 30)], 6: [(9, 30)], 7: [(9, 30)], 8: [(9, 30)], 9: [(9, 30)]})
    filas(d, pelo_l, {3: [(14, 18), (22, 24)], 4: [(12, 16), (20, 23)], 5: [(11, 14), (18, 21)], 6: [(10, 12), (17, 19)], 7: [(16, 17)]})
    filas(d, pelo_o, {5: [(27, 30)], 6: [(25, 30)], 7: [(22, 24), (27, 30)], 8: [(13, 15), (19, 21), (26, 30)], 9: [(9, 13), (17, 19), (24, 30)], 10: [(9, 11), (27, 30)]})
    filas(d, piel, {9: [(14, 16), (20, 23)], 10: [(12, 26)], 11: [(11, 28)]})
    filas(d, pelo, {y: [(9, 10), (29, 30)] for y in range(10, 16)})
    filas(d, pelo_o, {y: [(29, 30)] for y in range(10, 16)})
    # cejas
    filas(d, pelo_o, {14: [(12, 17), (22, 27)]})
    # barba y bigote
    filas(d, barba, {21: [(10, 10), (29, 29)], 22: [(10, 11), (28, 29)], 23: [(10, 12), (16, 23), (27, 29)], 24: [(10, 29)], 25: [(10, 29)], 26: [(10, 29)],
                     27: [(11, 28)], 28: [(11, 28)], 29: [(12, 27)], 30: [(13, 26)], 31: [(15, 24)]})
    filas(d, barba_l, {24: [(12, 14), (17, 18), (21, 22)], 25: [(12, 13)], 27: [(13, 16)], 28: [(14, 17), (20, 21)], 29: [(15, 18)]})
    filas(d, barba_o, {24: [(27, 29)], 25: [(27, 29)], 26: [(26, 29)], 27: [(25, 28)], 28: [(25, 28)], 29: [(23, 27)], 30: [(20, 26)], 31: [(17, 24)]})
    filas(d, "#8a3b34", {26: [(17, 22)]})
    filas(d, "#e59a86", {27: [(18, 21)]})
    # nariz
    filas(d, piel_l, {y: [(19, 19)] for y in range(16, 21)})
    filas(d, piel_o, {19: [(21, 21)], 20: [(21, 21)], 21: [(18, 21)]})
    # gafas y ojos (el segundo fotograma parpadea)
    for x in (11, 21):
        d.rectangle((x, 15, x + 7, 20), outline=K)
        d.line((x, 15, x + 7, 15), fill=K)
        d.rectangle((x + 1, 16, x + 6, 19), fill=piel_l)
        if f:
            d.line((x + 2, 18, x + 5, 18), fill=pelo_o)
        else:
            d.rectangle((x + 2, 17, x + 5, 18), fill="#ffffff")
            d.rectangle((x + 3, 17, x + 4, 18), fill="#3b5a6b")
    d.line((19, 16, 20, 16), fill=K)
    d.line((8, 16, 10, 16), fill=K)
    d.line((29, 16, 31, 16), fill=K)


def gato(c):
    def dibujar(d, f):
        base, luz, sombra, mascara, oreja, ojos = c
        # cola
        filas(d, K, {17: [(26, 29)], 18: [(25, 30)], 19: [(25, 30)], 20: [(26, 30)], 21: [(26, 30)], 22: [(25, 30)], 23: [(24, 29)], 24: [(23, 28)]})
        filas(d, mascara, {18: [(26, 29)], 19: [(27, 29)], 20: [(27, 29)], 21: [(27, 29)], 22: [(26, 29)], 23: [(25, 28)]})
        # cuerpo sentado
        filas(d, K, {**{y: [(8, 23)] for y in range(18, 22)}, **{y: [(7, 24)] for y in range(22, 29)}, 29: [(6, 25)], 30: [(6, 25)], 31: [(7, 24)]})
        filas(d, base, {**{y: [(9, 22)] for y in range(18, 22)}, **{y: [(8, 23)] for y in range(22, 29)}})
        filas(d, sombra, {y: [(21, 23)] for y in range(22, 29)})
        filas(d, luz, {20: [(13, 18)], 21: [(12, 19)], 22: [(12, 19)], 23: [(13, 18)], 24: [(14, 17)]})
        filas(d, mascara, {29: [(7, 13), (18, 24)], 30: [(7, 13), (18, 24)]})
        filas(d, base, {29: [(14, 17)]})
        filas(d, K, {30: [(14, 17)]})
        for x in (10, 21):
            d.point((x, 30), fill=K)
        # orejas
        filas(d, K, {1: [(5, 6), (25, 26)], 2: [(4, 8), (23, 27)], 3: [(4, 9), (22, 27)], 4: [(4, 10), (21, 27)], 5: [(4, 27)]})
        filas(d, oreja, {2: [(5, 6), (25, 26)], 3: [(5, 7), (24, 26)], 4: [(5, 8), (23, 26)], 5: [(5, 9), (22, 26)]})
        filas(d, "#f08fa6", {3: [(6, 6), (25, 25)], 4: [(6, 7), (24, 25)], 5: [(6, 8), (23, 25)]})
        # cabeza
        filas(d, K, {**{y: [(3, 28)] for y in range(6, 16)}, 16: [(4, 27)], 17: [(5, 26)], 18: [(7, 24)]})
        filas(d, K, {5: [(9, 22)]})
        filas(d, base, {6: [(5, 26)], **{y: [(4, 27)] for y in range(7, 16)}, 16: [(5, 26)], 17: [(7, 24)]})
        filas(d, luz, {7: [(9, 14)], 8: [(8, 12)]})
        filas(d, sombra, {14: [(26, 27)], 15: [(25, 27)], 16: [(23, 26)], 17: [(20, 24)]})
        if mascara != base:
            filas(d, mascara, {7: [(13, 18)], 8: [(9, 22)], 9: [(7, 24)], **{y: [(6, 25)] for y in range(10, 14)}, 14: [(7, 24)], 15: [(9, 22)], 16: [(11, 20)]})
        else:
            filas(d, sombra, {6: [(12, 12), (15, 16), (19, 19)], 7: [(15, 16), (19, 19)], 8: [(15, 16)]})
        # ojos separados y mirando al frente
        for x, iris in ((7, ojos[0]), (20, ojos[1])):
            if f:
                d.line((x, 12, x + 4, 12), fill=K)
                continue
            d.rectangle((x, 9, x + 4, 13), fill=K)
            d.rectangle((x, 10, x + 4, 12), fill=iris)
            d.line((x + 1, 9, x + 3, 9), fill=iris)
            d.line((x + 1, 13, x + 3, 13), fill=iris)
            d.rectangle((x + 2, 9, x + 2, 13), fill=K)
            d.point((x + 1, 10), fill="#ffffff")
        # morro
        filas(d, luz, {14: [(13, 18)], 15: [(12, 19)], 16: [(13, 18)]})
        filas(d, "#f08fa6", {14: [(15, 16)]})
        filas(d, K, {15: [(15, 16)], 16: [(14, 14), (17, 17)]})
    return dibujar


hoja("avatar", avatar, 40, 2)
#              base       luz        sombra     máscara    oreja      ojos (izquierdo, derecho)
hoja("mei", gato(("#8d94a6", "#c3c9d6", "#666d80", "#8d94a6", "#8d94a6", ("#58b7f0", "#ffd23f"))), 32, 2)
hoja("taro", gato(("#f3e3c8", "#fff8ea", "#d3b48e", "#6b4636", "#6b4636", ("#5cc0ff", "#5cc0ff"))), 32, 2)

# Imagen para compartir en redes: la escena con el avatar delante
escena = Image.open(IMG / "japon-0.webp").convert("RGB").crop((40, 0, 269, 120)).resize((1202, 630), Image.NEAREST).crop((0, 0, 1200, 630))
cara = Image.open(IMG / "avatar.webp").crop((0, 0, 40, 40)).resize((480, 480), Image.NEAREST)
escena.paste(cara, (60, 150), cara)
escena.save(IMG / "compartir.png", optimize=True)
