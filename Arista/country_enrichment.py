import base64
import json
import logging
from pathlib import Path
from urllib.parse import unquote
import sys

ROOT = Path(__file__).resolve().parent
REFERENCE_SRC = ROOT / "geoip_reference" / "src"
sys.path.insert(0, str(REFERENCE_SRC))

import config_parser as parser
from enrich_configs import ConfigEnricher

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

CONFIG_ROOT = Path("configs.txt")
CACHE_FILE = CONFIG_ROOT / "location_cache.json"
COUNTRY_INPUT = CONFIG_ROOT / "combined" / "ALL"
SOURCE_DIRS = ("github", "telegram", "combined")


def country_code_from_flag(flag):
    try:
        if len(flag) != 2:
            return ""
        code = "".join(chr(ord(char) - 0x1F1E6 + ord("A")) for char in flag)
        return code.upper() if len(code) == 2 and code.isalpha() else ""
    except Exception:
        return ""


def source_tag(config, source):
    fragment = ""
    if config.lower().startswith("vmess://"):
        decoded = parser.decode_vmess(config)
        if isinstance(decoded, dict):
            fragment = str(decoded.get("ps") or decoded.get("name") or "").lower()
    elif "#" in config:
        fragment = unquote(config.split("#", 1)[1]).lower()
    if "@aristapanel" in fragment or "t.me" in fragment:
        return "@aristapanel"
    if "arista" in fragment:
        return "arista"
    return "@aristapanel" if source == "github" else "arista"


def apply_country_tag(config, source, locations):
    address = parser.extract_address(config)
    if not address:
        return config

    location = locations.get(address)
    if not isinstance(location, (list, tuple)) or len(location) < 2:
        return config

    flag, country_name = location[0], location[1]
    code = country_code_from_flag(str(flag))
    if not code or not country_name or country_name == "Unknown":
        return config

    tag = f"{source_tag(config, source)}{flag}{code.lower()}"

    if config.lower().startswith("vmess://"):
        decoded = parser.decode_vmess(config)
        if not isinstance(decoded, dict):
            return config
        decoded["ps"] = tag
        encoded = base64.b64encode(
            json.dumps(decoded, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ).decode("ascii")
        return "vmess://" + encoded

    base = config.split("#", 1)[0]
    return f"{base}#{tag}"


def main():
    if not COUNTRY_INPUT.is_file():
        raise SystemExit(f"Missing country enrichment input: {COUNTRY_INPUT}")

    enricher = ConfigEnricher()
    enricher.process_configs(str(COUNTRY_INPUT), str(CACHE_FILE))

    with CACHE_FILE.open("r", encoding="utf-8") as file:
        locations = json.load(file)

    updated = 0
    unchanged = 0

    for source in SOURCE_DIRS:
        directory = CONFIG_ROOT / source
        if not directory.is_dir():
            continue

        files = [
            path for path in directory.iterdir()
            if path.is_file() and (path.suffix.lower() == ".txt" or path.name == "ALL")
        ]

        for path in files:
            original_lines = path.read_text(encoding="utf-8").splitlines()
            output_lines = []
            file_changed = False

            for line in original_lines:
                stripped = line.strip()
                if not stripped or stripped.startswith(("#", "//")):
                    output_lines.append(line)
                    continue

                tagged = apply_country_tag(stripped, source, locations)
                output_lines.append(tagged)
                if tagged != stripped:
                    file_changed = True

            if file_changed:
                path.write_text("\n".join(output_lines) + "\n", encoding="utf-8")
                updated += 1
            else:
                unchanged += 1

    logger.info(
        "Country tagging complete: %s files updated, %s files unchanged; %s cached addresses.",
        updated, unchanged, len(locations)
    )


if __name__ == "__main__":
    main()
