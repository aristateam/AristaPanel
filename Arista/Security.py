#!/usr/bin/env python3
"""Filter insecure proxy links into a configs.txt-compatible directory tree."""
import base64
import json
import re
from datetime import datetime
from pathlib import Path
import shutil
import yaml
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
INPUT_ROOT = ROOT / "configs.txt"
OUTPUT_ROOTS = {
    "txt": ROOT / "Security.txt",
    "json": ROOT / "Security.json",
    "yaml": ROOT / "Security.yaml",
}
LEGACY_OUTPUT_ROOT = ROOT / "Security"
SOURCE_GROUPS = ("combined", "github", "telegram")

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


def write_output(group, protocol, configs, timestamp):
    secure = []
    seen = set()
    for config in configs:
        if is_secure_config(config) and config not in seen:
            seen.add(config)
            secure.append(config)

    metadata = {
        "name": f"ARISTA - SECURITY - {group.upper()} - {protocol.upper()}",
        "updated": timestamp,
        "count": len(secure),
        "configs": secure,
    }

    txt_path = OUTPUT_ROOTS["txt"] / group / f"{protocol}.txt"
    txt_path.parent.mkdir(parents=True, exist_ok=True)
    header = [
        f"# ARISTA - SECURITY - {group.upper()} - {protocol.upper()}",
        f"# Updated: {timestamp}",
        f"# Count: {len(secure)}",
        "",
    ]
    txt_path.write_text("\n".join(header + secure) + "\n", encoding="utf-8")

    json_path = OUTPUT_ROOTS["json"] / group / f"{protocol}.json"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    yaml_path = OUTPUT_ROOTS["yaml"] / group / f"{protocol}.yaml"
    yaml_path.parent.mkdir(parents=True, exist_ok=True)
    yaml_path.write_text(
        yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False, default_flow_style=False),
        encoding="utf-8",
    )
    return len(configs), len(secure)


def generate_security_outputs():
    total_input = 0
    total_secure = 0
    generated_files = 0
    timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")

    # Remove only the previous Security directory layout; all source and
    # unrelated project outputs remain untouched.
    shutil.rmtree(LEGACY_OUTPUT_ROOT, ignore_errors=True)
    for output_root in OUTPUT_ROOTS.values():
        output_root.mkdir(parents=True, exist_ok=True)

    for group in SOURCE_GROUPS:
        source_dir = INPUT_ROOT / group
        if not source_dir.is_dir():
            raise FileNotFoundError(f"Source group not found: {source_dir}")

        group_configs = []
        protocol_files = sorted(source_dir.glob("*.txt"))
        if not protocol_files:
            raise FileNotFoundError(f"No protocol TXT files found in: {source_dir}")

        for source_file in protocol_files:
            configs = read_config_lines(source_file)
            protocol = source_file.stem
            input_count, secure_count = write_output(
                group,
                protocol,
                configs,
                timestamp,
            )
            group_configs.extend(configs)
            total_input += input_count
            total_secure += secure_count
            generated_files += 3
            print(
                f"{group}/{protocol}: "
                f"{secure_count} secure, {input_count - secure_count} filtered "
                f"(TXT/JSON/YAML)."
            )

        all_input, all_secure = write_output(
            group,
            "ALL/ALL",
            group_configs,
            timestamp,
        )
        # The aggregate is stored under the same ALL/ALL.ext convention used
        # by the other project output trees.
        for extension, output_root in OUTPUT_ROOTS.items():
            generated = output_root / group / "ALL" / f"ALL.{extension}"
            if extension == "txt":
                header = [
                    f"# ARISTA - SECURITY - {group.upper()} - ALL",
                    f"# Updated: {timestamp}",
                    f"# Count: {all_secure}",
                    "",
                ]
                filtered = []
                seen = set()
                for config in group_configs:
                    if is_secure_config(config) and config not in seen:
                        seen.add(config)
                        filtered.append(config)
                generated.write_text("\n".join(header + filtered) + "\n", encoding="utf-8")
            else:
                filtered = []
                seen = set()
                for config in group_configs:
                    if is_secure_config(config) and config not in seen:
                        seen.add(config)
                        filtered.append(config)
                metadata = {
                    "name": f"ARISTA - SECURITY - {group.upper()} - ALL",
                    "updated": timestamp,
                    "count": len(filtered),
                    "configs": filtered,
                }
                if extension == "json":
                    generated.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                else:
                    generated.write_text(yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False, default_flow_style=False), encoding="utf-8")

        generated_files += 3
        print(
            f"{group}/ALL/ALL: "
            f"{all_secure} secure, {all_input - all_secure} filtered "
            f"(TXT/JSON/YAML)."
        )

    print(
        f"Security filter completed: {total_secure} secure, "
        f"{total_input - total_secure} filtered, {total_input} total "
        f"across {generated_files} output files in three formats."
    )


if __name__ == "__main__":
    generate_security_outputs()
