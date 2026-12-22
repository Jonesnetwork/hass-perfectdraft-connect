"""Regression tests for catalogue resolution (also runnable without HA)."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "perfectdraft_catalogue",
    Path(__file__).parents[1] / "custom_components/perfectdraft/catalogue.py",
)
catalogue = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalogue)


class CatalogueResolutionTests(unittest.TestCase):
    def test_budweiser_fresh_install(self):
        entry = catalogue.resolve_product("31747", {})
        self.assertEqual(entry["name"], "Budweiser")
        self.assertEqual(entry["serving_temperature"], "3°C")

    def test_unknown_beer_from_live_range(self):
        product = {"bp_product_id": 99999, "name": "New Beer",
                   "image_url": "https://example.com/new.png"}
        data = {"available_beers": {"products": [product]}}
        entry = catalogue.resolve_product("99999", data)
        self.assertEqual(entry["name"], "New Beer")
        self.assertEqual(entry["image_url"], product["image_url"])

    def test_website_id_not_confused_with_app_id(self):
        data = {"available_beers": {"products": [
            {"website_product_id": "99999", "bp_product_id": "88888", "name": "Other Beer"},
        ]}}
        self.assertEqual(catalogue.resolve_product("99999", data), {})

    def test_ambiguous_live_product_not_guessed(self):
        data = {"available_beers": {"products": [
            {"bp_product_id": "99999", "name": "Beer A"},
            {"bp_product_id": "99999", "name": "Beer B"},
        ]}}
        self.assertEqual(catalogue.resolve_product("99999", data), {})

    def test_local_override_wins_and_static_fields_survive(self):
        data = {
            "catalogue": {"31747": {"name": "Old Name", "size": None}},
            "shop_cache": {"31747": {"name": "Shop Name", "image_url": "image"}},
            "local_catalogue": {"31747": {"name": "My Budweiser", "serving_temperature": "4°C"}},
        }
        entry = catalogue.resolve_product("31747", data)
        self.assertEqual(entry["name"], "My Budweiser")
        self.assertEqual(entry["serving_temperature"], "4°C")
        self.assertEqual(entry["size"], "6L")
        self.assertEqual(entry["image_url"], "image")

    def test_alias_and_keg_change(self):
        self.assertEqual(catalogue.resolve_product("43807", {})["name"], "BrewDog Lost Lager")
        self.assertEqual(catalogue.resolve_product("31747", {})["name"], "Budweiser")
        self.assertEqual(catalogue.resolve_product("99999", {}), {})
        self.assertEqual(catalogue.resolve_product(None, {}), {})

    def test_normalized_refs(self):
        for ref in (31747, "31747", "/api/kegs/31747",
                    {"@id": "/api/kegs/31747"}, {"id": 31747}):
            self.assertEqual(catalogue.product_id_from_ref(ref), "31747")
        for ref in (None, {}, [], "", True):
            self.assertIsNone(catalogue.product_id_from_ref(ref))


if __name__ == "__main__":
    unittest.main()
