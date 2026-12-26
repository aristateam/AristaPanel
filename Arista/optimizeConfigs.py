import base64
import ipaddress
import json
import os
import re
from collections import OrderedDict
from pathlib import Path
from urllib.parse import parse_qsl, quote, unquote, urlencode, urlsplit, urlunsplit

import requests

ROOT = Path(__file__).resolve().parent.parent
WORKER_SETTINGS_URL = os.environ.get("ARISTA_WORKER_SETTINGS_URL", "https://arista-panel.arista-panel.workers.dev/api/settings")
SOURCES = ("telegram", "github", "combined")
PROTOCOLS = ("hysteria2", "ss", "trojan", "vless", "vmess")
OUTPUT_FORMATS = ("txt", "json", "yaml")


def clean_value(value):
    if value is None or value == "" or value == "none":
        return None
    value = str(value).strip()
    return value or None


def decode_b64(value):
    try:
        value = unquote(str(value or "")).strip().replace("-", "+").replace("_", "/")
        value = re.sub(r"\\s", "", value)
        value += "=" * (-len(value) % 4)
        return base64.b64decode(value).decode("utf-8")
    except Exception:
        return None


def encode_b64(value):
    return base64.b64encode(value.encode("utf-8")).decode("ascii")


def decode_vmess(raw):
    if not raw.startswith("vmess://"):
        return None
    decoded = decode_b64(raw[8:])
    if not decoded:
        return None
    try:
        value = json.loads(decoded)
        return value if isinstance(value, dict) else None
    except Exception:
        return None


def is_ip(value):
    try:
        ipaddress.ip_address(str(value or "").strip().strip("[]"))
        return True
    except ValueError:
        return False


def parse_ss_server_port(value):
    value = (value or "").strip()
    if value.startswith("[") and "]" in value:
        host, _, tail = value[1:].partition("]")
        return host, tail[1:] if tail.startswith(":") and tail[1:] else "443"
    if value.count(":") == 1:
        host, port = value.rsplit(":", 1)
        return host, port or "443"
    return value, "443"


def parse_config(raw):
    if not isinstance(raw, str) or not raw.strip():
        return None
    raw = raw.strip()
    scheme = raw.split("://", 1)[0].lower() if "://" in raw else ""
    protocol = {"hy2": "hysteria2", "shadowsocks": "ss"}.get(scheme, scheme)
    if protocol not in PROTOCOLS:
        return None
    result = {
        "protocol": protocol,
        "server": "",
        "port": "443",
        "user": "",
        "security_type": "none",
        "sni": "",
        "fingerprint": "",
        "transport_type": "tcp",
        "host": "",
        "path": "",
        "obfs": "",
        "plugin": "",
        "vmess": None,
        "query": [],
        "fragment": ""
    }
    if protocol == "vmess":
        data = decode_vmess(raw)
        if not data:
            return None
        result.update({
            "server": str(data.get("add") or data.get("host") or ""),
            "port": str(data.get("port") or "443"),
            "user": str(data.get("id") or ""),
            "security_type": "tls" if data.get("tls") == "tls" else "none",
            "sni": str(data.get("sni") or ""),
            "fingerprint": str(data.get("fp") or ""),
            "transport_type": str(data.get("net") or "tcp").lower(),
            "host": str(data.get("host") or ""),
            "path": str(data.get("path") or ""),
            "vmess": data
        })
        return result
    try:
        parsed = urlsplit(raw)
        query = parse_qsl(parsed.query, keep_blank_values=True)
        result["query"] = query
        result["fragment"] = unquote(parsed.fragment or "")
        params = {}
        for key, value in query:
            params[key] = value
        if protocol == "ss":
            username = unquote(parsed.username or "")
            decoded_username = decode_b64(username) if username else None
            if decoded_username and "@" in decoded_username:
                credentials, target = decoded_username.split("@", 1)
                if ":" in credentials:
                    result["authentication_method"], result["user"] = credentials.split(":", 1)
                result["server"], result["port"] = parse_ss_server_port(target)
            elif decoded_username and ":" in decoded_username:
                result["authentication_method"], result["user"] = decoded_username.split(":", 1)
                result["server"] = parsed.hostname or ""
                result["port"] = str(parsed.port or "443")
            elif username and ":" in username:
                result["authentication_method"], result["user"] = username.split(":", 1)
                result["server"] = parsed.hostname or ""
                result["port"] = str(parsed.port or "443")
            else:
                payload = raw[5:].split("#", 1)[0].split("?", 1)[0]
                decoded = decode_b64(payload)
                if decoded and "@" in decoded:
                    credentials, target = decoded.split("@", 1)
                    if ":" in credentials:
                        result["authentication_method"], result["user"] = credentials.split(":", 1)
                    result["server"], result["port"] = parse_ss_server_port(target)
            result["server"] = result["server"] or parsed.hostname or ""
            result["port"] = str(result["port"] or parsed.port or "443")
            result["plugin"] = params.get("plugin", "")
            if ";" in result["plugin"]:
                plugin_name, plugin_options = result["plugin"].split(";", 1)
                result["plugin"] = plugin_name
                options = {}
                for item in plugin_options.split(";"):
                    if "=" in item:
                        key, value = item.split("=", 1)
                        options[key.strip().lower()] = value.strip().lower()
                if plugin_name.strip().lower() in ("v2ray-plugin", "xray-plugin"):
                    mode = options.get("mode", "")
                    result["transport_type"] = "websocket" if mode in ("websocket", "ws") else "quic" if mode == "quic" else "grpc" if mode == "grpc" else "tcp"
                elif plugin_name.strip().lower() in ("obfs-local", "simple-obfs"):
                    result["transport_type"] = "tcp"
        else:
            result["server"] = parsed.hostname or ""
            result["port"] = str(parsed.port or "443")
            result["user"] = unquote(parsed.username or "")
        result["security_type"] = params.get("security", "none")
        result["sni"] = params.get("sni", "")
        result["fingerprint"] = params.get("fp") or params.get("fingerprint", "")
        result["transport_type"] = params.get("type", "quic" if protocol == "hysteria2" else "tcp").lower()
        result["host"] = params.get("host", "")
        result["path"] = params.get("path", "")
        result["obfs"] = params.get("obfs", "")
        return result
    except Exception:
        return None


