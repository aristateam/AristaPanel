import base64
import json
import os
import tempfile
import unittest

from Arista.country_enricher import ConfigEnricher
from Arista.xray_config_tester import XrayBatchTester


class CountryEnrichmentTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.enricher = ConfigEnricher()
        self.enricher.location_cache_file = os.path.join(
            self.temp_dir.name, "locations.json"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_existing_uri_tag_is_preserved_and_suffix_is_idempotent(self):
        source = (
            "vless://123e4567-e89b-12d3-a456-426614174000"
            "@example.com:443?security=tls&type=ws#Original%20Node"
        )
        once = self.enricher._append_country(source, "🇩🇪", "Germany")
        twice = self.enricher._append_country(once, "🇩🇪", "Germany")
        self.assertEqual(once, twice)
        self.assertIn("Original%20Node", once)
        self.assertIn("%F0%9F%87%A9%F0%9F%87%AA", once)

    def test_vmess_ps_is_preserved(self):
        payload = {
            "v": "2",
            "ps": "Original VMess",
            "add": "example.com",
            "port": "443",
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "net": "tcp",
            "tls": "tls",
        }
        encoded = base64.urlsafe_b64encode(
            json.dumps(payload, separators=(",", ":")).encode()
        ).decode().rstrip("=")
        source = "vmess://" + encoded
        result = self.enricher._append_country(source, "🇩🇪", "Germany")
        result_payload = result.split("://", 1)[1]
        result_payload += "=" * (-len(result_payload) % 4)
        decoded = json.loads(base64.urlsafe_b64decode(result_payload))
        self.assertEqual(decoded["ps"], "Original VMess 🇩🇪 Germany")

    def test_unknown_country_leaves_config_unchanged(self):
        source = "vless://123e4567-e89b-12d3-a456-426614174000@example.com:443#KeepMe"
        self.enricher._extract_address = lambda config: "example.com"
        self.enricher.get_location = lambda address: ("", "")
        self.assertEqual(self.enricher.enrich_configs([source]), [source])

    def test_xray_parser_builds_vless_outbound(self):
        tester = object.__new__(XrayBatchTester)
        outbound = tester.parse_config_string(
            "vless://123e4567-e89b-12d3-a456-426614174000"
            "@example.com:443?security=tls&type=ws&host=cdn.example.com&path=%2Fws"
        )
        self.assertIsNotNone(outbound)
        self.assertEqual(outbound["protocol"], "vless")
        self.assertEqual(outbound["streamSettings"]["network"], "ws")

    def test_xray_core_binary_is_available(self):
        tester = XrayBatchTester(xray_path="/usr/local/bin/xray")
        self.assertIsNotNone(tester)

    def test_protocols_not_supported_by_xray_are_not_rejected(self):
        tester = object.__new__(XrayBatchTester)
        tester.unsupported_protocols = [
            "tuic://", "wireguard://", "hysteria2://", "hy2://", "hysteria://"
        ]
        self.assertFalse(tester.is_supported_protocol("hysteria2://secret@example.com:443"))
        self.assertFalse(tester.is_supported_protocol("hysteria://secret@example.com:443"))


if __name__ == "__main__":
    unittest.main()
