import base64
import json
import os
import tempfile
import unittest

from Arista.country_enricher import ConfigEnricher


class CountryEnrichmentTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.enricher = ConfigEnricher()
        self.enricher.location_cache_file = os.path.join(self.temp_dir.name, "locations.json")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_reference_discovery_uses_42_patterns(self):
        patterns = self.enricher._generate_url_patterns("example.test", "203.0.113.1")
        self.assertEqual(len(patterns), 42)
        self.assertTrue(patterns[0].startswith("https://"))
        self.assertTrue(patterns[-1].startswith("http://"))

    def test_arista_uri_tag_is_preserved_and_suffix_is_idempotent(self):
        source = "vless://123e4567-e89b-12d3-a456-426614174000@example.com:443?security=tls&type=ws#arista"
        once = self.enricher._append_country(source, "🇩🇪", "Germany")
        twice = self.enricher._append_country(once, "🇩🇪", "Germany")
        self.assertEqual(once, twice)
        self.assertTrue(once.endswith("arista%F0%9F%87%A9%F0%9F%87%AAde"))

    def test_aristapanel_uri_tag_is_preserved(self):
        source = "vless://123e4567-e89b-12d3-a456-426614174000@example.com:443?security=tls&type=ws#%40aristapanel"
        result = self.enricher._append_country(source, "🇩🇪", "Germany")
        self.assertTrue(result.endswith("@aristapanel%F0%9F%87%A9%F0%9F%87%AAde"))

    def test_vmess_arista_tag_gets_country_suffix(self):
        payload = {"v":"2","ps":"arista","add":"example.com","port":"443","id":"123e4567-e89b-12d3-a456-426614174000","net":"tcp","tls":"tls"}
        encoded = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode().rstrip("=")
        result = self.enricher._append_country("vmess://" + encoded, "🇩🇪", "Germany")
        data = result.split("://", 1)[1]
        data += "=" * (-len(data) % 4)
        decoded = json.loads(base64.urlsafe_b64decode(data))
        self.assertEqual(decoded["ps"], "#arista🇩🇪de")

    def test_unknown_country_leaves_config_unchanged(self):
        source = "vless://123e4567-e89b-12d3-a456-426614174000@example.com:443#KeepMe"
        self.enricher._extract_address = lambda config: "example.com"
        self.enricher.get_location = lambda address: ("", "")
        self.assertEqual(self.enricher.enrich_configs([source]), [source])


if __name__ == "__main__":
    unittest.main()