def update_url_query(raw, operations):
    try:
        parsed = urlsplit(raw)
    except Exception:
        return None
    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    for key in operations.get("remove", []):
        pairs = [(k, v) for k, v in pairs if k != key]
    for item in operations.get("add", []):
        key, value = item["key"], str(item["value"])
        if not any(k == key for k, _ in pairs):
            pairs.append((key, value))
    for item in operations.get("set", []):
        key, value = item["key"], str(item["value"])
        old = next((v for k, v in pairs if k == key), None)
        if old is None:
            pairs.append((key, value))
        elif old != value:
            first = True
            replaced = []
            for k, v in pairs:
                if k == key:
                    if first:
                        replaced.append((k, value))
                        first = False
                else:
                    replaced.append((k, v))
            pairs = replaced
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(pairs, doseq=True), parsed.fragment))


def process_config(raw, settings):
    parsed = parse_config(raw)
    if not parsed:
        return None
    protocol = parsed["protocol"]
    if protocol == "vmess":
        data = dict(parsed["vmess"])
        changes = False
        for key, setting_key in (("fp", "fp"), ("host", "host"), ("path", "path"), ("sni", "sni")):
            value = settings.get(setting_key)
            if value and data.get(key) != value:
                data[key] = value
                changes = True
        encoded = encode_b64(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        return "vmess://" + encoded
    operations = {"add": [], "set": [], "remove": []}
    if protocol == "vless":
        if settings.get("fp") and not parsed["fingerprint"] and parsed["security_type"] != "reality":
            operations["add"].append({"key": "fp", "value": settings["fp"]})
        if settings.get("replaceFp") and parsed["security_type"] != "reality":
            operations["set"].append({"key": "fp", "value": settings["replaceFp"]})
        if settings.get("sni"):
            operations["set"].append({"key": "sni", "value": settings["sni"]})
    elif protocol == "trojan":
        if settings.get("fp") and not parsed["fingerprint"] and parsed["security_type"] in ("tls", "reality"):
            operations["add"].append({"key": "fp", "value": settings["fp"]})
        if settings.get("replaceFp") and parsed["security_type"] in ("tls", "reality"):
            operations["set"].append({"key": "fp", "value": settings["replaceFp"]})
        if settings.get("sni"):
            operations["set"].append({"key": "sni", "value": settings["sni"]})
    elif protocol == "hysteria2":
        if settings.get("obfs") and not parsed["obfs"]:
            operations["add"].append({"key": "obfs", "value": settings["obfs"]})
        if settings.get("sni"):
            operations["set"].append({"key": "sni", "value": settings["sni"]})
    elif protocol == "ss":
        if settings.get("plugin"):
            operations["set"].append({"key": "plugin", "value": settings["plugin"]})
    else:
        return None
    return update_url_query(raw, operations)


def extract_domain(raw, protocol):
    parsed = parse_config(raw)
    if not parsed:
        return None
    if protocol == "vmess":
        data = parsed.get("vmess") or {}
        for candidate in (data.get("host"), data.get("sni"), data.get("serverName"), data.get("peer")):
            value = clean_value(candidate)
            if value and not is_ip(value):
                return value
    for candidate in (parsed.get("sni"), parsed.get("host"), parsed.get("server")):
        if candidate and not is_ip(candidate):
            return candidate
    return None


def build_protocol_settings(protocol, raw, settings):
    parsed = parse_config(raw)
    if not parsed:
        return None
    fingerprint = clean_value(settings.get("fingerprint"))
    manual_sni = clean_value(settings.get("sni"))
    manual_domain = clean_value(settings.get("domain"))
    obfs = clean_value(settings.get("obfs"))
    plugin = clean_value(settings.get("plugin"))
    path = clean_value(settings.get("path"))
    domain_policy = settings.get("domainPolicy") is True or settings.get("domainPolicyEnabled") is True
    auto_domain = settings.get("autoDomain") is True
    force_sni = settings.get("forceSni") is not False
    force_host = settings.get("forceHost") is not False
    replace_existing = settings.get("replaceExisting") is not False
    detected_domain = extract_domain(raw, protocol) if auto_domain else None
    policy_domain = (manual_domain or detected_domain) if domain_policy else None
    effective_sni = manual_sni
    effective_host = manual_domain
    existing_host = parsed.get("host") or (parsed.get("server") if not is_ip(parsed.get("server")) else "")
    if policy_domain:
        if force_sni and (replace_existing or not parsed.get("sni")):
            effective_sni = policy_domain
        if force_host and (replace_existing or not existing_host):
            effective_host = policy_domain
    elif not replace_existing:
        if parsed.get("sni"):
            effective_sni = None
        if existing_host:
            effective_host = None
    protocol_settings = {}
    if protocol == "vless":
        if fingerprint:
            protocol_settings.update({"fp": fingerprint, "replaceFp": fingerprint})
        if effective_sni:
            protocol_settings["sni"] = effective_sni
    elif protocol == "trojan":
        if fingerprint:
            protocol_settings.update({"fp": fingerprint, "replaceFp": fingerprint})
        protocol_settings["forceInsecure"] = False
        if effective_sni:
            protocol_settings["sni"] = effective_sni
    elif protocol == "hysteria2":
        if effective_sni:
            protocol_settings["sni"] = effective_sni
        if obfs:
            protocol_settings["obfs"] = obfs
    elif protocol == "ss":
        if plugin:
            protocol_settings["plugin"] = plugin
    elif protocol == "vmess":
        if fingerprint:
            protocol_settings["fp"] = fingerprint
        if effective_host:
            protocol_settings["host"] = effective_host
        if effective_sni:
            protocol_settings["sni"] = effective_sni
        if path:
            protocol_settings["path"] = path
    else:
        return None
    return protocol_settings


def optimize_configs(configs, settings):
    stats = {"total": len(configs), "optimized": 0, "unchanged": 0, "failed": 0, "unsupported": 0, "fallback": 0, "output": 0, "success": 0}
    if not settings.get("optimizerEnabled"):
        return [], stats
    output = []
    for config in configs:
        if not isinstance(config, str) or not config.strip():
            stats["failed"] += 1
            continue
        try:
            parsed = parse_config(config)
            if not parsed:
                stats["unsupported"] += 1
                continue
            protocol = parsed["protocol"]
            protocol_settings = build_protocol_settings(protocol, config, settings)
            if protocol_settings is None:
                stats["unsupported"] += 1
                continue
            optimized = process_config(config, protocol_settings)
            if not optimized:
                output.append(config)
                stats["fallback"] += 1
                continue
            optimized_parsed = parse_config(optimized)
            if not optimized_parsed:
                output.append(config)
                stats["fallback"] += 1
            elif optimized == config:
                output.append(config)
                stats["unchanged"] += 1
            else:
                output.append(optimized)
                stats["optimized"] += 1
        except Exception:
            parsed = parse_config(config)
            if parsed and build_protocol_settings(parsed["protocol"], config, settings) is not None:
                output.append(config)
                stats["fallback"] += 1
            else:
                stats["failed"] += 1
    stats["output"] = len(output)
    stats["success"] = stats["optimized"] + stats["unchanged"] + stats["fallback"]
    return output, stats


def read_configs(path):
    if not path.is_file():
        return []
    configs = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            configs.append(line)
    return configs


def selected_protocols(settings):
    values = settings.get("protocols")
    if not isinstance(values, dict):
        return list(PROTOCOLS)
    selected = [protocol for protocol in PROTOCOLS if values.get(protocol) is True or values.get(protocol) == "true"]
    return selected or list(PROTOCOLS)


def load_worker_settings():
    response = requests.get(WORKER_SETTINGS_URL, timeout=30)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict):
        raise RuntimeError("Worker /api/settings did not return a JSON object")
    return data


