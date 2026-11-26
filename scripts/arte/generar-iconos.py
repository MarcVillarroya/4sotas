#!/usr/bin/env python3
"""Genera el set de arte V3: retícula común, contorno automático y paleta publicada.

Cada figura se dibuja con rectángulos en una rejilla lógica; el script añade un
contorno de 1 píxel alrededor de toda silueta para que se lea sobre fondo oscuro.
Salida: SVG con shape-rendering="crispEdges" y un <title> real.
"""
from __future__ import annotations

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "public/assets/v2.1"

# Paleta publicada del sitio. No se inventan colores nuevos.
PALETA = {
    "k": "#0B1526",  # contorno
    "c": "#F6F0E4",  # crema
    "C": "#CDBFA8",  # crema sombra
    "y": "#F0D878",  # amarillo
    "Y": "#C9A94E",  # amarillo sombra
    "o": "#F0A848",  # naranja
    "t": "#2E7068",  # teal
    "T": "#60C0A8",  # teal claro
    "r": "#D86060",  # rojo
    "m": "#8C3F49",  # granate
    "b": "#A66B38",  # madera
    "B": "#6B4A2A",  # madera oscura
    "n": "#203249",  # azul
    "p": "#9078C0",  # lila
    "s": "#E8B98A",  # piel
    "S": "#C68F63",  # piel sombra
    "h": "#3A2418",  # pelo
}


