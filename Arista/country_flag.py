"""Country and flag enrichment for proxy configuration tags.

The module is intentionally independent from the source extractors and generators.
Unknown locations leave the original configuration untouched.
"""
import base64
import ipaddress
import json
import re
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, unquote, urlsplit

import requests


_CACHE = {}
_CACHE_LOCK = threading.Lock()
_CACHE_LIMIT = 20000
_TIMEOUT = 4
_MAX_WORKERS = 16

_COUNTRY_APIS = (
    "https://api.iplocation.net/?ip={ip}",
    "https://free.freeipapi.com/api/json/{ip}",
    "http://ip-api.com/json/{ip}?fields=status,country,countryCode",
    "https://ipapi.co/{ip}/json/",
)


def _country_flag(country_code):
    code = str(country_code or "").strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", code):
        return ""
    return "".join(chr(0x1F1E6 + ord(char) - ord("A")) for char in code)


def _decode_vmess(config):
    try:
        payload = config.split("://", 1)[1].strip()
        payload += "=" * (-len(payload) % 4)
        value = json.loads(base64.urlsafe_b64decode(payload).decode("utf-8"))
        return value if isinstance(value, dict) else None
    except (ValueError, TypeError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def _server_address(config):
    if not isinstance(config, str):
        return ""
    value = config.strip()
    if value.lower().startswith("vmess://"):
        data = _decode_vmess(value)
        return str(data.get("add") or "").strip() if data else ""

    base = value.split("#", 1)[0]
    try:
        parsed = urlsplit(base)
        if parsed.scheme.lower() == "ss":
            # SIP002 links expose the server after @; legacy links encode the
            # complete method:password@server:port payload as base64.
            if "@" in base.split("://", 1)[1]:
                return parsed.hostname.strip("[]") if parsed.hostname else ""
            payload = base.split("://", 1)[1]
            payload += "=" * (-len(payload) % 4)
            decoded = base64.urlsafe_b64decode(payload).decode("utf-8")
            if "@" in decoded:
                authority = decoded.rsplit("@", 1)[1]
                return urlsplit("ss://" + authority).hostname or ""
            return ""
        if parsed.hostname:
            return parsed.hostname.strip("[]")
    except (ValueError, TypeError, UnicodeDecodeError):
        return ""
    return ""


def _resolve_ip(address):
    try:
        return str(ipaddress.ip_address(address))
    except ValueError:
        pass

    try:
        results = socket.getaddrinfo(address, None, type=socket.SOCK_STREAM)
    except (OSError, socket.gaierror):
        return ""

    # Prefer IPv4 for broad compatibility with the free geolocation endpoints.
    for family, _, _, _, sockaddr in results:
        if family == socket.AF_INET:
            return sockaddr[0]
    return results[0][4][0] if results else ""


def _parse_location(data, provider):
    if not isinstance(data, dict):
        return None

    if provider == "ip-api":
        if data.get("status") != "success":
            return None
        code = data.get("countryCode")
        name = data.get("country")
    else:
        code = (
            data.get("country_code2")
            or data.get("countryCode")
            or data.get("country_code")
            or data.get("countryCode2")
        )
        name = (
            data.get("country_name")
            or data.get("countryName")
            or data.get("country")
        )

    code = str(code or "").strip().upper()
    name = str(name or "").strip()
    if not re.fullmatch(r"[A-Z]{2}", code) or not name:
        return None
    flag = _country_flag(code)
    return (flag, name) if flag else None


def _lookup_country(ip):
    with _CACHE_LOCK:
        if ip in _CACHE:
            return _CACHE[ip]

    for endpoint in _COUNTRY_APIS:
        provider = "ip-api" if "ip-api.com" in endpoint else "other"
        try:
            response = requests.get(endpoint.format(ip=ip), timeout=_TIMEOUT)
            response.raise_for_status()
            location = _parse_location(response.json(), provider)
            if location:
                with _CACHE_LOCK:
                    if len(_CACHE) >= _CACHE_LIMIT:
                        _CACHE.pop(next(iter(_CACHE)))
                    _CACHE[ip] = location
                return location
        except (requests.RequestException, ValueError, TypeError):
            continue

    with _CACHE_LOCK:
        if len(_CACHE) < _CACHE_LIMIT:
            _CACHE[ip] = None
    return None


def _append_tag(config, flag, country):
    suffix = f"{flag} {country}"
    if config.lower().startswith("vmess://"):
        data = _decode_vmess(config)
        if not data:
            return config
        old_tag = str(data.get("ps") or "")
        if old_tag.endswith(suffix):
            return config
        data["ps"] = f"{old_tag} {suffix}".strip()
        encoded = base64.urlsafe_b64encode(
            json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).decode("ascii").rstrip("=")
        return "vmess://" + encoded

    base, separator, fragment = config.partition("#")
    old_tag = unquote(fragment) if separator else ""
    if old_tag.endswith(suffix):
        return config
    new_tag = f"{old_tag} {suffix}".strip()
    # Keep the original URI (including query ordering and credentials) intact.
    return base + "#" + quote(new_tag, safe="!$&'()*+,;=:@/?-._~")


def _enrich_one(config):
    address = _server_address(config)
    if not address:
        return config
    ip = _resolve_ip(address)
    if not ip:
        return config
    location = _lookup_country(ip)
    if not location:
        return config
    try:
        return _append_tag(config, *location)
    except (ValueError, TypeError, UnicodeError):
        return config


def enrich_configs_with_country(configs):
    """Append a country flag/name to each known config tag, preserving order."""
    if not configs:
        return configs
    items = list(configs)
    with ThreadPoolExecutor(max_workers=_MAX_WORKERS) as executor:
        return list(executor.map(_enrich_one, items))


__all__ = ["enrich_configs_with_country"]
