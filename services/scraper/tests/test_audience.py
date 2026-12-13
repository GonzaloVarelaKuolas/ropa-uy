from scraper.audience import classify
from scraper.models import StoreConfig


def store(audience, collections=()):
    return StoreConfig(
        slug="s", name="S", url="https://s.uy", platform="shopify",
        audience=audience, collections=collections,
    )


def raw(title="Remera", product_type="", tags=(), options=()):
    return {"title": title, "product_type": product_type, "tags": list(tags), "options": list(options)}


def test_men_and_unisex_stores_label_everything_as_the_store_does():
    assert classify(store("men"), raw("Buzo Oversize")) == "men"
    assert classify(store("unisex"), raw("Buzo Oversize")) == "unisex"


def test_kids_items_are_labelled_kids_even_in_a_men_store():
    assert classify(store("men"), raw("Remera Niño Logo")) == "kids"
    assert classify(store("unisex"), raw("Buzo", tags=["kids"])) == "kids"


def test_mixed_store_reads_title_type_and_tags():
    mixed = store("mixed")
    assert classify(mixed, raw("Remera Oversize", product_type="Remera de Hombre")) == "men"
    assert classify(mixed, raw("Remeron", tags=["Remeras Mujer"])) == "women"
    assert classify(mixed, raw("Campera Columbia", tags=["HOMBRE", "OMNI-HEAT"])) == "men"
    assert classify(mixed, raw("Women's Bugaboo Jacket")) == "women"
    assert classify(mixed, raw("Men's Bugaboo Jacket")) == "men"


def test_mixed_store_both_genders_or_unisex_word_is_unisex():
    mixed = store("mixed")
    assert classify(mixed, raw("Gorro", tags=["HOMBRE", "MUJER"])) == "unisex"
    assert classify(mixed, raw("Gorra Unisex")) == "unisex"


def test_mixed_store_reads_a_gender_option():
    options = [{"name": "Sexo objetivo", "values": ["Hombre"]}, {"name": "Talla", "values": ["M"]}]
    assert classify(store("mixed"), raw("Buzo Lana", options=options)) == "men"


def test_mixed_store_without_any_hint_is_unknown():
    assert classify(store("mixed"), raw("Bolso de playa")) == "unknown"


def test_mixed_store_scoped_to_collections_defaults_to_men():
    # Only the configured (men's) collections are read, so an unlabelled item is men's.
    assert classify(store("mixed", collections=("hombres",)), raw("Jean Recto")) == "men"
    assert classify(store("mixed", collections=("hombres",)), raw("Jean Recto Mujer")) == "women"


def test_words_inside_other_words_do_not_count():
    mixed = store("mixed")
    assert classify(mixed, raw("Campera Mendoza")) == "unknown"     # "men" inside a word
    assert classify(mixed, raw("Remera Damasco")) == "unknown"      # "dama" inside a word


def test_tags_as_a_comma_string():
    assert classify(store("mixed"), {"title": "Buzo", "tags": "invierno, Hombre"}) == "men"
