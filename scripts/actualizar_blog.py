#!/usr/bin/env python3
"""Actualiza la lista de últimos artículos del README a partir del RSS del blog."""

import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

SITIO = "https://javiervalencia.net/"
RSS = SITIO + "rss.xml"
CUANTOS = 5
INICIO = "<!-- blog:inicio -->"
FIN = "<!-- blog:fin -->"
README = Path(__file__).resolve().parent.parent / "README.md"


def escapar(texto):
    """Evita que el título se interprete como Markdown o HTML."""
    return re.sub(r"([\\`*_\[\]<>|])", r"\\\1", " ".join(texto.split()))


def leer_articulos(xml):
    articulos = []
    for item in ET.fromstring(xml).iterfind("channel/item"):
        titulo = item.findtext("title", "").strip()
        enlace = item.findtext("link", "").strip()
        fecha = item.findtext("pubDate", "").strip()
        if titulo and fecha and re.fullmatch(re.escape(SITIO) + r"[^\s()<>]+", enlace):
            articulos.append((parsedate_to_datetime(fecha), titulo, enlace))
    articulos.sort(key=lambda a: a[0], reverse=True)
    return articulos[:CUANTOS]


def actualizar(readme, articulos):
    if readme.count(INICIO) != 1 or readme.count(FIN) != 1:
        raise ValueError(f"El README debe tener una vez {INICIO} y {FIN}")
    antes, resto = readme.split(INICIO)
    _, despues = resto.split(FIN)
    lista = "\n".join(
        f"- [{escapar(titulo)}]({enlace}) · {fecha:%d/%m/%Y}"
        for fecha, titulo, enlace in articulos
    )
    return f"{antes}{INICIO}\n{lista}\n{FIN}{despues}"


def main():
    peticion = urllib.request.Request(RSS, headers={"User-Agent": "readme-blog"})
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        articulos = leer_articulos(respuesta.read())
    if not articulos:
        sys.exit("El RSS no trae artículos: dejo el README como está")
    README.write_text(
        actualizar(README.read_text(encoding="utf-8"), articulos), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
