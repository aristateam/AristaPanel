import base64
import ipaddress
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit


PROTOCOLS = ("vless", "vmess", "ss", "trojan", "hysteria2")
SOURCES = ("combined", "github", "telegram")
OUTPUTS = ("All", "vless", "vmess", "trojan", "ss", "hysteria2")
UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
NETWORKS = {"tcp", "ws", "grpc", "http", "h2", "httpupgrade", "splithttp", "xhttp"}
SS_METHODS = {
    "2022-blake3-aes-128-gcm", "2022-blake3-aes-256-gcm",
    "aes-256-gcm", "aes-128-gcm", "chacha20-poly1305",
    "chacha20-ietf-poly1305", "xchacha20-poly1305",
    "xchacha20-ietf-poly1305", "aes-128-cfb", "aes-256-cfb",
    "chacha20", "chacha20-ietf"
}


def _b64decode(value):
    value = str(value or "").strip().replace("-", "+").replace("_", "/")
    value += "=" * (-len(value) % 4)
    try:
        return base64.b64decode(value).decode("utf-8")
    except Exception:
        return ""


def _vmess_data(link):
    try:
        data = json.loads(_b64decode(link[8:]))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _host(value):
    value = str(value or "").strip()
    value = re.sub(r"^https?://", "", value, flags=re.I)
    value = re.sub(r"^wss?://", "", value, flags=re.I)
    value = re.split(r"[/;?#]", value, 1)[0].strip().strip("[]")
    return value


def _path(value):
    value = str(value or "/").strip()
    value = re.sub(r"^(?:https?|wss?)://", "", value, flags=re.I)
    if not value.startswith("/"):
        value = "/" + value
    value = re.split(r"[?#]", value, 1)[0]
    if len(value) > 4096 or re.search(r"[\x00-\x1f\x7f]", value):
        return None
    return value or "/"


def _valid_host(value):
    value = _host(value)
    if not value or len(value) > 253:
        return False
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        pass
    if value in ("localhost", "localhost.localdomain"):
        return True
    if value.endswith("."):
        return False
    labels = value.split(".")
    return len(labels) >= 2 and all(
        label and len(label) <= 63 and not label.startswith("-")
        and not label.endswith("-") and re.fullmatch(r"[A-Za-z0-9-]+", label)
        for label in labels
    )


