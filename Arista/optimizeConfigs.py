import base64
import json
import os
import re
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
        value = re.sub(r"\s", "", value)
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
    if not isinstance(value, str):
        return False
    value = value.strip()
    if re.fullmatch(r"(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})", value):
        parts = value.split(".")
        return all(part.isdigit() and 0 <= int(part) <= 255 and not (len(part) > 1 and part.startswith("0")) for part in parts)
    return bool(re.fullmatch(r"([0-9a-fA-F]*:){2,7}[0-9a-fA-F]*", value))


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
            "tls": data.get("tls") == "tls",
            "reality": False,
            "fingerprint_present": bool(data.get("fp")),
            "cipher_suites": "",
            "final_mask": "",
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
        result["tls"] = result["security_type"] in ("tls", "reality")
        result["reality"] = result["security_type"] == "reality"
        result["fingerprint_present"] = bool(params.get("fp") or params.get("fingerprint"))
        result["cipher_suites"] = params.get("cipherSuites", "")
        result["final_mask"] = params.get("finalMask", "")
        result["quic"] = params.get("quic", "")
        result["sni"] = params.get("sni", "")
        result["fingerprint"] = params.get("fp") or params.get("fingerprint", "")
        if protocol == "hysteria2":
            result["transport_type"] = "quic"
        elif protocol != "ss":
            result["transport_type"] = params.get("type", "tcp").lower()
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
        return {"success": False, "link": raw, "changes": [], "warnings": ["Invalid config"]}
    protocol = parsed["protocol"]
    settings = settings.get(protocol, settings) if isinstance(settings, dict) else {}
    operations = {"add": [], "set": [], "remove": []}
    changes = []
    warnings = []
    if protocol == "vless":
        if settings.get("fp") and not parsed.get("fingerprint_present") and parsed.get("security_type") != "reality":
            operations["add"].append({"key": "fp", "value": settings["fp"]})
        if settings.get("replaceFp") and parsed.get("security_type") != "reality":
            operations["set"].append({"key": "fp", "value": settings["replaceFp"]})
        if settings.get("cipherSuites") and parsed.get("security_type") == "tls" and not parsed.get("cipher_suites"):
            operations["add"].append({"key": "cipherSuites", "value": settings["cipherSuites"]})
        if settings.get("finalMask") and parsed.get("security_type") == "tls" and not parsed.get("final_mask"):
            operations["add"].append({"key": "finalMask", "value": settings["finalMask"]})
    elif protocol == "trojan":
        if settings.get("fp") and not parsed.get("fingerprint_present") and parsed.get("tls"):
            operations["add"].append({"key": "fp", "value": settings["fp"]})
        if settings.get("replaceFp") and parsed.get("tls"):
            operations["set"].append({"key": "fp", "value": settings["replaceFp"]})
        if settings.get("forceInsecure") and parsed.get("tls"):
            operations["set"].append({"key": "allowInsecure", "value": "1"})
    elif protocol == "hysteria2":
        if settings.get("obfs") and not parsed.get("obfs"):
            operations["add"].append({"key": "obfs", "value": settings["obfs"]})
        if settings.get("sni"):
            operations["set"].append({"key": "sni", "value": settings["sni"]})
        if settings.get("quic"):
            operations["set"].append({"key": "quic", "value": settings["quic"]})
    elif protocol == "ss":
        if settings.get("plugin"):
            operations["set"].append({"key": "plugin", "value": settings["plugin"]})
    elif protocol == "vmess":
        data = dict(parsed.get("vmess") or {})
        if not data:
            return {"success": False, "link": raw, "changes": [], "warnings": ["Invalid VMess config"]}
        for key in ("fp", "host", "path", "sni"):
            value = settings.get(key)
            if value and data.get(key) != value:
                changes.append({"action": "replace" if data.get(key) else "add", "parameter": key, "oldValue": data.get(key), "value": value})
                data[key] = value
        try:
            output = "vmess://" + encode_b64(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
            return {"success": True, "link": output, "changes": changes, "warnings": []}
        except Exception:
            return {"success": False, "link": raw, "changes": changes, "warnings": ["Failed to encode VMess"]}
    else:
        return {"success": False, "link": raw, "changes": [], "warnings": ["Unsupported protocol: " + protocol]}
    link = update_url_query(raw, operations)
    if link is None:
        return {"success": False, "link": raw, "changes": [], "warnings": ["Modification failed"]}
    validation = parse_config(link)
    if not validation:
        warnings.append("Post-modification validation failed")
    return {"success": True, "link": link, "changes": [], "warnings": warnings}

def extract_domain(raw, protocol):
    if not raw or not protocol:
        return None
    try:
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
    except Exception:
        return None
    return None


def extract_existing_values(raw, protocol):
    values = {"sni": None, "host": None}
    try:
        parsed = parse_config(raw)
        if parsed:
            values["sni"] = parsed.get("sni") or None
            values["host"] = parsed.get("host") or None
            if not values["host"] and not is_ip(parsed.get("server", "")):
                values["host"] = parsed.get("server")
    except Exception:
        pass
    return values


def resolve_domain_policy(config, protocol, existing, settings):
    manual_sni = clean_value(settings.get("sni"))
    manual_domain = clean_value(settings.get("domain"))
    domain_policy = settings.get("domainPolicy") is True or settings.get("domainPolicyEnabled") is True
    auto_domain = settings.get("autoDomain") is True
    force_sni = settings.get("forceSni") is not False
    force_host = settings.get("forceHost") is not False
    replace_existing = settings.get("replaceExisting") is not False
    detected_domain = extract_domain(config, protocol) if auto_domain else None
    policy_domain = (manual_domain or detected_domain) if domain_policy else None
    effective_sni = manual_sni
    effective_host = manual_domain
    if policy_domain:
        if force_sni and (replace_existing or not existing["sni"]):
            effective_sni = policy_domain
        if force_host and (replace_existing or not existing["host"]):
            effective_host = policy_domain
    elif not replace_existing:
        if existing["sni"]:
            effective_sni = None
        if existing["host"]:
            effective_host = None
    return {"effectiveSni": effective_sni, "effectiveHost": effective_host}


def build_protocol_settings(protocol, config, settings):
    existing = extract_existing_values(config, protocol)
    effective = resolve_domain_policy(config, protocol, existing, settings)
    fingerprint = clean_value(settings.get("fingerprint"))
    obfs = clean_value(settings.get("obfs"))
    plugin = clean_value(settings.get("plugin"))
    path = clean_value(settings.get("path"))
    protocol_settings = {}
    if protocol == "vless":
        if fingerprint:
            protocol_settings["fp"] = fingerprint
            protocol_settings["replaceFp"] = fingerprint
        if effective["effectiveSni"]:
            protocol_settings["sni"] = effective["effectiveSni"]
    elif protocol == "trojan":
        if fingerprint:
            protocol_settings["fp"] = fingerprint
            protocol_settings["replaceFp"] = fingerprint
        protocol_settings["forceInsecure"] = False
        if effective["effectiveSni"]:
            protocol_settings["sni"] = effective["effectiveSni"]
    elif protocol == "hysteria2":
        if effective["effectiveSni"]:
            protocol_settings["sni"] = effective["effectiveSni"]
        if obfs:
            protocol_settings["obfs"] = obfs
    elif protocol == "ss":
        if plugin:
            protocol_settings["plugin"] = plugin
    elif protocol == "vmess":
        if fingerprint:
            protocol_settings["fp"] = fingerprint
        if effective["effectiveHost"]:
            protocol_settings["host"] = effective["effectiveHost"]
        if effective["effectiveSni"]:
            protocol_settings["sni"] = effective["effectiveSni"]
        if path:
            protocol_settings["path"] = path
    else:
        return None
    return {protocol: protocol_settings}


def is_valid_config(link, protocol):
    if not link or not protocol:
        return False
    try:
        parsed = parse_config(link)
        return bool(parsed and parsed["protocol"] == protocol)
    except Exception:
        return False


def add_fallback(config, protocol, result):
    if is_valid_config(config, protocol):
        result["validConfigs"].append(config)
        result["stats"]["fallback"] += 1
        return True
    result["stats"]["failed"] += 1
    return False


def optimize_configs(configs, settings):
    total = len(configs)
    enabled = bool(settings.get("optimizerEnabled"))
    stats = {
        "total": total,
        "optimized": 0,
        "unchanged": 0 if enabled else total,
        "failed": 0,
        "unsupported": 0,
        "fallback": 0,
        "output": 0 if enabled else total,
        "success": 0 if enabled else total
    }
    if not enabled:
        return {"validConfigs": list(configs), "stats": stats}
    result = {"validConfigs": [], "stats": stats}

    def process_one(config):
        if not isinstance(config, str) or not config.strip():
            result["stats"]["failed"] += 1
            return
        try:
            parsed = parse_config(config)
            if not parsed:
                result["stats"]["unsupported"] += 1
                return
            protocol = parsed["protocol"]
            protocol_settings = build_protocol_settings(protocol, config, settings)
            if not protocol_settings:
                result["stats"]["unsupported"] += 1
                return
            optimized = process_config(config, protocol_settings)
            if not optimized or not optimized.get("success") or not optimized.get("link"):
                warnings = optimized.get("warnings", []) if isinstance(optimized, dict) else []
                if any(isinstance(warning, str) and "unsupported protocol" in warning.lower() for warning in warnings):
                    result["stats"]["unsupported"] += 1
                    return
                add_fallback(config, protocol, result)
                return
            optimized_parsed = parse_config(optimized["link"])
            if not optimized_parsed:
                add_fallback(config, protocol, result)
                return
            if optimized["link"] == config:
                result["validConfigs"].append(config)
                result["stats"]["unchanged"] += 1
            else:
                result["validConfigs"].append(optimized["link"])
                result["stats"]["optimized"] += 1
        except Exception:
            try:
                parsed = parse_config(config)
                if parsed and build_protocol_settings(parsed["protocol"], config, settings):
                    add_fallback(config, parsed["protocol"], result)
                else:
                    result["stats"]["failed"] += 1
            except Exception:
                result["stats"]["failed"] += 1

    for config in configs:
        process_one(config)
    result["stats"]["output"] = len(result["validConfigs"])
    result["stats"]["success"] = result["stats"]["optimized"] + result["stats"]["unchanged"] + result["stats"]["fallback"]
    return result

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
                configs = results.get(source, {}).get(protocol, [])
                if extension == "txt":
                    content = "\n".join(configs)
                    if content:
                        content += "\n"
                    if protocol == "ALL":
                        output_path = root / source / "ALL" / "ALL.txt"
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                    else:
                        output_path = root / source / f"{protocol}.txt"
                    output_path.write_text(content, encoding="utf-8")
                    if protocol != "ALL":
                        legacy_dir = root / source / protocol
                        if legacy_dir.is_dir():
                            for legacy_file in legacy_dir.glob("*.txt"):
                                legacy_file.unlink()
                            try:
                                legacy_dir.rmdir()
                            except OSError:
                                pass


def main():
    settings = load_worker_settings()
    results = {source: {protocol: [] for protocol in ("ALL", *PROTOCOLS)} for source in SOURCES}
    if not settings.get("optimizerEnabled"):
        write_outputs(results)
        print("Worker optimizerEnabled is false; no raw or unoptimized configurations were exported.")
        return
    protocols = selected_protocols(settings)
    source_configs = {}
    for source in ("telegram", "github"):
        source_configs[source] = {}
        for protocol in PROTOCOLS:
            path = ROOT / "configs.txt" / source / f"{protocol}.txt"
            configs = read_configs(path) if protocol in protocols else []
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
            optimized_result = optimize_configs(source_configs[source][protocol], settings)
            results[source][protocol] = optimized_result["validConfigs"]
            print(f"{source}/{protocol}: {optimized_result['stats']}")
        all_configs = []
        for protocol in PROTOCOLS:
            all_configs.extend(results[source][protocol])
        results[source]["ALL"] = all_configs
    for protocol in PROTOCOLS:
        combined = []
        for source in ("telegram", "github"):
            combined.extend(source_configs[source][protocol])
        optimized_result = optimize_configs(combined, settings)
        results["combined"][protocol] = optimized_result["validConfigs"]
        print(f"combined/{protocol}: {optimized_result['stats']}")
    combined_all = []
    for protocol in PROTOCOLS:
        combined_all.extend(results["combined"][protocol])
    results["combined"]["ALL"] = combined_all
    write_outputs(results)


if __name__ == "__main__":
    main()
