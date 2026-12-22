from __future__ import annotations

import ipaddress
import os
import socket


def _is_lan_ipv4(value: str) -> bool:
    try:
        address = ipaddress.IPv4Address(str(value).strip())
    except ipaddress.AddressValueError:
        return False
    return any(address in network for network in (
        ipaddress.ip_network("10.0.0.0/8"),
        ipaddress.ip_network("172.16.0.0/12"),
        ipaddress.ip_network("192.168.0.0/16"),
    ))


def _windows_lan_ipv4_candidates() -> list[str]:
    """Prefer an active Wi-Fi/Ethernet adapter without spawning a shell."""
    if os.name != "nt":
        return []
    try:
        import ctypes
        from ctypes import wintypes

        class SocketAddress(ctypes.Structure):
            _fields_ = [("sockaddr", ctypes.c_void_p), ("length", ctypes.c_int)]

        class UnicastAddress(ctypes.Structure):
            pass

        UnicastAddress._fields_ = [
            ("length", wintypes.ULONG), ("flags", wintypes.ULONG),
            ("next", ctypes.POINTER(UnicastAddress)), ("address", SocketAddress),
        ]

        class AdapterAddress(ctypes.Structure):
            pass

        AdapterAddress._fields_ = [
            ("length", wintypes.ULONG), ("if_index", wintypes.DWORD),
            ("next", ctypes.POINTER(AdapterAddress)), ("adapter_name", ctypes.c_char_p),
            ("first_unicast", ctypes.POINTER(UnicastAddress)),
            ("first_anycast", ctypes.c_void_p), ("first_multicast", ctypes.c_void_p),
            ("first_dns", ctypes.c_void_p), ("dns_suffix", ctypes.c_wchar_p),
            ("description", ctypes.c_wchar_p), ("friendly_name", ctypes.c_wchar_p),
            ("physical_address", ctypes.c_ubyte * 8),
            ("physical_address_length", wintypes.DWORD), ("flags", wintypes.DWORD),
            ("mtu", wintypes.DWORD), ("if_type", wintypes.DWORD),
            ("oper_status", wintypes.DWORD),
        ]

        api = ctypes.WinDLL("iphlpapi.dll").GetAdaptersAddresses
        api.argtypes = [wintypes.ULONG, wintypes.ULONG, ctypes.c_void_p,
                        ctypes.POINTER(AdapterAddress), ctypes.POINTER(wintypes.ULONG)]
        api.restype = wintypes.ULONG
        size = wintypes.ULONG(15000)
        for _ in range(3):
            buffer = ctypes.create_string_buffer(size.value)
            first = ctypes.cast(buffer, ctypes.POINTER(AdapterAddress))
            status = api(2, 0x2 | 0x4 | 0x8, None, first, ctypes.byref(size))
            if status == 0:
                break
            if status != 111:
                return []
        else:
            return []

        candidates: list[tuple[int, str]] = []
        adapter = first
        while adapter:
            row = adapter.contents
            name = str(row.friendly_name or "").lower()
            score = 120 if row.if_type == 71 else 90 if row.if_type == 6 else 20
            if row.oper_status == 1:
                score += 25
            if any(tag in name for tag in ("vpn", "virtual", "tunnel", "bluetooth",
                                           "hyper-v", "vmware", "meta", "wsl")):
                score -= 100
            unicast = row.first_unicast
            while unicast:
                address = unicast.contents.address
                if address.sockaddr and address.length >= 16:
                    raw = ctypes.string_at(address.sockaddr, address.length)
                    if int.from_bytes(raw[:2], byteorder="little") == 2:
                        ip = socket.inet_ntoa(raw[4:8])
                        if _is_lan_ipv4(ip):
                            candidates.append((score, ip))
                unicast = unicast.contents.next
            adapter = row.next
        output: list[str] = []
        for _, address in sorted(candidates, reverse=True):
            if address not in output:
                output.append(address)
        return output
    except (AttributeError, OSError, TypeError, ValueError):
        return []


def get_lan_ipv4() -> str:
    candidates = _windows_lan_ipv4_candidates()
    if candidates:
        return candidates[0]
    fallback: list[str] = []
    try:
        for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            address = item[4][0]
            if _is_lan_ipv4(address) and address not in fallback:
                fallback.append(address)
    except OSError:
        pass
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as route:
            route.connect(("8.8.8.8", 80))
            address = route.getsockname()[0]
            if _is_lan_ipv4(address) and address not in fallback:
                fallback.append(address)
    except OSError:
        pass
    fallback.sort(key=lambda address: (0 if address.startswith("192.168.") else
                                       1 if address.startswith("10.") else 2))
    return fallback[0] if fallback else ""