def _valid_ip(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def _port(value):
    try:
        result = int(value)
        return result if 1 <= result <= 65535 else None
    except (TypeError, ValueError):
        return None


def _params(url):
    return {key: values[-1] for key, values in parse_qs(url.query, keep_blank_values=True).items()}


def _priority(settings, params, setting_key, *param_keys):
    value = settings.get(setting_key)
    if value is not None and str(value).strip() and str(value).strip().lower() != "none":
        return str(value).strip()
    for key in param_keys:
        value = params.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def _fragment(settings):
    fragment = settings.get("fragment") or {}
    if not fragment.get("enabled"):
        return None
    result = {}
    for key in ("packets", "length", "interval"):
        if fragment.get(key):
            result[key] = str(fragment[key])
    if fragment.get("sleep") not in (None, ""):
        try:
            result["sleep"] = float(fragment["sleep"])
            if result["sleep"].is_integer():
                result["sleep"] = int(result["sleep"])
        except (TypeError, ValueError):
            return None
    return result


def _parse(link):
    link = str(link or "").strip()
    scheme = link.split("://", 1)[0].lower() if "://" in link else ""
    if scheme == "hy2":
        scheme = "hysteria2"
    if scheme == "shadowsocks":
        scheme = "ss"
    if scheme == "vmess":
        data = _vmess_data(link)
        if not data:
            return None
        network = str(data.get("net") or "tcp").strip().lower()
        return {
            "protocol": "vmess", "data": data,
            "server": str(data.get("add") or data.get("host") or ""),
            "port": str(data.get("port") or "443"), "user": str(data.get("id") or ""),
            "fragment": str(data.get("ps") or ""),
            "security": {"type": "tls" if str(data.get("tls") or "").lower() == "tls" else "none",
                         "tls": str(data.get("tls") or "").lower() == "tls",
                         "sni": str(data.get("sni") or ""),
                         "fingerprint": str(data.get("fp") or ""),
                         "alpn": str(data.get("alpn") or "")},
            "transport": {"type": network, "host": str(data.get("host") or ""),
                          "path": str(data.get("path") or ""),
                          "serviceName": str(data.get("path") or "") if network == "grpc" else "",
                          "mode": str(data.get("mode") or "")}
        }
    try:
        url = urlsplit(link)
        params = _params(url)
        server = url.hostname or ""
        port = str(url.port or 443)
        user = unquote(url.username or "")
        fragment = unquote(url.fragment or "")
        transport_type = str(params.get("type") or "tcp").lower()
        transport = {
            "type": transport_type,
            "host": params.get("host") or "",
            "path": unquote(params.get("path") or url.path or ""),
            "serviceName": params.get("serviceName") or params.get("service-name") or "",
            "headerType": params.get("headerType") or params.get("header-type") or "",
            "mode": params.get("mode") or params.get("xhttp-mode") or ""
        }
        security_type = str(params.get("security") or "").lower()
        tls_enabled = security_type == "tls"
        reality_enabled = security_type == "reality"
        security = {
            "type": security_type or "none", "tls": tls_enabled or reality_enabled,
            "reality": reality_enabled, "sni": params.get("sni") or "",
            "fingerprint": params.get("fp") or params.get("fingerprint") or "",
            "alpn": params.get("alpn") or "", "flow": params.get("flow") or "",
            "publicKey": params.get("pbk") or params.get("public-key") or params.get("publicKey") or "",
            "shortId": params.get("sid") or params.get("short-id") or params.get("shortId") or ""
        }
        if scheme == "ss":
            raw = link[link.find("://") + 3:].split("#", 1)[0].split("?", 1)[0]
            method = password = ""
            target = ""
            decoded_user = _b64decode(unquote(url.username or ""))
            if decoded_user and "@" in decoded_user:
                credentials, target = decoded_user.rsplit("@", 1)
                if ":" in credentials:
                    method, password = credentials.split(":", 1)
            elif decoded_user and ":" in decoded_user:
                method, password = decoded_user.split(":", 1)
            if not method or not password:
                if "@" in raw:
                    encoded, target = raw.rsplit("@", 1)
                    decoded = _b64decode(unquote(encoded))
                    if decoded and ":" in decoded:
                        method, password = decoded.split(":", 1)
                    elif ":" in unquote(encoded):
                        method, password = unquote(encoded).split(":", 1)
                else:
                    decoded = _b64decode(raw)
                    if "@" in decoded:
                        credentials, target = decoded.rsplit("@", 1)
                        if ":" in credentials:
                            method, password = credentials.split(":", 1)
            if target:
                target_url = urlsplit("//" + target)
                server = target_url.hostname or server
                port = str(target_url.port or 443)
            if not method or not password:
                decoded = _b64decode(unquote(url.username or ""))
                if ":" in decoded:
                    method, password = decoded.split(":", 1)
            return {
                "protocol": "ss", "server": server, "port": port,
                "method": method, "password": password, "fragment": fragment,
                "params": params, "options": {"plugin": params.get("plugin", "")}
            }
        if scheme not in ("vless", "trojan", "hysteria2"):
            return None
        if scheme == "hysteria2":
            transport_type = "quic"
        return {
            "protocol": scheme, "server": server, "port": port,
            "user": user, "fragment": fragment, "params": params,
            "path": unquote(url.path or ""), "security": security,
            "transport": transport,
            "options": {
                "obfs": params.get("obfs") or "",
                "obfsPassword": params.get("obfs-password") or "",
                "pinSHA256": params.get("pinSHA256") or "",
                "quic": params.get("quic") or ""
            }
        }
    except Exception:
        return None

def _base_config(outbounds):
    config = {
        "log": {"loglevel": "warning"},
        "version": {"min": "1.8.0"},
        "remarks": "Arista_Panel",
        "dns": {"servers": [
            "https://dns.google/dns-query",
            "https://cloudflare-dns.com/dns-query",
            {"address": "1.1.1.2", "domains": ["domain:ir", "geosite:category-ir"], "skipFallback": True, "tag": "domestic-dns"}
        ]},
        "fakedns": [{"ipPool": "198.18.0.0/15", "poolSize": 10000}],
        "inbounds": [{
            "port": 10808, "protocol": "socks",
            "settings": {"auth": "noauth", "udp": True, "userLevel": 8},
            "sniffing": {"destOverride": ["http", "tls", "fakedns"], "enabled": True, "routeOnly": False},
            "tag": "socks"
        }],
        "outbounds": outbounds,
        "policy": {
            "levels": {"8": {"connIdle": 300, "downlinkOnly": 1, "handshake": 4, "uplinkOnly": 1}},
            "system": {"statsOutboundUplink": True, "statsOutboundDownlink": True}
        },
        "routing": {"domainStrategy": "AsIs", "rules": [
            {"inboundTag": ["socks"], "outboundTag": "dns-out", "port": "53", "type": "field"},
            {"ip": ["geoip:private"], "outboundTag": "direct", "type": "field"},
            {"domain": ["geosite:private"], "outboundTag": "direct", "type": "field"},
            {"domain": ["domain:ir", "geosite:category-ir"], "outboundTag": "direct", "type": "field"},
            {"ip": ["geoip:ir"], "outboundTag": "direct", "type": "field"},
            {"inboundTag": ["domestic-dns"], "outboundTag": "direct", "type": "field"},
        ]}
    }


    proxy_tags = [
        outbound["tag"] for outbound in outbounds
        if str(outbound.get("tag", "")).startswith("proxy-")
    ]
    if proxy_tags:
        config["routing"]["balancers"] = [{
            "selector": ["proxy-"],
            "strategy": {"type": "leastPing"},
            "tag": "proxy-round"
        }]
        config["observatory"] = {
            "enableConcurrency": True,
            "probeInterval": "3m",
            "probeUrl": "https://www.gstatic.com/generate_204",
            "subjectSelector": ["proxy-"]
        }
        config["routing"]["rules"].append({
            "balancerTag": "proxy-round",
            "network": "tcp,udp",
            "type": "field"
        })
    else:
        config["routing"]["rules"].append({
            "outboundTag": "direct",
            "type": "field"
        })
    return config

def _tls_settings(sni, fingerprint, alpn):
    result = {"allowInsecure": False, "serverName": sni, "fingerprint": fingerprint}
    if alpn and str(alpn).lower() != "none":
        values = [item.strip() for item in str(alpn).split(",") if item.strip()]
        if values:
            result["alpn"] = values
    return result


def _convert_vless(parsed, index, settings):
    params = parsed["params"]
    user = parsed["user"]
    if not UUID_RE.fullmatch(user):
        return None
    cleanips = [item.strip() for item in str(_priority(settings, params, "cleanip", "cleanip") or "").split(",") if item.strip()]
    if any(not _valid_ip(item) for item in cleanips):
        return None
    server = cleanips[0] if cleanips else parsed["server"]
    if not _valid_host(server):
        return None
    domain_value = _priority(settings, params, "domain", "domain") or params.get("host") or ""
    host_value = _priority(settings, params, "domain", "host") or domain_value or parsed.get("transport", {}).get("host") or ""
    normalized_host = _host(host_value)
    if normalized_host and not _valid_host(normalized_host):
        return None
    sni_value = _priority(settings, params, "sni", "sni") or parsed.get("security", {}).get("sni") or host_value or parsed["server"]
    sni = _host(sni_value)
    if not sni or _valid_ip(sni):
        sni = _host(domain_value or host_value or parsed["server"] or "cloudflare.com")
    if not sni or _valid_ip(sni) or not _valid_host(sni):
        sni = "cloudflare.com"
    fp = str(_priority(settings, params, "fingerprint", "fp", "fingerprint") or parsed.get("security", {}).get("fingerprint") or "chrome").lower()
    if fp not in {"chrome", "firefox", "edge", "safari", "360", "qq", "ios", "android"}:
        fp = "chrome"
    network_raw = str(_priority(settings, params, "network", "type") or parsed.get("transport", {}).get("type") or "tcp").lower()
    network = network_raw if network_raw in NETWORKS else "tcp"
    tls_raw = str(_priority(settings, params, "tls", "security", "tls") or params.get("security") or "").lower()
    reality = bool(parsed.get("security", {}).get("reality")) or tls_raw == "reality"
    tls = reality or (tls_raw not in {"disabled", "false", "none", "off"} and (tls_raw in {"tls", "true", "on", "enabled"} or bool(parsed.get("security", {}).get("tls"))))
    if not tls:
        return None
    reality_network = {"tcp": "raw", "splithttp": "xhttp"}.get(network, network)
    if reality and reality_network not in {"raw", "grpc", "xhttp"}:
        return None
    port = _port(parsed["port"])
    if not port:
        return None
    name = parsed["fragment"] or "VLESS"
    flow = parsed.get("security", {}).get("flow") or params.get("flow", "")
    outbound = {
        "protocol": "vless", "tag": f"{name} #{index + 1}",
        "settings": {"vnext": [{"address": _host(server), "port": port, "users": [{"id": user.lower(), "encryption": "none", "flow": flow, "level": 8}]}]}
    }
    stream = {"network": reality_network if reality else network, "security": "reality" if reality else "tls"}
    alpn = _priority(settings, params, "alpn", "alpn") or parsed.get("security", {}).get("alpn")
    if reality:
        public_key = parsed.get("security", {}).get("publicKey") or params.get("pbk") or params.get("public-key") or params.get("publicKey") or ""
        short_id = parsed.get("security", {}).get("shortId") or params.get("sid") or params.get("short-id") or params.get("shortId") or ""
        if not re.fullmatch(r"[A-Za-z0-9_-]{43}", public_key):
            return None
        try:
            if len(base64.urlsafe_b64decode(public_key + "=")) != 32:
                return None
        except Exception:
            return None
        if short_id and (not re.fullmatch(r"[0-9a-fA-F]{2,16}", short_id) or len(short_id) % 2):
            return None
        stream["realitySettings"] = {
            "show": False, "publicKey": public_key, "shortId": short_id.lower(),
            "spiderX": "/", "serverName": sni, "fingerprint": fp
        }
        if alpn and str(alpn).lower() != "none":
            stream["realitySettings"]["alpn"] = [x.strip() for x in str(alpn).split(",") if x.strip()]
    else:
        stream["tlsSettings"] = _tls_settings(sni, fp, alpn)
    path_value = parsed.get("transport", {}).get("path") or params.get("path") or "/"
    if network == "ws":
        path = _path(path_value)
        if path is None:
            return None
        stream["wsSettings"] = {"path": path, "headers": {"Host": normalized_host or sni}}
        early = params.get("ed") or params.get("max-early-data")
        if early:
            try:
                early = int(early)
                if not 0 <= early <= 65535:
                    return None
                stream["wsSettings"]["maxEarlyData"] = early
                stream["wsSettings"]["earlyDataHeaderName"] = params.get("eh") or params.get("early-data-header-name") or "Sec-WebSocket-Protocol"
            except ValueError:
                return None
    elif network == "grpc":
        service = parsed.get("transport", {}).get("serviceName") or params.get("serviceName") or params.get("service-name") or "GunService"
        if not service.strip() or len(service) > 256:
            return None
        stream["grpcSettings"] = {"serviceName": service.strip()}
    elif reality and reality_network == "xhttp":
        path = _path(path_value)
        if path is None:
            return None
        stream["xhttpSettings"] = {"path": path, "host": normalized_host or sni, "mode": parsed.get("transport", {}).get("mode") or params.get("mode") or params.get("xhttp-mode") or "auto"}
    elif network in {"http", "h2"}:
        http_host = _host(host_value or sni)
        path = _path(path_value)
        if not _valid_host(http_host) or path is None:
            return None
        stream["httpSettings"] = {"host": [http_host], "path": path}
    fragment = _fragment(settings)
    if fragment:
        stream["fragment"] = fragment
    outbound["streamSettings"] = stream
    return outbound

def _convert_ss(parsed, index, settings):
    method = str(parsed.get("method") or "").strip().lower()
    password = parsed.get("password") or ""
    if method not in SS_METHODS or not password:
        return None
    cleanips = [item.strip() for item in str(settings.get("cleanip") or "").split(",") if item.strip()]
    if any(not _valid_ip(item) for item in cleanips):
        return None
    server = cleanips[0] if cleanips else parsed["server"]
    port = _port(parsed["port"])
    if not server or not port:
        return None
    name = parsed["fragment"] or "Shadowsocks"
    outbound = {
        "protocol": "shadowsocks", "tag": f"{name} #{index + 1}",
        "settings": {"servers": [{"address": server, "port": port, "method": method, "password": password, "level": 8}]}
    }
    if settings.get("fragment", {}).get("enabled"):
        outbound["streamSettings"] = {"network": "tcp", "sockopt": {"dialerProxy": "fragment"}}
    return outbound


def _convert_hysteria2(parsed, index, settings):
    params = parsed["params"]
    cleanips = [item.strip() for item in str(_priority(settings, params, "cleanip", "cleanip") or "").split(",") if item.strip()]
    if any(not _valid_ip(item) for item in cleanips):
        return None
    server = cleanips[0] if cleanips else parsed["server"]
    if not server:
        return None
    port = _port(parsed["port"])
    if not port:
        return None
    domain_value = _priority(settings, params, "domain", "domain") or ""
    host_value = _priority(settings, params, "domain", "host") or domain_value
    sni = _host(_priority(settings, params, "sni", "sni") or parsed.get("security", {}).get("sni") or host_value or domain_value or parsed["server"])
    fp = _priority(settings, params, "fingerprint", "fingerprint") or parsed.get("security", {}).get("fingerprint") or "chrome"
    stream = {
        "network": "hysteria", "security": "tls",
        "tlsSettings": {"allowInsecure": False, "serverName": sni}
    }
    if fp and str(fp).lower() != "none":
        stream["tlsSettings"]["fingerprint"] = fp
    alpn = _priority(settings, params, "alpn", "alpn") or parsed.get("security", {}).get("alpn")
    if alpn and str(alpn).lower() != "none":
        stream["tlsSettings"]["alpn"] = [x.strip() for x in str(alpn).split(",") if x.strip()]
    options = parsed.get("options", {})
    hy = {"version": 2, "auth": parsed["user"]}
    if options.get("obfs") and options.get("obfsPassword"):
        hy["obfs"] = options["obfs"]
        hy["obfsPassword"] = options["obfsPassword"]
    if params.get("up") or params.get("down"):
        hy["up"] = params.get("up") or "100 Mbps"
        hy["down"] = params.get("down") or "100 Mbps"
    if params.get("ports"):
        hy["ports"] = params["ports"]
    stream["hysteriaSettings"] = hy
    name = parsed["fragment"] or "Hysteria2"
    return {"protocol": "hysteria", "tag": f"{name} #{index + 1}", "settings": {"version": 2, "address": server, "port": port}, "streamSettings": stream}

def _convert_vmess(parsed, index, settings):
    data = parsed["data"]
    cleanip = _priority(settings, data, "cleanip", "add") or data.get("add") or ""
    cleanips = [item.strip() for item in str(cleanip).split(",") if item.strip()]
    if any(not _valid_ip(item) for item in cleanips):
        return None
    server = cleanips[0] if cleanips else data.get("add")
    if not server:
        return None
    port = _port(data.get("port"))
    if not port:
        return None
    host_value = _priority(settings, data, "domain", "host") or data.get("host") or ""
    sni_value = _priority(settings, data, "sni", "sni") or host_value or data.get("sni") or data.get("add") or ""
    sni = _host(sni_value)
    fp = _priority(settings, data, "fingerprint", "fp") or data.get("fp") or "chrome"
    network_raw = str(_priority(settings, data, "network", "net") or data.get("net") or "tcp").lower()
    network = network_raw if network_raw in NETWORKS else "tcp"
    tls_raw = str(_priority(settings, data, "tls", "tls") or data.get("tls") or "").lower()
    tls = tls_raw in {"tls", "true", "on", "enabled"} or (tls_raw not in {"disabled", "false", "none", "off"} and str(data.get("tls") or "").lower() == "tls")
    scy = str(data.get("scy") or "auto").lower()
    if scy not in {"auto", "aes-128-gcm", "chacha20-poly1305", "none", "zero"}:
        scy = "auto"
    name = data.get("ps") or "VMess"
    try:
        alter_id = int(data.get("aid") or 0)
    except (TypeError, ValueError):
        alter_id = 0
    outbound = {
        "protocol": "vmess", "tag": f"{name} #{index + 1}",
        "settings": {"vnext": [{"address": server, "port": port, "users": [{"id": str(data.get("id") or ""), "alterId": alter_id, "security": scy, "level": 8}]}]}
    }
    stream = {"network": network}
    if tls:
        stream["security"] = "tls"
        stream["tlsSettings"] = _tls_settings(sni, fp, data.get("alpn"))
    if network == "ws":
        path = _path(data.get("path") or "/")
        if path is None:
            return None
        stream["wsSettings"] = {"path": path, "headers": {"Host": _host(host_value or sni or server)}}
    elif network == "h2":
        path = _path(data.get("path") or "/")
        if path is None:
            return None
        stream["httpSettings"] = {"host": [_host(host_value or sni or server)], "path": path}
    elif network == "grpc":
        stream["grpcSettings"] = {"serviceName": str(data.get("path") or "GunService").strip() or "GunService"}
    fragment = _fragment(settings)
    if fragment:
        stream["fragment"] = fragment
    outbound["streamSettings"] = stream
    return outbound

def _convert_trojan(parsed, index, settings):
    params = parsed["params"]
    cleanips = [item.strip() for item in str(_priority(settings, params, "cleanip", "cleanip") or "").split(",") if item.strip()]
    if any(not _valid_ip(item) for item in cleanips):
        return None
    server = cleanips[0] if cleanips else parsed["server"]
    port = _port(parsed["port"])
    if not server or not port:
        return None
    domain = _priority(settings, params, "domain", "domain") or ""
    host_value = _priority(settings, params, "domain", "host") or domain
    sni = _host(_priority(settings, params, "sni", "sni") or parsed.get("security", {}).get("sni") or host_value or domain or parsed["server"])
    fp = _priority(settings, params, "fingerprint", "fp") or parsed.get("security", {}).get("fingerprint") or "chrome"
    alpn = _priority(settings, params, "alpn", "alpn") or parsed.get("security", {}).get("alpn")
    network_raw = str(_priority(settings, params, "network", "type") or parsed.get("transport", {}).get("type") or "tcp").lower()
    network = network_raw if network_raw in NETWORKS else "tcp"
    name = parsed["fragment"] or "Trojan"
    outbound = {
        "protocol": "trojan", "tag": f"{name} #{index + 1}",
        "settings": {"servers": [{"address": server, "port": port, "password": parsed["user"], "level": 8}]}
    }
    stream = {"network": network, "security": "tls", "tlsSettings": _tls_settings(sni, fp, alpn)}
    path_value = parsed.get("transport", {}).get("path") or parsed.get("path") or "/"
    if network == "ws":
        path = _path(path_value)
        if path is None:
            return None
        stream["wsSettings"] = {"path": path, "headers": {"Host": _host(host_value or sni or server)}}
    elif network == "grpc":
        service = parsed.get("transport", {}).get("serviceName") or params.get("serviceName") or params.get("service-name") or "GunService"
        if not service.strip() or len(service) > 256:
            return None
        stream["grpcSettings"] = {"serviceName": service.strip()}
    elif network in {"http", "h2"}:
        path = _path(path_value)
        http_host = _host(host_value or sni or server)
        if path is None or not http_host:
            return None
        stream["httpSettings"] = {"host": [http_host], "path": path}
    fragment = _fragment(settings)
    if fragment:
        stream["fragment"] = fragment
    outbound["streamSettings"] = stream
    return outbound

def generateV2RayCustomConfig(configs, settings=None, lineage=None):
    settings = settings or {}
    lineage = lineage or {}
    outbounds = []
    has_fragment = False
    converters = {
        "vless": _convert_vless, "ss": _convert_ss,
        "hysteria2": _convert_hysteria2, "vmess": _convert_vmess,
        "trojan": _convert_trojan
    }
    for index, config in enumerate(configs):
        parsed = _parse(config)
        if not parsed:
            continue
        converter = converters.get(parsed["protocol"])
        if not converter:
            continue
        try:
            outbound = converter(parsed, index, settings)
        except Exception:
            outbound = None
        if not outbound:
            continue
        metadata = lineage.get(str(config), {}) if isinstance(lineage, dict) else {}
        if metadata.get("source"):
            outbound["_source"] = str(metadata["source"])
        if metadata.get("sources"):
            outbound["_sources"] = [str(value) for value in metadata["sources"]]
        if not outbound["tag"].startswith("proxy-"):
            outbound["tag"] = "proxy-" + outbound["tag"]
        if settings.get("fragment", {}).get("enabled") and parsed["protocol"] != "hysteria2":
            has_fragment = True
        outbounds.append(outbound)
    if has_fragment:
        fragment = _fragment(settings) or {}
        fragment_outbound = {"protocol": "freedom", "tag": "fragment", "settings": {"fragment": {
            "packets": fragment.get("packets", "2-4"),
            "length": fragment.get("length", "80-150"),
            "interval": fragment.get("interval", "20-40")
        }}}
        if "sleep" in fragment:
            fragment_outbound["settings"]["fragment"]["sleep"] = fragment["sleep"]
        outbounds.append(fragment_outbound)
    outbounds.extend([
        {"protocol": "freedom", "tag": "direct", "settings": {}},
        {"protocol": "freedom", "tag": "dns-out", "settings": {}}
    ])
    config = _base_config(outbounds)
    if not any(str(item.get("tag", "")).startswith("proxy-") for item in outbounds):
        config["routing"]["rules"].append({"outboundTag": "direct", "type": "field"})
    return config

def read_source_configs(source, root="."):
    base = Path(root) / "configs.txt" / source
    configs = []
    for protocol in PROTOCOLS:
        path = base / f"{protocol}.txt"
        if path.is_file():
            configs.extend(line.strip() for line in path.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip() and not line.lstrip().startswith("#"))
    return configs


def generate_custom_outputs(root="."):
    root = Path(root)
    written = []
    for source in SOURCES:
        source_dir = root / "configs.txt" / source
        all_configs = read_source_configs(source, root)
        groups = {
            "All": all_configs,
            "vmess": [c for c in all_configs if _parse(c) and _parse(c)["protocol"] == "vmess"],
            "vless": [c for c in all_configs if _parse(c) and _parse(c)["protocol"] == "vless"],
            "trojan": [c for c in all_configs if _parse(c) and _parse(c)["protocol"] == "trojan"],
            "ss": [c for c in all_configs if _parse(c) and _parse(c)["protocol"] == "ss"],
            "hysteria2": [c for c in all_configs if _parse(c) and _parse(c)["protocol"] == "hysteria2"]
        }
        for name, configs in groups.items():
            output = generateV2RayCustomConfig(configs)
            destination = root / "Custom.json" / source / f"{name}.json"
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written.append(destination)
    return written


if __name__ == "__main__":
    files = generate_custom_outputs()
    print(f"Generated {len(files)} Custom JSON files.")
