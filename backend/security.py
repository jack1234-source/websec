import ipaddress
import socket
from urllib.parse import urlparse, urlunparse

def normalize_and_validate_url(raw_url: str) -> str:
    raw_url = raw_url.strip()
    if not raw_url:
        raise ValueError("Enter a website URL.")

    if "://" not in raw_url:
        raw_url = "https://" + raw_url

    parsed = urlparse(raw_url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")
    if not parsed.hostname:
        raise ValueError("Enter a valid hostname.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing usernames or passwords are not allowed.")

    host = parsed.hostname.rstrip(".").lower()
    if host == "localhost" or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError("Local and private network destinations are not allowed.")

    try:
        port = parsed.port
    except ValueError:
        raise ValueError("Invalid port.")

    if port is not None and port not in (80, 443):
        raise ValueError("Only standard HTTP (80) and HTTPS (443) ports are allowed.")

    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(host, port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)}
    except socket.gaierror:
        raise ValueError("The hostname could not be resolved.")

    if not addresses:
        raise ValueError("The hostname has no valid IP address.")

    for address in addresses:
        ip = ipaddress.ip_address(address)
        if not ip.is_global:
            raise ValueError("Scanning private, local, or reserved IP addresses is not allowed.")

    # Drop fragments; retain path and query.
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path or "/", parsed.params, parsed.query, ""))

def validate_redirect_url(url: str) -> str:
    return normalize_and_validate_url(url)
