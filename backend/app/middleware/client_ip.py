import ipaddress

from fastapi import Request

from app.core.config import TRUSTED_PROXY_IPS


def _ip_is_trusted(ip: str) -> bool:
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return False

    for trusted in TRUSTED_PROXY_IPS:
        try:
            if "/" in trusted:
                if address in ipaddress.ip_network(trusted, strict=False):
                    return True
            elif address == ipaddress.ip_address(trusted):
                return True
        except ValueError:
            continue

    return False


def get_client_ip(request: Request) -> str:
    peer_ip = request.client.host if request.client else ""
    forwarded_for = request.headers.get("x-forwarded-for")

    if forwarded_for and peer_ip and _ip_is_trusted(peer_ip):
        return forwarded_for.split(",")[0].strip()

    return peer_ip or "unknown"