def write_outputs(results):
    for extension in OUTPUT_FORMATS:
        root = ROOT / f"optimizeConfigs.{extension}"
        for source in SOURCES:
            for protocol in ("ALL", *PROTOCOLS):
                (root / source / protocol).mkdir(parents=True, exist_ok=True)
                configs = results.get(source, {}).get(protocol, [])
                if extension == "txt":
                    content = "\n".join(configs)
                    if content:
                        content += "\n"
                    (root / source / protocol / "ALL.txt").write_text(content, encoding="utf-8")


def main():
    settings = load_worker_settings()
    results = {source: {protocol: [] for protocol in ("ALL", *PROTOCOLS)} for source in SOURCES}
    if not settings.get("optimizerEnabled"):
        write_outputs(results)
        print("Worker optimizerEnabled is false; no raw or unoptimized configurations were exported.")
        return
    source_filter = settings.get("sourceFilter") or "telegram"
    active_sources = ("telegram", "github") if source_filter == "both" else (source_filter,) if source_filter in ("telegram", "github") else ("telegram",)
    protocols = selected_protocols(settings)
    source_configs = {}
    for source in ("telegram", "github"):
        source_configs[source] = {}
        for protocol in PROTOCOLS:
            path = ROOT / "configs.txt" / source / protocol / "ALL.txt"
            configs = read_configs(path) if source in active_sources and protocol in protocols else []
            if settings.get("filter_enabled") is True:
                network_filter = settings.get("filterNetwork") or "all"
                security_filter = settings.get("filterSecurity") or "all"
                filtered = []
                for config in configs:
                    parsed = parse_config(config)
                    network_type = (parsed.get("transport_type") or "tcp") if parsed else "tcp"
                    security_type = (parsed.get("security_type") or "none") if parsed else "none"
                    if network_filter != "all" and network_type != network_filter:
                        continue
                    if security_filter != "all" and security_type != security_filter:
                        continue
                    filtered.append(config)
                configs = filtered
            source_configs[source][protocol] = configs
    for source in ("telegram", "github"):
        for protocol in PROTOCOLS:
            optimized, stats = optimize_configs(source_configs[source][protocol], settings)
            results[source][protocol] = optimized
            print(f"{source}/{protocol}: {stats}")
        all_configs = []
        for protocol in PROTOCOLS:
            all_configs.extend(results[source][protocol])
        results[source]["ALL"] = all_configs
    for protocol in PROTOCOLS:
        combined = []
        for source in active_sources:
            combined.extend(source_configs[source][protocol])
        optimized, stats = optimize_configs(combined, settings)
        results["combined"][protocol] = optimized
        print(f"combined/{protocol}: {stats}")
    combined_all = []
    for protocol in PROTOCOLS:
        combined_all.extend(results["combined"][protocol])
    results["combined"]["ALL"] = combined_all
    write_outputs(results)


if __name__ == "__main__":
    main()
