#!/usr/bin/env python3
"""Filter insecure proxy links and write the secure set to Security.txt."""
import base64
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = ROOT / "configs.txt" / "combined" / "ALL" / "ALL.txt"
OUTPUT_FILE = ROOT / "Security.txt"

SS_CIPHERS = {
    "aes-128-gcm", "aes-192-gcm", "aes-256-gcm",
    "chacha20-ietf-poly1305", "xchacha20-ietf-poly1305",
    "2022-blake3-aes-128-gcm", "2022-blake3-aes-256-gcm",
    "2022-blake3-chacha20-poly1305",
}


def decode_base64(value):
    value = unquote(str(value or "")).strip().replace("-", "+").replace("_", "/")
    value += "=" * (-len(value) % 4)
    try:
        return base64.b64decode(value, validate=False).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return None


def query_values(parsed):
    return {
        key.lower(): values[-1]
        for key, values in parse_qs(parsed.query, keep_blank_values=True).items()
        if values
    }


def valid_shadowsocks(raw, parsed, params):
    if params.get("encryption", "").strip().lower() in {"none", "plain"}:
        return False

    username = unquote(parsed.username or "")
    decoded = decode_base64(username) if username else None
    credentials = decoded if decoded and ":" in decoded else username

    if not credentials or ":" not in credentials:
        payload = raw[raw.find("://") + 3:].split("#", 1)[0].split("?", 1)[0]
        decoded_payload = decode_base64(payload)
        if decoded_payload and "@" in decoded_payload:
            credentials = decoded_payload.split("@", 1)[0]

    if not credentials or ":" not in credentials:
        return False

    method, password = credentials.split(":", 1)
    return (
        method.strip().lower() in SS_CIPHERS
        and bool(password.strip())
        and bool(parsed.hostname)
    )


def valid_wireguard(parsed, params):
    private_key = (
        params.get("privatekey")
        or params.get("private_key")
        or unquote(parsed.username or "")
    )
    public_key = (
        params.get("publickey")
        or params.get("public_key")
        or params.get("peerpublickey")
        or params.get("peer_public_key")
    )
    key_pattern = re.compile(r"^[A-Za-z0-9+/]{42}[AEIMQUYcgkosw048]=$")
    return bool(
        parsed.hostname
        and private_key and public_key
        and key_pattern.fullmatch(private_key.strip())
        and key_pattern.fullmatch(public_key.strip())
    )


def is_secure_config(raw):
    if not isinstance(raw, str) or not raw.strip() or "://" not in raw:
        return False
    raw = raw.strip()
    try:
        parsed = urlsplit(raw)
        scheme = parsed.scheme.lower()
        params = query_values(parsed)
        if not parsed.hostname:
            return False

        if scheme in {"ss", "shadowsocks"}:
            return valid_shadowsocks(raw, parsed, params)

        if scheme in {"hysteria2", "hy2"}:
            password = unquote(parsed.password or parsed.username or "")
            return bool(password.strip())

        if scheme == "tuic":
            return bool(
                unquote(parsed.username or "").strip()
                and unquote(parsed.password or "").strip()
            )

        if scheme in {"wireguard", "wg"}:
            return valid_wireguard(parsed, params)

        if scheme == "vmess":
            payload = decode_base64(raw[8:])
            if not payload:
                return False
            data = json.loads(payload)
            security = str(data.get("tls") or "").strip().lower()
            return security in {"tls", "reality"}

        if scheme == "vless":
            security = str(params.get("security") or "").strip().lower()
            return security in {"tls", "reality"}

        if scheme == "trojan":
            # Trojan's transport is TLS by protocol; reject an explicit none value.
            security = str(params.get("security") or "tls").strip().lower()
            return security in {"tls", "reality"}

        return False
    except (ValueError, TypeError, json.JSONDecodeError):
        return False


def read_config_lines(path):
    if not path.is_file():
        raise FileNotFoundError(f"Combined config input not found: {path}")
    lines = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        value = line.strip()
        if value and not value.startswith("#"):
            lines.append(value)
    return lines


def generate_security_file():
    configs = read_config_lines(INPUT_FILE)
    secure = []
    seen = set()
    for config in configs:
        if is_secure_config(config) and config not in seen:
            seen.add(config)
            secure.append(config)

    timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    header = [
        "# ARISTA - SECURE CONFIGURATIONS",
        f"# Updated: {timestamp}",
        f"# Count: {len(secure)}",
        "",
    ]
    OUTPUT_FILE.write_text("\n".join(header + secure) + "\n", encoding="utf-8")
    print(
        f"Security filter completed: {len(secure)} secure, "
        f"{len(configs) - len(secure)} filtered, {len(configs)} total."
    )
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    generate_security_file()
