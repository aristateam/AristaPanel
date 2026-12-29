"""Xray-only test settings adapted for AristaPanel."""
class ProxyConfig:
    ENABLE_XRAY_TESTER = True
    XRAY_PATH = "/usr/local/bin/xray"
    XRAY_TESTER_MAX_WORKERS = 24
    XRAY_TESTER_TIMEOUT_SECONDS = 5
    XRAY_TESTER_URLS = [
        "https://www.youtube.com/generate_204",
        "https://www.gstatic.com/generate_204",
        "https://cp.cloudflare.com",
    ]
    XRAY_TESTER_ROUNDS = 3
    XRAY_TESTER_BATCH_SIZE = 200
