import asyncio
import socket
import time
from urllib.parse import urlparse

import httpx


async def validate_public_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Разрешены только HTTP и HTTPS URL")
    if not parsed.hostname:
        raise ValueError("Некорректный URL")
    if parsed.username or parsed.password:
        raise ValueError("URL не должен содержать имя пользователя или пароль")

    loop = asyncio.get_running_loop()
    try:
        addresses = await loop.run_in_executor(None, socket.getaddrinfo, parsed.hostname, None)
    except socket.gaierror as exc:
        raise ValueError("Имя хоста не найдено") from exc

    private_ranges = ("10.", "192.168.", "127.", "169.254.", "172.16.", "172.17.", "172.18.", "172.19.", "172.20.", "172.21.", "172.22.", "172.23.", "172.24.", "172.25.", "172.26.", "172.27.", "172.28.", "172.29.", "172.30.", "172.31.")
    for address in addresses:
        ip = address[4][0]
        if ip.startswith(private_ranges) or ip == "::1" or ip.startswith("fc") or ip.startswith("fe80"):
            raise ValueError("Внутренние и локальные адреса недоступны")
    return url


async def check_url(url: str, timeout: float = 5.0) -> dict:
    started = time.perf_counter()
    try:
        async with httpx.AsyncClient(follow_redirects=False, timeout=timeout) as client:
            response = await client.get(url)
        latency = round((time.perf_counter() - started) * 1000, 2)
        return {
            "url": url,
            "status_code": response.status_code,
            "online": 200 <= response.status_code < 400,
            "latency_ms": latency,
            "error": None,
        }
    except Exception as exc:
        latency = round((time.perf_counter() - started) * 1000, 2)
        return {
            "url": url,
            "status_code": None,
            "online": False,
            "latency_ms": latency,
            "error": type(exc).__name__,
        }
