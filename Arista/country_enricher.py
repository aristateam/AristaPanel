# Adapted from multi-proxy-config-fetcher (MIT License); GeoIP fallback, discovery, caching and throttling retained.
import json
import os
import sys
import logging
import socket
import requests
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Optional, Tuple, List, Set
from collections import Counter
LOCATION_APIS = [
    "api.iplocation.net",
    "freeipapi.com",
    "ip-api.com",
    "ipapi.co",
]
try:
    from . import config_parser as parser
except ImportError:
    import config_parser as parser

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ConfigEnricher:
    DISABLE_AFTER_CONSECUTIVE_FAILURES = 5
    MAX_WORKERS = 20
    MAX_CONCURRENT_PER_DOMAIN = 2
    DEFAULT_RATE_LIMIT_COOLDOWN = 5.0

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9'
        }
        self.resolved_locations: Dict[str, Tuple[str, str]] = {}
        self.previous_locations: Dict[str, Tuple[str, str]] = {}
        self.location_apis = self._initialize_apis()
        self.successful_patterns: Dict[str, str] = {}
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.consecutive_failures: Dict[str, int] = {}
        self.disabled_domains: Set[str] = set()
        self.domain_cooldown_until: Dict[str, float] = {}
        self.cache_lock = threading.Lock()
        self.domain_semaphores: Dict[str, threading.Semaphore] = {
            api['domain']: threading.Semaphore(self.MAX_CONCURRENT_PER_DOMAIN)
            for api in self.location_apis
        }
        self.domain_discovery_locks: Dict[str, threading.Lock] = {
            api['domain']: threading.Lock()
            for api in self.location_apis
        }
        self.location_cache_file = os.environ.get(
            "ARISTA_COUNTRY_CACHE", "health/country_location_cache.json"
        )
        self._load_previous_locations()


    def _clean_domain(self, api_input: str) -> str:
        api_input = api_input.strip()
        for prefix in ['https://', 'http://']:
            if api_input.startswith(prefix):
                api_input = api_input[len(prefix):]
        api_input = api_input.rstrip('/')
        if '/' in api_input:
            api_input = api_input.split('/')[0]
        return api_input.lower()

    def _generate_url_patterns(self, domain: str, ip: str) -> List[str]:
        # Try the documented endpoint for each configured provider first.
        known_endpoints = {
            "api.iplocation.net": "https://api.iplocation.net/?ip={ip}",
            "freeipapi.com": "https://freeipapi.com/api/json/{ip}",
            "ip-api.com": "https://ip-api.com/json/{ip}?fields=status,message,country,countryCode",
            "ipapi.co": "https://ipapi.co/{ip}/json/"
        }

        patterns = []
        known_endpoint = known_endpoints.get(domain)
        if known_endpoint:
            patterns.append(known_endpoint.format(ip=ip))

        # Keep endpoint discovery as a compatibility fallback, but avoid the
        # previous 42 speculative URLs per provider and IP.
        fallback_templates = [
            "/{ip}/json",
            "/json/{ip}",
            "/api/{ip}",
            "/?ip={ip}"
        ]
        for template in fallback_templates:
            candidate = f"https://{domain}{template.format(ip=ip)}"
            if candidate not in patterns:
                patterns.append(candidate)

        return patterns

    def _extract_country_data(self, data: dict) -> Tuple[str, str]:
        if not isinstance(data, dict):
            return '', ''
        
        data_flat = {}
        for key, value in data.items():
            if value is not None:
                data_flat[key.lower()] = value
        
        status_indicators = data_flat.get('status', '').lower()
        if status_indicators in ['fail', 'error', 'failed']:
            return '', ''
        
        if data_flat.get('error') or data_flat.get('error_message'):
            return '', ''
        
        response_code = str(data_flat.get('response_code', ''))
        if response_code and response_code != '200':
            return '', ''
        
        country_code = ''
        country_name = ''
        
        code_fields = [
            'countrycode', 'country_code', 'country_code2', 
            'country_iso_code', 'iso_code', 'cc', 'code', 
            'country_iso', 'iso', 'countryisocode', 'cca2'
        ]
        
        for field in code_fields:
            if field in data_flat:
                value = str(data_flat[field]).strip().upper()
                if value and len(value) == 2 and value.isalpha():
                    country_code = value.lower()
                    break
        
        name_fields = [
            'country', 'country_name', 'countryname', 'name', 
            'country_long', 'countrylong', 'full_country_name'
        ]
        
        for field in name_fields:
            if field in data_flat:
                value = str(data_flat[field]).strip()
                if value and len(value) > 2 and not value.isdigit():
                    country_name = value
                    break
        
        return country_code, country_name

    def _initialize_apis(self) -> List[Dict[str, str]]:
        apis = []
        for api_input in LOCATION_APIS:
            try:
                domain = self._clean_domain(api_input)
                if domain:
                    apis.append({
                        'domain': domain,
                        'original': api_input
                    })
                    logger.info(f"Registered API: {domain}")
            except Exception as e:
                logger.warning(f"Failed to register '{api_input}': {e}")
        
        if not apis:
            logger.error("No location APIs configured!")
        
        return apis

    def _test_url(self, url: str, retries: int = 2) -> Tuple[Optional[dict], Optional[float]]:
        for attempt in range(retries):
            try:
                response = self.session.get(
                    url, 
                    timeout=5, 
                    allow_redirects=True
                )

                if response.status_code == 429:
                    retry_header = response.headers.get('Retry-After') or response.headers.get('X-Ttl')
                    try:
                        wait_seconds = float(retry_header) if retry_header else self.DEFAULT_RATE_LIMIT_COOLDOWN
                    except ValueError:
                        wait_seconds = self.DEFAULT_RATE_LIMIT_COOLDOWN
                    return None, wait_seconds

                if response.status_code == 200:
                    content_type = response.headers.get('content-type', '').lower()
                    
                    if 'json' in content_type or 'application/json' in content_type:
                        try:
                            return response.json(), None
                        except json.JSONDecodeError:
                            pass
                    else:
                        try:
                            return response.json(), None
                        except:
                            pass
            except requests.exceptions.Timeout:
                logger.debug(f"Timeout for {url} (attempt {attempt + 1}/{retries})")
                if attempt < retries - 1:
                    time.sleep(0.5)
            except requests.exceptions.RequestException as e:
                logger.debug(f"Request error for {url}: {e}")
                break
            except Exception as e:
                logger.debug(f"Unexpected error for {url}: {e}")
                break
        
        return None, None

    def _query_cached_pattern(self, domain: str, ip: str, cached_pattern: str, semaphore) -> Tuple[str, str]:
        url = cached_pattern.format(ip=ip)
        if semaphore:
            with semaphore:
                data, retry_after = self._test_url(url)
        else:
            data, retry_after = self._test_url(url)

        if retry_after is not None:
            with self.cache_lock:
                self.domain_cooldown_until[domain] = time.time() + retry_after
            logger.debug(f"{domain} rate-limited, cooling down for {retry_after}s")
            return '', ''

        if data:
            country_code, country_name = self._extract_country_data(data)
            if country_code and country_name:
                with self.cache_lock:
                    self.consecutive_failures[domain] = 0
                return country_code, country_name

        with self.cache_lock:
            self.consecutive_failures[domain] = self.consecutive_failures.get(domain, 0) + 1
            if self.consecutive_failures[domain] >= self.DISABLE_AFTER_CONSECUTIVE_FAILURES \
                    and domain not in self.disabled_domains:
                logger.warning(
                    f"Disabling {domain} after {self.consecutive_failures[domain]} consecutive failed lookups"
                )
                self.disabled_domains.add(domain)
        logger.debug(f"Failed: {domain} - known-good pattern failed for this address")
        return '', ''

    def _discover_and_query(self, domain: str, ip: str, semaphore) -> Tuple[str, str]:
        url_patterns = self._generate_url_patterns(domain, ip)

        for url in url_patterns:
            if semaphore:
                with semaphore:
                    data, retry_after = self._test_url(url, retries=1)
            else:
                data, retry_after = self._test_url(url, retries=1)

            if retry_after is not None:
                with self.cache_lock:
                    self.domain_cooldown_until[domain] = time.time() + retry_after
                logger.debug(f"{domain} rate-limited during discovery, cooling down for {retry_after}s")
                return '', ''

            if data:
                country_code, country_name = self._extract_country_data(data)

                if country_code and country_name and len(country_code) == 2:
                    template = url.replace(ip, '{ip}')
                    with self.cache_lock:
                        self.successful_patterns[domain] = template
                        self.consecutive_failures[domain] = 0
                    logger.debug(f"Success: {domain} -> {template}")
                    return country_code, country_name

        with self.cache_lock:
            self.consecutive_failures[domain] = self.consecutive_failures.get(domain, 0) + 1
            if self.consecutive_failures[domain] >= self.DISABLE_AFTER_CONSECUTIVE_FAILURES \
                    and domain not in self.disabled_domains:
                logger.warning(
                    f"Disabling {domain} after {self.consecutive_failures[domain]} consecutive failed lookups"
                )
                self.disabled_domains.add(domain)
        logger.debug(f"Failed: {domain} - no working pattern for this address")
        return '', ''

    def get_location_from_api(self, ip: str, api_config: dict) -> Tuple[str, str]:
        domain = api_config['domain']
        semaphore = self.domain_semaphores.get(domain)

        with self.cache_lock:
            if domain in self.disabled_domains:
                return '', ''
            if time.time() < self.domain_cooldown_until.get(domain, 0):
                return '', ''
            cached_pattern = self.successful_patterns.get(domain)

        if cached_pattern:
            return self._query_cached_pattern(domain, ip, cached_pattern, semaphore)

        discovery_lock = self.domain_discovery_locks.get(domain)
        if discovery_lock is None:
            return self._discover_and_query(domain, ip, semaphore)

        with discovery_lock:
            with self.cache_lock:
                if domain in self.disabled_domains or time.time() < self.domain_cooldown_until.get(domain, 0):
                    return '', ''
                cached_pattern = self.successful_patterns.get(domain)

            if cached_pattern:
                return self._query_cached_pattern(domain, ip, cached_pattern, semaphore)

            return self._discover_and_query(domain, ip, semaphore)

    def get_location(self, address: str) -> tuple:
        with self.cache_lock:
            if address in self.resolved_locations:
                return self.resolved_locations[address]

        try:
            ip = socket.gethostbyname(address)
        except socket.gaierror as e:
            logger.warning(f"Cannot resolve: {address} - {e}")
            previous = self.previous_locations.get(address)
            result = tuple(previous) if previous else ("", "")
            with self.cache_lock:
                self.resolved_locations[address] = result
            return result

        answers: List[Tuple[int, str, str]] = []
        active_apis = [
            (idx, api_config)
            for idx, api_config in enumerate(self.location_apis)
            if api_config['domain'] not in self.disabled_domains
        ]

        # Query providers concurrently while retaining the existing consensus
        # selection and per-domain rate/concurrency protections.
        if active_apis:
            with ThreadPoolExecutor(max_workers=min(4, len(active_apis))) as executor:
                results = executor.map(
                    lambda item: (
                        item[0],
                        self.get_location_from_api(ip, item[1])
                    ),
                    active_apis
                )
                for idx, (country_code, country) in results:
                    if country_code and country and len(country_code) == 2:
                        answers.append((idx, country_code, country))

        if answers:
            counts = Counter(code for _, code, _ in answers)
            top_count = max(counts.values())
            top_codes = {code for code, count in counts.items() if count == top_count}
            best = min((a for a in answers if a[1] in top_codes), key=lambda a: a[0])
            chosen_code, country_name = best[1], best[2]

            try:
                flag = ''.join(chr(0x1F1E6 + ord(c.upper()) - ord('A')) for c in chosen_code)
            except Exception:
                flag = "🏳️"

            result = (flag, country_name)
            with self.cache_lock:
                self.resolved_locations[address] = result
            logger.debug(
                f"{address} -> {flag} {country_name} (agreement {counts[chosen_code]}/{len(answers)})"
            )
            return result

        previous = self.previous_locations.get(address)
        if previous:
            logger.info(f"No geolocation API answered for {address} this run; keeping previous result")
            result = tuple(previous)
            with self.cache_lock:
                self.resolved_locations[address] = result
            return result

        logger.warning(f"Location unknown for {address}")
        result = ("", "")
        with self.cache_lock:
            self.resolved_locations[address] = result
        return result


    def _load_previous_locations(self):
        try:
            with open(self.location_cache_file, "r", encoding="utf-8") as handle:
                raw = json.load(handle)
            if isinstance(raw, dict):
                for address, value in raw.items():
                    if isinstance(value, (list, tuple)) and len(value) >= 2:
                        flag, country = str(value[0] or ""), str(value[1] or "")
                        if flag and country and country.lower() != "unknown":
                            self.previous_locations[address] = (flag, country)
        except FileNotFoundError:
            pass
        except Exception as exc:
            logger.warning("Could not load country cache: %s", exc)

    def _save_location_cache(self):
        merged = dict(self.previous_locations)
        merged.update({
            address: tuple(value)
            for address, value in self.resolved_locations.items()
            if value and value[0] and value[1] and value[1].lower() != "unknown"
        })
        try:
            os.makedirs(os.path.dirname(self.location_cache_file) or ".", exist_ok=True)
            temp_path = self.location_cache_file + ".tmp"
            with open(temp_path, "w", encoding="utf-8") as handle:
                json.dump({k: list(v) for k, v in merged.items()}, handle, ensure_ascii=False, indent=2)
            os.replace(temp_path, self.location_cache_file)
        except Exception as exc:
            logger.warning("Could not save country cache: %s", exc)

    @staticmethod
    def _extract_address(config: str) -> str:
        try:
            address = parser.extract_address(config)
            if address:
                return str(address).strip()
        except Exception:
            pass
        if isinstance(config, str) and config.lower().startswith("hysteria://"):
            from urllib.parse import urlsplit
            try:
                return urlsplit(config.split("#", 1)[0]).hostname or ""
            except ValueError:
                return ""
        return ""

    @staticmethod
    def _append_country(config: str, flag: str, country: str) -> str:
        import base64
        from urllib.parse import quote, unquote

        country_code = ''.join(
            chr(ord(char) - 0x1F1E6 + ord('A'))
            for char in flag
            if 0x1F1E6 <= ord(char) <= 0x1F1FF
        )
        if len(country_code) != 2:
            return config
        country_code = country_code.lower()

        def source_tag(value: str) -> str:
            value = unquote(str(value or '')).strip().lower()
            if value.startswith(('@aristapanel', '#@aristapanel', 't.me: @aristapanel')):
                return '#@aristapanel'
            if value.startswith(('arista', '#arista')):
                return '#arista'
            return ''

        if config.lower().startswith("vmess://"):
            try:
                payload = config.split("://", 1)[1].strip()
                payload += "=" * (-len(payload) % 4)
                data = json.loads(base64.urlsafe_b64decode(payload).decode("utf-8"))
                if not isinstance(data, dict):
                    return config
                tag = source_tag(data.get("ps"))
                if not tag:
                    return config
                new_name = f"{tag}{flag}{country_code}"
                if data.get("ps") == new_name:
                    return config
                data["ps"] = new_name
                encoded = base64.urlsafe_b64encode(
                    json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                ).decode("ascii").rstrip("=")
                return "vmess://" + encoded
            except Exception:
                return config

        base, sep, fragment = config.partition("#")
        if not sep:
            return config
        tag = source_tag(fragment)
        if not tag:
            return config
        new_name = f"{tag.lstrip(chr(35))}{flag}{country_code}"
        if unquote(fragment) == new_name:
            return config
        return base + "#" + quote(new_name, safe="!()*+,;=:@/?-._~")

    def enrich_configs(self, configs: List[str]) -> List[str]:
        if not configs:
            return list(configs)
        addresses = {
            address for config in configs
            if (address := self._extract_address(config))
        }
        if addresses:
            total = len(addresses)
            started = time.monotonic()
            completed = 0
            progress_lock = threading.Lock()
            logger.info(
                "Resolving country data for %s unique addresses with %s workers",
                total,
                min(self.MAX_WORKERS, total)
            )

            def resolve_with_progress(address):
                nonlocal completed
                result = self.get_location(address)
                with progress_lock:
                    completed += 1
                    if completed % 25 == 0 or completed == total:
                        logger.info(
                            "GeoIP progress: %s/%s addresses (%.1fs)",
                            completed,
                            total,
                            time.monotonic() - started
                        )
                return result

            with ThreadPoolExecutor(max_workers=min(self.MAX_WORKERS, total)) as executor:
                list(executor.map(resolve_with_progress, addresses))

            logger.info(
                "GeoIP enrichment completed: %s addresses in %.1fs",
                total,
                time.monotonic() - started
            )
        self._save_location_cache()
        enriched = []
        for config in configs:
            address = self._extract_address(config)
            location = self.resolved_locations.get(address) or self.previous_locations.get(address)
            if location and len(location) >= 2 and location[0] and location[1] and location[1].lower() != "unknown":
                enriched.append(self._append_country(config, location[0], location[1]))
            else:
                enriched.append(config)
        return enriched

    def process_configs(self, input_file: str, output_file: str):
        if os.path.exists(output_file):
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    raw_previous = json.load(f)
                for key, value in raw_previous.items():
                    if isinstance(value, (list, tuple)) and len(value) >= 2 and value[1] and value[1] != 'Unknown':
                        self.previous_locations[key] = (value[0], value[1])
                logger.info(f"Loaded {len(self.previous_locations)} previous location entries as a fallback")
            except Exception as e:
                logger.warning(f"Could not load previous {output_file} for fallback: {e}")

        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except FileNotFoundError:
            logger.error(f"{input_file} not found!")
            return
        except Exception as e:
            logger.error(f"Error reading {input_file}: {e}")
            return

        configs = []
        for line in lines:
            line = line.strip()
            if not line.startswith('//') and line:
                configs.append(line)

        unique_addresses = set()
        for config in configs:
            address = parser.extract_address(config)
            if address:
                unique_addresses.add(address)

        logger.info(f"Found {len(unique_addresses)} unique server addresses")

        total = len(unique_addresses)
        completed = 0
        progress_lock = threading.Lock()

        def _process(address: str):
            nonlocal completed
            try:
                self.get_location(address)
            except Exception as e:
                logger.warning(f"Error processing {address}: {e}")
            with progress_lock:
                completed += 1
                if completed % 50 == 0 or completed == total:
                    logger.info(f"Progress: {completed}/{total} addresses processed")

        with ThreadPoolExecutor(max_workers=self.MAX_WORKERS) as executor:
            futures = [executor.submit(_process, address) for address in unique_addresses]
            for future in as_completed(futures):
                future.result()

        cache_dict = {}
        for key, value in self.resolved_locations.items():
            cache_dict[key] = list(value)

        try:
            os.makedirs(os.path.dirname(output_file) or '.', exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(cache_dict, f, indent=2, ensure_ascii=False)
            logger.info(f"Successfully saved {len(cache_dict)} location entries to {output_file}")
        except IOError as e:
            logger.error(f"Failed to write output file: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python enrich_configs.py <input.txt> <output.json>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]

    enricher = ConfigEnricher()
    enricher.process_configs(input_file, output_file)

if __name__ == '__main__':
    main()