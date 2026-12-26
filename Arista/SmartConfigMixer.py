import base64
import ipaddress
import json
import math
import os
import random
import re
from collections import Counter, defaultdict
from datetime import datetime
from urllib.parse import parse_qs, quote, unquote, urlencode, urlsplit

class SmartConfigMixer:
    PROFILES = {
        "vless": {"sources": 4, "required": ["server", "port", "user", "network"]},
        "vmess": {"sources": 4, "required": ["server", "port", "user", "network"]},
        "trojan": {"sources": 4, "required": ["server", "port", "user", "network"]},
        "ss": {"sources": 3, "required": ["server", "port", "method", "password"]},
        "hysteria2": {"sources": 4, "required": ["server", "port", "user"]}
    }
    PROTOCOLS = ["hysteria2", "ss", "trojan", "vless", "vmess"]
    VALID_FINGERPRINTS = {"chrome", "firefox", "edge", "safari", "360", "qq", "ios", "android"}
    VALID_NETWORKS = {"tcp", "ws", "grpc", "http", "httpupgrade", "splithttp"}

    @classmethod
    def normalize_source(cls, value):
        source = str(value or "").strip().lower()
        return source if source in {"telegram", "github", "mixed"} else ""

    @classmethod
    def normalize_sources(cls, value):
        values = value if isinstance(value, (list, tuple, set)) else [value] if value else []
        result = set()
        for item in values:
            source = cls.normalize_source(item)
            if source == "mixed":
                result.update(("telegram", "github"))
            elif source:
                result.add(source)
        return sorted(result)

    @classmethod
    def normalize_tls(cls, value):
        value = str(value or "").strip().lower()
        if value == "reality":
            return "reality"
        if value in {"tls", "https", "tls13"}:
            return "tls"
        return ""

    @classmethod
    def normalize_path(cls, value):
        path = str(value or "/").strip()
        path = re.sub(r"^(https?|wss?)://", "", path, flags=re.I)
        if "/" in path:
            path = path[path.index("/"):]
        else:
            path = "/" + path
        path = path.split("#", 1)[0].split("?", 1)[0]
        return path or "/"

    @staticmethod
    def normalize_boolean(value):
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value == 1
        return str(value or "").strip().lower() in {"1", "true", "yes", "on", "enabled"}

    @staticmethod
    def is_valid_uuid(value):
        return bool(re.fullmatch(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", str(value or "").strip()))

    @staticmethod
    def is_valid_port(value):
        try:
            port = int(str(value).strip())
            return 1 <= port <= 65535 and str(port) == str(value).strip()
        except (TypeError, ValueError):
            return False

    @staticmethod
    def is_valid_ip(value):
        try:
            ipaddress.ip_address(str(value).strip().strip("[]"))
            return True
        except ValueError:
            return False

    @classmethod
    def is_valid_hostname(cls, value):
        host = str(value or "").strip().strip("[]")
        if cls.is_valid_ip(host):
            return True
        if not host or len(host) > 253 or host.endswith("."):
            return False
        labels = host.split(".")
        return len(labels) >= 2 and all(
            label and len(label) <= 63 and not label.startswith("-") and not label.endswith("-") and bool(re.fullmatch(r"[A-Za-z0-9-]+", label))
            for label in labels
        )

    @classmethod
    def is_valid_server(cls, value):
        return cls.is_valid_hostname(value)

    @classmethod
    def is_valid_sni(cls, value):
        value = str(value or "").strip()
        return bool(value and not cls.is_valid_ip(value) and cls.is_valid_hostname(value))

    @classmethod
    def is_valid_fingerprint(cls, value):
        return str(value or "").strip().lower() in cls.VALID_FINGERPRINTS

    @classmethod
    def is_valid_network(cls, value):
        return str(value or "").strip().lower() in cls.VALID_NETWORKS

    @staticmethod
    def is_valid_path(value):
        path = str(value or "").strip()
        return bool(path and len(path) <= 4096 and path.startswith("/") and not re.search(r"[\x00-\x1f\x7f]", path))

    @staticmethod
    def is_valid_reality_public_key(value):
        key = str(value or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]{43}", key):
            return False
        try:
            decoded = base64.urlsafe_b64decode(key + "=" * (-len(key) % 4))
            return len(decoded) == 32
        except Exception:
            return False

    @staticmethod
    def is_valid_reality_short_id(value):
        value = str(value or "").strip()
        return not value or bool(re.fullmatch(r"[0-9a-fA-F]{2,16}", value)) and len(value) % 2 == 0

    @staticmethod
    def decode_base64(value):
        raw = str(value or "").strip()
        raw += "=" * (-len(raw) % 4)
        for decoder in (base64.urlsafe_b64decode, base64.b64decode):
            try:
                return decoder(raw.encode()).decode("utf-8")
            except Exception:
                pass
        return ""

    @classmethod
    def parse_config(cls, raw):
        if not isinstance(raw, str):
            return None
        raw = raw.strip()
        if not raw:
            return None
        if raw.lower().startswith("vmess://"):
            decoded = cls.decode_base64(raw[8:])
            try:
                data = json.loads(decoded)
            except Exception:
                return None
            if not isinstance(data, dict):
                return None
            return cls.normalize_input({
                "protocol": "vmess",
                "server": data.get("add") or data.get("address") or "",
                "port": data.get("port") or "",
                "user": data.get("id") or "",
                "tls": data.get("tls") or "",
                "sni": data.get("sni") or "",
                "fingerprint": data.get("fp") or "",
                "network": data.get("net") or "tcp",
                "type": data.get("type") or "none",
                "host": data.get("host") or "",
                "path": data.get("path") or "",
                "serviceName": data.get("path") if str(data.get("net") or "").lower() == "grpc" else "",
                "alpn": data.get("alpn") or "",
                "allowInsecure": data.get("allowInsecure", False),
                "source": data.get("source", ""),
                "sources": data.get("sources", [])
            })
        try:
            parsed = urlsplit(raw)
            protocol = parsed.scheme.lower()
            if protocol == "ss" and not parsed.hostname:
                decoded_legacy = cls.decode_base64(parsed.netloc.split("#", 1)[0])
                if "@" in decoded_legacy:
                    parsed = urlsplit("ss://" + decoded_legacy)
            if protocol == "hy2":
                protocol = "hysteria2"
            if protocol == "shadowsocks":
                protocol = "ss"
            if protocol not in cls.PROFILES:
                return None
            query = {key: values[0] for key, values in parse_qs(parsed.query, keep_blank_values=True).items()}
            host = parsed.hostname or ""
            port = parsed.port or ""
            user = unquote(parsed.username or "")
            password = unquote(parsed.password or "")
            method = ""
            plugin = ""
            plugin_opts = ""
            if protocol == "ss":
                authority = parsed.netloc.rsplit("@", 1)[0]
                if "@" not in parsed.netloc:
                    decoded = cls.decode_base64(parsed.netloc.split("#", 1)[0])
                    if ":" in decoded:
                        method, password = decoded.split(":", 1)
                else:
                    decoded = cls.decode_base64(authority)
                    if ":" in decoded:
                        method, password = decoded.split(":", 1)
                    elif ":" in authority:
                        method, password = authority.split(":", 1)
                if not method and user and ":" in user:
                    method, password = user.split(":", 1)
                plugin_value = query.get("plugin", "")
                if ";" in plugin_value:
                    plugin, plugin_opts = plugin_value.split(";", 1)
                else:
                    plugin = plugin_value
            return cls.normalize_input({
                "protocol": protocol,
                "server": host,
                "port": port,
                "user": user or password,
                "method": method or query.get("method", ""),
                "password": password or query.get("password", ""),
                "tls": query.get("security", query.get("tls", "")),
                "sni": query.get("sni", query.get("servername", "")),
                "fingerprint": query.get("fp", query.get("fingerprint", "chrome")),
                "flow": query.get("flow", ""),
                "alpn": query.get("alpn", ""),
                "network": query.get("type", query.get("network", "tcp")),
                "type": query.get("headerType", query.get("header-type", "none")),
                "headerType": query.get("headerType", query.get("header-type", "")),
                "host": query.get("host", ""),
                "path": query.get("path", ""),
                "serviceName": query.get("serviceName", query.get("service_name", "")),
                "publicKey": query.get("pbk", query.get("publicKey", "")),
                "shortId": query.get("sid", query.get("shortId", "")),
                "allowInsecure": query.get("allowInsecure", query.get("allow_insecure", query.get("skip-cert-verify", False))),
                "method": method or query.get("method", ""),
                "password": password or query.get("password", ""),
                "plugin": plugin,
                "pluginOpts": plugin_opts,
                "obfs": query.get("obfs", ""),
                "obfsPassword": query.get("obfs-password", ""),
                "pinSHA256": query.get("pinSHA256", query.get("pin-sha256", "")),
                "source": query.get("source", ""),
                "sources": []
            })
        except Exception:
            return None

    @classmethod
    def normalize_input(cls, config):
        if not isinstance(config, dict):
            return None
        protocol = str(config.get("protocol") or config.get("type") or "").strip().lower()
        protocol = {"shadowsocks": "ss", "hy2": "hysteria2"}.get(protocol, protocol)
        if protocol not in cls.PROFILES:
            return None
        transport_value = config.get("transport")
        transport = transport_value if isinstance(transport_value, dict) else {}
        security = config.get("security") if isinstance(config.get("security"), dict) else {}
        authentication = config.get("authentication") if isinstance(config.get("authentication"), dict) else {}
        options = config.get("options") if isinstance(config.get("options"), dict) else {}
        network_value = config.get("network") or config.get("net")
        if not network_value:
            network_value = transport_value if isinstance(transport_value, str) else transport.get("type") or transport.get("network") or "tcp"
        uuid_value = config.get("uuid")
        if isinstance(uuid_value, dict):
            uuid_value = uuid_value.get("value", "")
        allow_insecure = False
        for candidate in (
            config.get("allowInsecure"),
            config.get("allow_insecure"),
            security.get("allowInsecure"),
            security.get("allow_insecure"),
            options.get("allowInsecure"),
            options.get("allow_insecure"),
            config.get("skipCertVerify"),
            config.get("skip-cert-verify"),
            security.get("skipCertVerify"),
            security.get("skip-cert-verify"),
            options.get("skipCertVerify"),
            options.get("skip-cert-verify")
        ):
            if candidate is not None:
                allow_insecure = candidate
                break
        alpn_value = config.get("alpn") or security.get("alpn") or ""
        if isinstance(alpn_value, (list, tuple)):
            alpn_value = ",".join(str(item) for item in alpn_value)
        normalized = dict(config)
        normalized.update({
            "protocol": protocol,
            "server": str(config.get("server") or config.get("hostname") or config.get("address") or "").strip(),
            "port": str(config.get("port") or "").strip(),
            "user": str(config.get("user") or uuid_value or config.get("id") or authentication.get("user") or "").strip(),
            "tls": cls.normalize_tls(config.get("tls") or config.get("securityType") or security.get("type") or security.get("security")),
            "network": str(network_value).strip().lower(),
            "sni": str(config.get("sni") or config.get("serverName") or security.get("sni") or "").strip(),
            "host": str(config.get("host") or config.get("hostHeader") or transport.get("host") or "").strip(),
            "path": str(config.get("path") or transport.get("path") or "").strip(),
            "serviceName": str(config.get("serviceName") or config.get("service_name") or transport.get("serviceName") or transport.get("service_name") or "").strip(),
            "fingerprint": str(config.get("fingerprint") or config.get("fp") or security.get("fingerprint") or "").strip().lower(),
            "flow": str(config.get("flow") or security.get("flow") or "").strip(),
            "alpn": str(alpn_value).strip(),
            "headerType": str(config.get("headerType") or config.get("header_type") or transport.get("headerType") or transport.get("header_type") or "").strip(),
            "type": str(config.get("transportType") or (config.get("type") if str(config.get("type") or "").lower() not in cls.PROFILES else "") or transport.get("type") or "").strip(),
            "method": str(config.get("method") or authentication.get("method") or options.get("method") or "").strip(),
            "password": str(config.get("password") or authentication.get("password") or options.get("password") or ""),
            "plugin": str(config.get("plugin") or options.get("plugin") or "").strip(),
            "pluginOpts": str(config.get("pluginOpts") or config.get("plugin_opts") or options.get("pluginOpts") or options.get("plugin_opts") or "").strip(),
            "obfs": str(config.get("obfs") or options.get("obfs") or "").strip(),
            "obfsPassword": str(config.get("obfsPassword") or config.get("obfs-password") or options.get("obfsPassword") or options.get("obfs-password") or ""),
            "pinSHA256": str(config.get("pinSHA256") or config.get("pin_sha256") or options.get("pinSHA256") or options.get("pin_sha256") or "").strip(),
            "publicKey": str(config.get("publicKey") or config.get("public_key") or security.get("publicKey") or security.get("public_key") or config.get("pbk") or config.get("public-key") or "").strip(),
            "shortId": str(config.get("shortId") or config.get("short_id") or security.get("shortId") or security.get("short_id") or config.get("sid") or config.get("short-id") or "").strip(),
            "allowInsecure": cls.normalize_boolean(allow_insecure),
            "source": cls.normalize_source(config.get("source")),
            "sources": cls.normalize_sources(config.get("sources") or config.get("source"))
        })
        if normalized["fingerprint"] and not cls.is_valid_fingerprint(normalized["fingerprint"]):
            normalized["fingerprint"] = "chrome"
        if normalized["network"] == "http":
            normalized["network"] = "tcp"
        if normalized["network"] in {"ws", "httpupgrade", "splithttp"}:
            normalized["path"] = cls.normalize_path(normalized["path"] or "/")
        return normalized

    @classmethod
    def from_parsed_config(cls, parsed):
        if not isinstance(parsed, dict) or parsed.get("valid") is False:
            return None
        transport = parsed.get("transport") if isinstance(parsed.get("transport"), dict) else {}
        security = parsed.get("security") if isinstance(parsed.get("security"), dict) else {}
        authentication = parsed.get("authentication") if isinstance(parsed.get("authentication"), dict) else {}
        options = parsed.get("options") if isinstance(parsed.get("options"), dict) else {}
        protocol = str(parsed.get("protocol") or (parsed.get("type") if parsed.get("type") in cls.PROFILES else "") or "").strip().lower()
        uuid_value = parsed.get("uuid")
        user = uuid_value.get("value", "") if isinstance(uuid_value, dict) else ""
        user = user or parsed.get("user") or parsed.get("id") or ""
        tls = ""
        if security.get("reality") is True or str(security.get("type") or "").lower() == "reality" or str(security.get("security") or "").lower() == "reality" or str(parsed.get("securityType") or "").lower() == "reality":
            tls = "reality"
        elif security.get("tls") is True or str(security.get("type") or "").lower() == "tls" or str(security.get("security") or "").lower() == "tls":
            tls = "tls"
        elif isinstance(parsed.get("tls"), str):
            tls = cls.normalize_tls(parsed.get("tls"))
        alpn = security.get("alpn") if security.get("alpn") is not None else parsed.get("alpn") or ""
        if isinstance(alpn, (list, tuple)):
            alpn = ",".join(str(item) for item in alpn)
        allow_insecure = False
        for candidate in (
            parsed.get("allowInsecure"),
            parsed.get("allow_insecure"),
            security.get("allowInsecure"),
            security.get("allow_insecure"),
            options.get("allowInsecure"),
            options.get("allow_insecure"),
            parsed.get("skipCertVerify"),
            parsed.get("skip-cert-verify"),
            security.get("skipCertVerify"),
            security.get("skip-cert-verify"),
            options.get("skipCertVerify"),
            options.get("skip-cert-verify")
        ):
            if candidate is not None:
                allow_insecure = candidate
                break
        result = dict(parsed)
        result.update({
            "protocol": protocol,
            "server": parsed.get("server") or parsed.get("hostname") or parsed.get("address") or "",
            "port": parsed.get("port") or "",
            "user": user,
            "tls": tls,
            "network": transport.get("type") or transport.get("network") or (parsed.get("network") if isinstance(parsed.get("network"), str) else "") or parsed.get("net") or "tcp",
            "sni": security.get("sni") or parsed.get("sni") or parsed.get("serverName") or "",
            "host": transport.get("host") or parsed.get("host") or parsed.get("hostHeader") or "",
            "path": transport.get("path") or parsed.get("path") or "",
            "serviceName": transport.get("serviceName") or transport.get("service_name") or parsed.get("serviceName") or parsed.get("service_name") or "",
            "fingerprint": security.get("fingerprint") or parsed.get("fingerprint") or parsed.get("fp") or "",
            "flow": security.get("flow") or parsed.get("flow") or "",
            "alpn": alpn,
            "headerType": transport.get("headerType") or transport.get("header_type") or parsed.get("headerType") or parsed.get("header_type") or "",
            "type": transport.get("type") or (parsed.get("type") if isinstance(parsed.get("type"), str) and parsed.get("type").lower() not in cls.PROFILES else ""),
            "method": authentication.get("method") or parsed.get("method") or options.get("method") or "",
            "password": authentication.get("password") or parsed.get("password") or options.get("password") or "",
            "plugin": options.get("plugin") or parsed.get("plugin") or "",
            "pluginOpts": options.get("pluginOpts") or options.get("plugin_opts") or parsed.get("pluginOpts") or parsed.get("plugin_opts") or "",
            "obfs": options.get("obfs") or parsed.get("obfs") or "",
            "obfsPassword": options.get("obfsPassword") or options.get("obfs-password") or parsed.get("obfsPassword") or parsed.get("obfs-password") or "",
            "pinSHA256": options.get("pinSHA256") or options.get("pin_sha256") or parsed.get("pinSHA256") or parsed.get("pin_sha256") or "",
            "publicKey": security.get("publicKey") or security.get("public_key") or parsed.get("publicKey") or parsed.get("public_key") or parsed.get("pbk") or parsed.get("public-key") or "",
            "shortId": security.get("shortId") or security.get("short_id") or parsed.get("shortId") or parsed.get("short_id") or parsed.get("sid") or parsed.get("short-id") or "",
            "allowInsecure": allow_insecure,
            "source": parsed.get("source", ""),
            "sources": parsed.get("sources") or parsed.get("source", [])
        })
        return cls.normalize_input(result)

    @classmethod
    def is_eligible(cls, config):
        profile = cls.PROFILES.get(config.get("protocol"))
        if not profile:
            return False
        if any(config.get(key) is None or str(config.get(key)).strip() == "" for key in profile["required"]):
            return False
        if not cls.is_valid_server(config.get("server")) or not cls.is_valid_port(config.get("port")):
            return False
        protocol = config["protocol"]
        if protocol in {"vless", "vmess"} and not cls.is_valid_uuid(config.get("user")):
            return False
        if protocol in {"vless", "vmess", "trojan"}:
            if not cls.is_valid_network(config.get("network")):
                return False
            if config.get("tls") not in {"", "tls", "reality"}:
                return False
            if config.get("fingerprint") and not cls.is_valid_fingerprint(config.get("fingerprint")):
                return False
            if config.get("sni") and not cls.is_valid_sni(config.get("sni")):
                return False
            if config.get("tls") == "reality":
                if not cls.is_valid_reality_public_key(config.get("publicKey")) or not cls.is_valid_sni(config.get("sni")) or not cls.is_valid_reality_short_id(config.get("shortId")):
                    return False
            if config["network"] in {"ws", "httpupgrade", "splithttp"}:
                if not cls.is_valid_path(config.get("path")):
                    return False
                if config.get("host") and not cls.is_valid_hostname(config.get("host")):
                    return False
            if config["network"] == "grpc" and not config.get("serviceName"):
                return False
        elif protocol == "ss":
            if not config.get("method") or not config.get("password"):
                return False
        elif protocol == "hysteria2":
            if not config.get("user"):
                return False
            if config.get("sni") and not cls.is_valid_sni(config.get("sni")):
                return False
            if config.get("obfs") and str(config.get("obfs")).lower() != "salamander":
                return False
        return True

    @classmethod
    def get_security_compatibility_key(cls, config):
        tls = cls.normalize_tls(config.get("tls"))
        rotatable = config.get("allowInsecure") is True and tls == "tls" and config.get("protocol") in {"vless", "vmess", "trojan"}
        sni = "*" if rotatable else str(config.get("sni") or "").strip().lower()
        return ":".join([tls, sni, str(config.get("fingerprint") or "").lower(), str(config.get("alpn") or "").lower(), str(config.get("publicKey") or "") if tls == "reality" else "", str(config.get("shortId") or "").lower() if tls == "reality" else "", "rotatable" if rotatable else "fixed"])

    @classmethod
    def get_transport_compatibility_key(cls, config):
        network = str(config.get("network") or "tcp").lower()
        if network in {"ws", "httpupgrade", "splithttp"}:
            return ":".join([network, str(config.get("host") or "").lower(), cls.normalize_path(config.get("path"))])
        if network == "grpc":
            return ":".join([network, str(config.get("serviceName") or "")])
        if network == "tcp":
            return ":".join([network, str(config.get("headerType") or "")])
        return network

    @classmethod
    def get_vless_security_type(cls, config):
        return "reality" if cls.normalize_tls(config.get("tls")) == "reality" else "tls" if cls.normalize_tls(config.get("tls")) == "tls" else "none"

    @classmethod
    def get_compatibility_key(cls, config):
        protocol = config.get("protocol")
        port = str(config.get("port") or "").strip()
        network = str(config.get("network") or "tcp").strip().lower()
        if protocol == "vless":
            return "|".join(["vless", port, cls.get_vless_security_type(config), str(config.get("flow") or "").lower(), network, cls.get_security_compatibility_key(config), cls.get_transport_compatibility_key(config)])
        if protocol == "vmess":
            return "|".join(["vmess", port, network, cls.normalize_tls(config.get("tls")), cls.get_security_compatibility_key(config), cls.get_transport_compatibility_key(config)])
        if protocol == "trojan":
            return "|".join(["trojan", port, network, cls.get_security_compatibility_key(config), cls.get_transport_compatibility_key(config)])
        if protocol == "ss":
            return "|".join(["ss", port, str(config.get("method") or "").lower(), str(config.get("plugin") or "").lower(), str(config.get("pluginOpts") or "").lower()])
        if protocol == "hysteria2":
            return "|".join(["hysteria2", port, str(config.get("sni") or "").lower(), str(config.get("obfs") or "").lower(), str(config.get("obfsPassword") or ""), str(config.get("pinSHA256") or "")])
        return ""

    @classmethod
    def group_by_compatibility(cls, configs):
        groups = defaultdict(list)
        for config in configs:
            key = cls.get_compatibility_key(config)
            if key:
                groups[key].append(config)
        return [group for group in groups.values() if len(group) >= cls.PROFILES[group[0]["protocol"]]["sources"]]

    @classmethod
    def get_source_identity(cls, source):
        fields = ["protocol", "server", "port", "user", "method", "password", "publicKey", "shortId", "network", "path", "host", "serviceName", "sni", "obfs", "obfsPassword", "pinSHA256"]
        values = [str(source.get(field) or "") for field in fields]
        values.append("1" if source.get("allowInsecure") else "0")
        return ":".join(values)

    @classmethod
    def weighted_shuffle(cls, configs, weight_key="score"):
        items = list(configs)
        weights = []
        for item in items:
            value = item.get(weight_key)
            if isinstance(value, (int, float)) and math.isfinite(value):
                weight = max(1.0, float(value))
            else:
                weight = 1.0
                if item.get("tls") == "reality":
                    weight += 3
                elif item.get("tls") == "tls":
                    weight += 1
                if item.get("sni") and not cls.is_valid_ip(item["sni"]):
                    weight += 2
                if cls.is_valid_fingerprint(item.get("fingerprint")):
                    weight += 1
                if item.get("network") and item.get("network") != "tcp":
                    weight += 1
                if item.get("protocol") == "vless" and item.get("tls") == "reality" and cls.is_valid_reality_public_key(item.get("publicKey")):
                    weight += 2
                popularity = cls.get_popularity_value(item)
                if popularity > 1:
                    weight += min(5, math.log2(popularity + 1))
            weights.append(weight)
        for index in range(len(items) - 1, 0, -1):
            total = sum(weights[:index + 1])
            point = random.random() * total
            selected = 0
            for candidate in range(index + 1):
                point -= weights[candidate]
                if point <= 0:
                    selected = candidate
                    break
            items[index], items[selected] = items[selected], items[index]
            weights[index], weights[selected] = weights[selected], weights[index]
        return items

    @staticmethod
    def get_popularity_value(config):
        for key in ("popularity", "popularityScore", "usageCount", "usage", "count", "frequency", "score"):
            try:
                value = float(config.get(key))
                if math.isfinite(value) and value > 0:
                    return value
            except (TypeError, ValueError):
                pass
        return 1.0

    @classmethod
    def build_sni_pools(cls, configs, settings):
        pools = defaultdict(dict)
        for config in configs:
            if config.get("protocol") not in {"vless", "vmess", "trojan"} or config.get("allowInsecure") is not True or cls.normalize_tls(config.get("tls")) != "tls":
                continue
            if not config.get("sni") or not cls.is_valid_sni(config.get("sni")):
                continue
            key = cls.get_sni_pool_key(config)
            if not key:
                continue
            sni = config["sni"].strip().lower()
            entry = pools[key].setdefault(sni, {"sni": sni, "count": 0, "score": 0})
            entry["count"] += 1
            entry["score"] += cls.get_popularity_value(config)
        result = {}
        max_size = max(1, int(settings.get("sniMaxPoolSize", 16)))
        minimum = max(1, float(settings.get("sniMinPopularity", 1)))
        for key, entries in pools.items():
            ordered = sorted((entry for entry in entries.values() if entry["score"] >= minimum), key=lambda entry: (entry["score"], entry["count"]), reverse=True)[:max_size]
            if ordered:
                result[key] = ordered
        return result

    @classmethod
    def get_sni_pool_key(cls, config):
        if config.get("protocol") not in {"vless", "vmess", "trojan"} or config.get("tls") != "tls":
            return ""
        clone = dict(config)
        clone["sni"] = ""
        return "|".join([str(clone.get("protocol") or "").strip().lower(), str(clone.get("port") or "").strip(), cls.normalize_tls(clone.get("tls")), str(clone.get("network") or "tcp").strip().lower(), str(clone.get("fingerprint") or "").strip().lower(), str(clone.get("alpn") or "").strip().lower(), cls.get_transport_compatibility_key(clone)])

    @classmethod
    def select_popular_sni(cls, entries, current, settings):
        candidates = []
        power = max(0.1, float(settings.get("sniPopularityPower", 1)))
        keep_weight = max(0.0, float(settings.get("sniKeepOriginalWeight", 1.25)))
        for entry in entries:
            sni = str(entry.get("sni") or "").strip().lower()
            if not cls.is_valid_sni(sni):
                continue
            score = max(0.0001, float(entry.get("score") or entry.get("count") or 1))
            weight = score ** power
            if sni == str(current or "").lower():
                weight *= keep_weight
            candidates.append((sni, weight))
        total = sum(weight for _, weight in candidates)
        if not total:
            return None
        point = random.random() * total
        for sni, weight in candidates:
            point -= weight
            if point <= 0:
                return sni
        return candidates[-1][0]

    @classmethod
    def apply_smart_sni(cls, candidate, sources, settings, stats):
        if settings.get("sniRotationEnabled") is False or candidate.get("protocol") not in {"vless", "vmess", "trojan"} or candidate.get("allowInsecure") is not True or candidate.get("tls") != "tls" or not cls.is_valid_sni(candidate.get("sni")):
            return candidate
        key = cls.get_sni_pool_key(candidate)
        entries = settings.get("_sniPools", {}).get(key, [])
        if len(entries) < 2:
            return candidate
        if random.random() > float(settings.get("sniRotationProbability", 0.75)):
            stats["sniUnchanged"] += 1
            return candidate
        selected = cls.select_popular_sni(entries, candidate["sni"], settings)
        if selected and selected != candidate["sni"].lower():
            candidate["sni"] = selected
            stats["sniRotations"] += 1
        else:
            stats["sniUnchanged"] += 1
        return candidate

    @classmethod
    def select_sources(cls, group, index, count):
        if len(group) < count:
            return []
        positions = []
        for offset in range(len(group) + 1):
            for position in ([index] if offset == 0 else [index + offset, index - offset]):
                if 0 <= position < len(group) and position not in positions:
                    positions.append(position)
                    if len(positions) == count:
                        return [group[position] for position in positions]
        return [group[position] for position in positions[:count]]

    @classmethod
    def generate_source(cls, source, input_root, output_root):
        category_data = {}
        for protocol in cls.PROTOCOLS:
            source_file = os.path.join(input_root, source, protocol, "ALL.txt")
            raw_configs = cls.read_configs(source_file)
            tagged = []
            lineage_source = "mixed" if source == "combined" else source
            lineage_sources = ["telegram", "github"] if source == "combined" else [source]
            for raw in raw_configs:
                parsed = cls.parse_config(raw)
                if not parsed:
                    continue
                parsed["source"] = lineage_source
                parsed["sources"] = lineage_sources
                tagged.append(parsed)
            result = cls.mix(tagged, {"maxCandidates": math.inf, "removeDuplicates": True, "preserveOriginals": False, "source": lineage_source, "sources": lineage_sources})
            configs = cls.deduplicate(result["configs"])
            category_dir = os.path.join(output_root, source, protocol)
            os.makedirs(category_dir, exist_ok=True)
            for filename in os.listdir(category_dir):
                if filename.endswith(".txt") and filename[:-4].isdigit():
                    os.remove(os.path.join(category_dir, filename))
            if configs:
                category_data[protocol] = configs
            cls.write_configs(os.path.join(category_dir, "ALL.txt"), f"{source.upper()} - ALL - {protocol.upper()}", configs)
        all_dir = os.path.join(output_root, source, "ALL")
        os.makedirs(all_dir, exist_ok=True)
        for filename in os.listdir(all_dir):
            if filename.endswith(".txt") and filename[:-4].isdigit():
                os.remove(os.path.join(all_dir, filename))
        flat = cls.deduplicate([item for values in category_data.values() for item in values])
        cls.write_configs(os.path.join(all_dir, "ALL.txt"), f"{source.upper()} - ALL - ALL", flat)
        return category_data

    @classmethod
    def run(cls, input_root="configs.txt", output_root="SmartConfigMixer.txt"):
        os.makedirs(output_root, exist_ok=True)
        summaries = {}
        for source in ("combined", "github", "telegram"):
            summaries[source] = cls.generate_source(source, input_root, output_root)
            total = sum(len(items) for items in summaries[source].values())
            print(f"{source}: {total} generated configurations")
        return summaries

def main():
    SmartConfigMixer.run()

if __name__ == "__main__":
    main()