class Lienzo:
    def __init__(self, ancho: int, alto: int):
        self.ancho = ancho
        self.alto = alto
        self.px: dict[tuple[int, int], str] = {}

    def rect(self, x: int, y: int, w: int, h: int, color: str) -> "Lienzo":
        for j in range(y, y + h):
            for i in range(x, x + w):
                if 0 <= i < self.ancho and 0 <= j < self.alto:
                    self.px[(i, j)] = color
        return self

    def punto(self, x: int, y: int, color: str) -> "Lienzo":
        return self.rect(x, y, 1, 1, color)

    def linea(self, x0: int, y0: int, x1: int, y1: int, color: str, grosor: int = 1) -> "Lienzo":
        """Bresenham con grosor cuadrado; suficiente para diagonales de pixel art."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x, y, grosor, grosor, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy
        return self

    def contorno(self, color: str = "k") -> "Lienzo":
        """Añade un borde de 1 px alrededor de cada zona pintada."""
        borde = set()
        for (x, y) in self.px:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    p = (x + dx, y + dy)
                    if p not in self.px and 0 <= p[0] < self.ancho and 0 <= p[1] < self.alto:
                        borde.add(p)
        for p in borde:
            self.px[p] = color
        return self

    def svg(self, titulo: str, escala: int = 4) -> str:
        rects: list[str] = []
        for y in range(self.alto):
            x = 0
            while x < self.ancho:
                c = self.px.get((x, y))
                if c is None:
                    x += 1
                    continue
                w = 1
                while x + w < self.ancho and self.px.get((x + w, y)) == c:
                    w += 1
                rects.append(f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="{PALETA[c]}"/>')
                x += w
        ancho, alto = self.ancho * escala, self.alto * escala
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" '
            f'viewBox="0 0 {self.ancho} {self.alto}" shape-rendering="crispEdges" '
            f'role="img" aria-labelledby="t"><title id="t">{titulo}</title>'
            + "".join(rects)
            + "</svg>"
        )


def guardar(ruta: pathlib.Path, svg: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(svg)


# ───────────────────────────── emblemas 20×20 ─────────────────────────────

def espadas() -> Lienzo:
    """Diagonal: a 20 px una espada vertical se confunde con una cruz."""
    l = Lienzo(20, 20)
    l.linea(5, 15, 16, 4, "c", 3)          # hoja
    l.linea(6, 15, 17, 4, "C", 1)          # filo en sombra
    l.punto(16, 3, "c").punto(17, 4, "c")  # punta
    l.linea(2, 12, 8, 18, "y", 2)          # guarda perpendicular
    l.linea(1, 14, 5, 18, "Y", 1)          # sombra de la guarda
    l.linea(4, 16, 2, 18, "b", 2)          # empuñadura
    l.rect(0, 18, 2, 2, "y")               # pomo
    return l.contorno()


def oros() -> Lienzo:
    """Moneda redonda con roseta: un cuadrado se lee como ficha, no como oro."""
    l = Lienzo(20, 20)
    for y, (x0, x1) in {2: (6, 13), 3: (4, 15), 4: (3, 16), 17: (6, 13), 16: (4, 15), 15: (3, 16)}.items():
        l.rect(x0, y, x1 - x0 + 1, 1, "y")
    l.rect(2, 5, 16, 10, "y")
    l.rect(4, 4, 3, 2, "c")     # brillo
    l.rect(3, 6, 2, 4, "c")
    l.rect(4, 14, 12, 1, "Y")
    l.rect(9, 9, 2, 2, "o")     # punto central: a 24 px una roseta parece un 8
    l.rect(4, 12, 3, 1, "Y")
    return l.contorno()


def copas() -> Lienzo:
    l = Lienzo(20, 20)
    l.rect(5, 2, 10, 1, "c")               # borde
    l.rect(3, 3, 14, 7, "y")               # cáliz
    l.rect(4, 4, 12, 1, "c")               # brillo
    l.rect(4, 9, 12, 1, "Y")
    l.linea(3, 10, 1, 4, "y", 2)           # asas
    l.linea(16, 10, 18, 4, "y", 2)
    l.rect(9, 10, 2, 5, "y")               # tallo
    l.rect(6, 15, 8, 2, "y")               # base
    l.rect(7, 17, 6, 1, "Y")
    return l.contorno()


def bastos() -> Lienzo:
    """Dos bastos cruzados con nudos: un solo tronco parece un cactus."""
    l = Lienzo(20, 20)
    l.linea(3, 17, 16, 4, "b", 2)
    l.linea(17, 17, 4, 4, "b", 2)
    l.linea(3, 17, 16, 4, "B", 1)
    for (x, y, c) in [(14, 2, "T"), (16, 4, "t"), (3, 3, "t"), (5, 5, "T"), (2, 15, "T"), (17, 15, "t")]:
        l.rect(x, y, 3, 2, c)
    l.rect(9, 9, 2, 2, "y")     # nudo central
    return l.contorno()


# ───────────────────────────── temas 16×16 ─────────────────────────────

def nomina() -> Lienzo:
    """Cheque con moneda grande: se distingue de impuestos, que lleva %."""
    l = Lienzo(16, 16)
    l.rect(2, 3, 12, 10, "c")
    l.rect(2, 3, 12, 2, "y")
    l.rect(4, 6, 5, 1, "n")
    l.rect(4, 8, 4, 1, "n")
    l.rect(4, 12, 4, 1, "C")    # firma
    for y, (x0, x1) in {7: (9, 12), 11: (9, 12), 6: (10, 11), 12: (10, 11)}.items():
        l.rect(x0, y, x1 - x0 + 1, 1, "y")
    l.rect(9, 8, 4, 4, "y")
    l.rect(10, 9, 2, 2, "Y")
    return l.contorno()


def vivienda() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(4, 7, 8, 8, "c")
    l.rect(2, 7, 12, 2, "m")
    l.rect(4, 5, 8, 2, "m")
    l.rect(5, 3, 6, 2, "r")
    l.rect(7, 11, 3, 4, "b")
    l.rect(4, 9, 2, 2, "T")
    l.rect(10, 9, 2, 2, "T")
    return l.contorno()


def ahorro() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(3, 7, 10, 6, "t")               # cuerpo
    l.rect(4, 6, 8, 1, "T")
    l.rect(12, 8, 2, 2, "T")               # hocico
    l.rect(13, 8, 1, 1, "k")               # fosa nasal
    l.rect(2, 9, 1, 2, "T")                # rabo
    l.rect(5, 13, 1, 2, "t")
    l.rect(10, 13, 1, 2, "t")
    l.rect(4, 5, 2, 1, "t")                # oreja
    l.rect(6, 7, 4, 1, "k")                # ranura
    l.rect(6, 2, 4, 1, "y")                # moneda
    l.rect(7, 1, 2, 1, "y")
    return l.contorno()


def banca() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(2, 6, 12, 2, "c")
    l.rect(3, 5, 10, 1, "c")
    l.rect(3, 8, 10, 6, "c")
    l.rect(4, 9, 2, 4, "t")                 # columnas gruesas
    l.rect(7, 9, 2, 4, "t")
    l.rect(10, 9, 2, 4, "t")
    l.rect(5, 14, 6, 1, "c")
    l.rect(4, 15, 8, 1, "C")
    return l.contorno()


def inflacion() -> Lienzo:
    """Bolsa de la compra y flecha de precios: una bolsa de dinero no dice inflación."""
    l = Lienzo(16, 16)
    l.rect(2, 7, 9, 7, "b")     # bolsa de papel
    l.rect(3, 6, 7, 1, "B")
    l.rect(4, 4, 1, 3, "B")     # asa
    l.rect(8, 4, 1, 3, "B")
    l.rect(4, 9, 2, 2, "c")     # etiqueta de precio
    l.rect(11, 3, 2, 9, "r")    # flecha
    l.rect(10, 4, 4, 2, "r")
    l.rect(9, 6, 2, 2, "r")
    l.rect(13, 6, 2, 2, "r")
    return l.contorno()


def inversion() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(2, 13, 12, 1, "c")
    l.rect(3, 9, 2, 4, "t")
    l.rect(6, 7, 2, 6, "T")
    l.rect(9, 5, 2, 8, "t")
    l.linea(3, 8, 12, 3, "y", 1)           # tendencia
    l.rect(11, 2, 3, 2, "y")               # punta
    return l.contorno()


def impuestos() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(3, 2, 10, 12, "c")
    l.rect(3, 2, 10, 2, "r")
    l.rect(8, 4, 3, 3, "k")     # % superior
    l.rect(9, 5, 1, 1, "c")
    l.rect(4, 10, 3, 3, "k")    # % inferior
    l.rect(5, 11, 1, 1, "c")
    l.linea(11, 4, 4, 13, "k", 1)
    return l.contorno()


def historia() -> Lienzo:
    """Reloj de arena: el libro abierto ya lo usa el glosario y no dice tiempo."""
    l = Lienzo(16, 16)
    l.rect(4, 2, 8, 1, "c")
    l.rect(4, 13, 8, 1, "c")
    l.rect(3, 2, 1, 12, "c")
    l.rect(12, 2, 1, 12, "c")
    for y, (x0, x1) in {4: (5, 10), 5: (6, 9), 6: (7, 8), 9: (7, 8), 10: (6, 9), 11: (5, 10)}.items():
        l.rect(x0, y, x1 - x0 + 1, 1, "y")
    l.rect(7, 7, 2, 2, "o")     # arena cayendo
    return l.contorno()




# ───────────────────────────── funcionales 16×16 ─────────────────────────────

def calculadora() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(3, 1, 10, 14, "c")
    l.rect(3, 1, 10, 2, "t")
    l.rect(5, 4, 6, 3, "n")          # pantalla
    l.rect(6, 5, 4, 1, "T")
    for y in (9, 12):
        for x in (5, 8, 11):
            l.rect(x, y, 2, 2, "T" if x != 11 else "y")
    return l.contorno()


def flecha() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(2, 7, 10, 2, "c")
    l.rect(11, 4, 2, 8, "c")
    l.rect(13, 6, 1, 4, "c")
    l.rect(14, 7, 1, 2, "c")
    return l.contorno()


def glosario() -> Lienzo:
    """Libro con una A: el libro abierto ya significa guía."""
    l = Lienzo(16, 16)
    l.rect(3, 1, 10, 14, "t")          # cubierta
    l.rect(4, 2, 8, 12, "c")           # páginas
    l.rect(5, 4, 6, 1, "n")
    # A mayúscula, 5x6
    l.rect(7, 6, 1, 6, "k")
    l.rect(9, 6, 1, 6, "k")
    l.rect(6, 11, 1, 1, "k")
    l.rect(10, 11, 1, 1, "k")
    l.rect(7, 9, 3, 1, "k")
    l.rect(5, 13, 6, 1, "C")
    return l.contorno()


def guia() -> Lienzo:
    """Portapapeles con pasos: distinto del glosario, que es un libro."""
    l = Lienzo(16, 16)
    l.rect(3, 2, 10, 13, "c")
    l.rect(5, 1, 6, 2, "b")            # pinza
    l.rect(4, 5, 2, 2, "t")            # pasos
    l.rect(7, 5, 5, 1, "n")
    l.rect(4, 8, 2, 2, "t")
    l.rect(7, 8, 5, 1, "n")
    l.rect(4, 11, 2, 2, "y")
    l.rect(7, 11, 4, 1, "n")
    return l.contorno()


def reproducir() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(2, 2, 12, 12, "t")
    l.rect(3, 3, 10, 10, "T")
    l.rect(6, 5, 2, 6, "c")
    l.rect(8, 6, 2, 4, "c")
    l.rect(10, 7, 1, 2, "c")
    return l.contorno()


def video() -> Lienzo:
    """Videocámara con objetivo triangular: un monitor no dice vídeo."""
    l = Lienzo(16, 16)
    l.rect(2, 4, 9, 8, "c")            # cuerpo
    l.rect(4, 6, 4, 4, "n")            # pantalla
    l.rect(10, 6, 1, 4, "t")
    l.rect(11, 5, 2, 1, "t")           # objetivo
    l.rect(13, 7, 1, 2, "t")
    l.rect(11, 10, 2, 1, "t")
    return l.contorno()


def youtube() -> Lienzo:
    """Rectángulo redondeado con play: el símbolo reconocible de YouTube."""
    l = Lienzo(16, 16)
    l.rect(3, 3, 10, 10, "r")
    l.rect(2, 5, 12, 6, "r")
    l.rect(4, 4, 8, 1, "r")
    l.rect(4, 11, 8, 1, "r")
    l.rect(7, 6, 1, 4, "c")            # triángulo
    l.rect(8, 7, 1, 2, "c")
    l.rect(9, 7, 1, 2, "c")
    l.rect(10, 8, 1, 1, "c")
    return l.contorno()


def seccion() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(2, 4, 12, 2, "c")
    l.rect(2, 8, 8, 2, "y")
    l.rect(2, 12, 12, 2, "c")
    return l.contorno()


def vacio() -> Lienzo:
    l = Lienzo(16, 16)
    l.rect(3, 6, 10, 8, "c")          # caja
    l.rect(2, 5, 12, 2, "C")
    l.rect(6, 3, 4, 2, "t")           # asa
    l.rect(6, 9, 4, 1, "C")
    return l.contorno()

# ───────────────────────────── personajes 32×40 ─────────────────────────────

def base(l: Lienzo) -> None:
    """Cuerpo común: sombrero de ala ancha, cara, blusa, chaleco y falda."""
    l.rect(11, 2, 10, 6, "B")       # copa del sombrero
    l.rect(12, 3, 8, 3, "b")
    l.rect(11, 6, 10, 1, "y")       # banda
    l.rect(6, 7, 20, 2, "B")        # ala
    l.rect(7, 8, 18, 1, "b")
    l.rect(12, 9, 8, 9, "s")        # cara
    l.rect(12, 9, 8, 1, "S")        # sombra bajo el ala
    l.rect(10, 10, 2, 9, "h")       # pelo
    l.rect(20, 10, 2, 9, "h")
    l.rect(11, 9, 10, 1, "h")       # flequillo
    l.rect(14, 12, 1, 2, "k")       # ojos
    l.rect(18, 12, 1, 2, "k")
    l.rect(14, 15, 3, 1, "m")       # boca
    l.rect(15, 18, 2, 2, "S")       # cuello
    l.rect(11, 20, 10, 9, "c")      # blusa
    l.rect(11, 20, 2, 9, "t")       # chaleco
    l.rect(19, 20, 2, 9, "t")
    l.rect(11, 20, 1, 9, "T")
    l.rect(15, 21, 2, 7, "C")       # botonadura
    l.rect(10, 29, 12, 1, "y")      # cinturón
    l.rect(9, 30, 14, 7, "t")       # falda
    l.rect(9, 30, 1, 7, "T")
    l.rect(9, 36, 14, 1, "Y")


def piernas(l: Lienzo, adelanta: str = "") -> None:
    l.rect(11, 37, 4, 2, "B")
    l.rect(17, 37, 4, 2, "B")
    if adelanta == "izq":
        l.rect(10, 36, 4, 3, "B")
        l.rect(9, 39, 5, 1, "k")
    elif adelanta == "der":
        l.rect(18, 36, 4, 3, "B")
        l.rect(18, 39, 5, 1, "k")
    else:
        l.rect(10, 39, 5, 1, "k")
        l.rect(17, 39, 5, 1, "k")


def sota_bienvenida() -> Lienzo:
    l = Lienzo(32, 40)
    base(l)
    piernas(l, "izq")
    l.rect(9, 23, 2, 5, "c")        # mano en la cadera
    l.rect(8, 27, 3, 2, "s")
    l.rect(22, 21, 2, 4, "c")       # brazo alzado con codo
    l.rect(23, 17, 2, 5, "c")
    l.rect(23, 14, 3, 3, "s")       # mano abierta
    l.rect(24, 6, 6, 8, "y")        # carta separada del sombrero
    l.rect(25, 7, 4, 6, "c")
    l.rect(26, 8, 2, 2, "o")
    l.rect(26, 11, 2, 1, "o")
    return l.contorno()


def sota_guia() -> Lienzo:
    l = Lienzo(32, 40)
    base(l)
    piernas(l, "der")
    l.rect(9, 23, 2, 5, "c")
    l.rect(8, 27, 3, 2, "s")
    l.linea(22, 21, 26, 17, "c", 2)  # brazo en diagonal
    l.rect(26, 14, 3, 3, "s")        # mano
    l.rect(29, 14, 2, 1, "s")        # dedo
    l.rect(26, 16, 1, 1, "S")
    return l.contorno()


def sota_lectura() -> Lienzo:
    l = Lienzo(32, 40)
    base(l)
    piernas(l)
    l.rect(8, 27, 2, 3, "c")         # brazos recogidos
    l.rect(22, 27, 2, 3, "c")
    l.rect(9, 24, 14, 8, "c")        # libro abierto
    l.rect(15, 24, 2, 8, "m")
    l.rect(10, 26, 4, 1, "n")
    l.rect(18, 26, 4, 1, "n")
    l.rect(10, 28, 4, 1, "n")
    l.rect(18, 28, 4, 1, "n")
    l.rect(9, 22, 3, 3, "s")         # manos visibles sobre el libro
    l.rect(20, 22, 3, 3, "s")
    return l.contorno()


def sota_maestra() -> Lienzo:
    l = Lienzo(32, 40)
    base(l)
    piernas(l, "izq")
    l.rect(6, 21, 5, 8, "c")         # libro bajo el brazo
    l.rect(7, 22, 3, 6, "y")
    l.rect(7, 24, 3, 1, "Y")
    l.rect(9, 21, 2, 3, "c")
    l.rect(22, 22, 2, 5, "c")        # brazo del puntero
    l.rect(23, 18, 3, 3, "s")
    l.linea(25, 19, 30, 8, "b", 2)   # puntero grueso
    l.rect(29, 7, 2, 2, "y")
    return l.contorno()



def marca_svg() -> str:
    """Logotipo: un 4 de baraja con trazos gruesos, legible a 40 px."""
    l = Lienzo(20, 22)
    l.rect(0, 0, 20, 22, "k")
    l.rect(1, 1, 18, 20, "y")
    for i in range(9):                      # diagonal de 3 px
        l.rect(4 + i, 14 - i, 3, 1, "k")
    l.rect(12, 3, 3, 17, "k")               # asta
    l.rect(2, 15, 16, 3, "k")               # travesaño
    rects = []
    for y in range(22):
        x = 0
        while x < 20:
            c = l.px.get((x, y))
            if c is None:
                x += 1
                continue
            w = 1
            while x + w < 20 and l.px.get((x + w, y)) == c:
                w += 1
            rects.append(f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="{PALETA[c]}"/>')
            x += w
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 22" width="40" height="44" '
            'shape-rendering="crispEdges" role="img" aria-label="4 Sotas"><title>4 Sotas</title>'
            + "".join(rects) + "</svg>")


def main() -> None:
    e = SALIDA / "emblems"
    for nombre, fn, titulo in [
        ("espadas", espadas, "Espadas: emblema de la baraja 4 Sotas"),
        ("oros", oros, "Oros: emblema de la baraja 4 Sotas"),
        ("copas", copas, "Copas: emblema de la baraja 4 Sotas"),
        ("bastos", bastos, "Bastos: emblema de la baraja 4 Sotas"),
    ]:
        for sufijo, escala in [("", 2), ("-24", 2), ("-32", 2), ("-40", 2)]:
            guardar(e / f"{nombre}{sufijo}.svg", fn().svg(titulo, escala))

    (RAIZ / "public/assets/mark.svg").write_text(marca_svg())

    f = SALIDA / "functional"
    for nombre, fn, titulo in [
        ("calculadora", calculadora, "Calculadora"),
        ("flecha", flecha, "Siguiente"),
        ("glosario", glosario, "Glosario"),
        ("guia", guia, "Guía"),
        ("reproducir", reproducir, "Reproducir"),
        ("video", video, "Vídeo"),
        ("youtube", youtube, "YouTube"),
        ("seccion", seccion, "Sección"),
        ("vacio", vacio, "Sin contenido"),
    ]:
        for sufijo, escala in [("", 2), ("-24", 2), ("-32", 2), ("-40", 3)]:
            guardar(f / f"{nombre}{sufijo}.svg", fn().svg(titulo, escala))

    s = SALIDA / "sota-oros"
    for nombre, fn, titulo in [
        ("sota-bienvenida", sota_bienvenida, "Sota de Oros: bienvenida"),
        ("sota-guia", sota_guia, "Sota de Oros: guía"),
        ("sota-lectura", sota_lectura, "Sota de Oros: lectura"),
        ("sota-maestra", sota_maestra, "Sota de Oros: maestra"),
    ]:
        guardar(s / f"{nombre}.svg", fn().svg(titulo, 4))

    t = SALIDA / "topics"
    for nombre, fn, titulo in [
        ("nomina", nomina, "Nómina y salario"),
        ("vivienda", vivienda, "Vivienda"),
        ("ahorro", ahorro, "Ahorro"),
        ("banca", banca, "Banca"),
        ("inflacion", inflacion, "Inflación"),
        ("inversion", inversion, "Inversión"),
        ("impuestos", impuestos, "Impuestos"),
        ("historia", historia, "Historia económica"),
    ]:
        for sufijo, escala in [("", 4), ("-24", 2), ("-32", 2), ("-40", 3)]:
            guardar(t / f"{nombre}{sufijo}.svg", fn().svg(titulo, escala))


if __name__ == "__main__":
    main()
