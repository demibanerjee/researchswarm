"""Conservative HTTPS transport. Exact URL admission, no redirects or retries."""
import http.client
import ipaddress
import socket
import ssl
from urllib.parse import urlsplit
from engine.sources.admission import admitted
from engine.sources.adapters import MAX_BYTES

class Budget:
    def __init__(self, limit):
        if limit < 0:
            raise ValueError("Negative budget")
        self.limit, self.spent = limit, 0
    def charge(self):
        if self.spent >= self.limit:
            raise RuntimeError("Request budget exhausted")
        self.spent += 1

class PinnedHTTPS(http.client.HTTPSConnection):
    def connect(self):
        addresses = socket.getaddrinfo(self.host, 443, type=socket.SOCK_STREAM)
        ips = [a[4][0] for a in addresses]
        if not ips or any(not ipaddress.ip_address(i).is_global for i in ips):
            raise ValueError("Non-public DNS target")
        sock = socket.create_connection((ips[0], 443), self.timeout)
        try:
            self.sock = ssl.create_default_context().wrap_socket(sock, server_hostname=self.host)
        except Exception:
            sock.close()
            raise

def fetch(source, url, budget, timeout=10):
    if not admitted(source, url):
        raise PermissionError("Source not approved")
    p = urlsplit(url)
    budget.charge()
    conn = PinnedHTTPS(p.hostname, 443, timeout=timeout)
    try:
        conn.request("GET", (p.path or "/") + ("?" + p.query if p.query else ""), headers={"User-Agent":"ResearchSwarm/0.1", "Accept":"application/feed+json, application/rss+xml, application/atom+xml, application/json, text/html, application/xml, text/plain"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError("HTTP status " + str(response.status))
        if response.getheader("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("Unsupported content encoding")
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("Response too large")
        return body
    finally:
        conn.close()
