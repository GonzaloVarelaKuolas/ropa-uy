"""Category and style patterns, checked against real product titles from the stores.

The patterns are PostgreSQL regular expressions; \\m and \\M (start and end of a
word) become \\b here so Python can check them without a database.
"""
import re

import pytest

from web.catalog import CATEGORIES, STYLES


def matches(pattern: str, text: str) -> bool:
    return re.search(pattern.replace(r"\m", r"\b").replace(r"\M", r"\b"), text, re.IGNORECASE) is not None


@pytest.mark.parametrize("title, category", [
    ("Cortaviento Duxon Street", "camperas"),
    ("Impermeable Watertight II", "camperas"),
    ("Bomber Nylon Negra", "camperas"),
    ("Denim Duxon Relax Ancho", "pantalones"),
    ("Baggy Deepness Black", "pantalones"),
    ("Medio Cierre Street Sound Negro SW", "buzos"),
    ("Sobrecamisa Franela", "camisas"),
    ("Button Down Knitted Shirt Navy", "camisas"),
    ("Chomba Piqué Azul", "remeras"),
    ("Slip On Bahama Relaxed", "calzado"),
    ("Sneaker Urbano Blanco", "calzado"),
    ("Sombrero Bora Bora", "accesorios"),
    ("Cinto de Cuero", "accesorios"),
])
def test_real_titles_land_in_the_right_category(title, category):
    assert matches(CATEGORIES[category].pattern, title)


@pytest.mark.parametrize("title, category", [
    ("T-Shirt Oversize Negra", "camisas"),        # a t-shirt is not a shirt
    ("Remera Damasco", "accesorios"),
    ("Pack x3 Medias", "remeras"),
])
def test_no_false_matches(title, category):
    assert not matches(CATEGORIES[category].pattern, title)


@pytest.mark.parametrize("text, style", [
    ("Buzo Oversize Boxy", "urbano"),
    ("Pantalón Cargo Baggy", "urbano"),
    ("Remera Dry Fit Running", "deportivo"),
    ("Campera Omni-Heat Trekking", "outdoor"),
    ("Camisa de Lino Manga Larga", "clasico"),
    ("Chomba Piqué", "clasico"),
    ("Malla Short de Baño", "playa"),
    ("Remera Banda Rock Estampada", "estampado"),
    ("Remera Anime Jujutsu", "estampado"),
])
def test_style_keywords(text, style):
    assert matches(STYLES[style].pattern, text)
