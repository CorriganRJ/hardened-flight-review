"""Verify replay template selection without a network connection or live token."""
import unittest
from pathlib import Path

from jinja2 import Template


class ReplayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app = Path(__file__).resolve().parents[1] / "app"
        cls.assets = app / "plot_app/static/cesium/Build/Cesium"
        cls.template = Template((app / "plot_app/templates/3d.html").read_text())

    def test_no_key(self):
        page = self.template.render(cesium_api_key="", cesium_enable_bing_aerial="1")
        tiles = "Assets/Textures/NaturalEarthII"
        self.assertIn(tiles, page)
        self.assertTrue((self.assets / tiles / "tilemapresource.xml").is_file())
        self.assertTrue(any((self.assets / tiles).rglob("*.jpg")))
        self.assertIn("geocoder: false", page)
        for remote in ("IonImageryProvider", "fromWorldTerrain", "terrain.readyEvent"):
            self.assertNotIn(remote, page)

    def test_vendor_bundles_have_no_default_jwt(self):
        for name in ("Cesium.js", "index.js", "index.cjs"):
            with self.subTest(bundle=name):
                self.assertNotRegex(
                    (self.assets / name).read_bytes(),
                    rb"eyJ[\w-]+\.[\w-]+\.[\w-]+",
                )

    def test_configured(self):
        for bing in ("0", "1"):
            page = self.template.render(cesium_api_key="test", cesium_enable_bing_aerial=bing)
            self.assertIn("fromWorldTerrain", page)
            self.assertIn("sampleTerrainMostDetailed", page)
            self.assertIn("Sentinel-2", page)
            self.assertEqual("Bing Maps Aerial" in page, bing == "1")
            self.assertNotIn("NaturalEarthII", page)


if __name__ == "__main__":
    unittest.main()
