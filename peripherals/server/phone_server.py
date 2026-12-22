from __future__ import annotations

import json
import mimetypes
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from peripherals.network import get_lan_ipv4


class PhoneMouseServer:
    """On-demand, same-origin HTTP surface for the paired phone touchpad."""

    PREFERRED_PORT = 8767

    def __init__(self, controller: Any, web_root: Path) -> None:
        self.controller = controller
        self.web_root = web_root.resolve()
        self._lock = threading.RLock()
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.port = 0
        self.ip = ""

    def start(self) -> dict[str, Any]:
        with self._lock:
            if self._server:
                return self.snapshot()
            server = self._make_server(self.PREFERRED_PORT)
            if server is None:
                server = self._make_server(0)
            if server is None:
                raise OSError("Could not start the phone mouse web server.")
            self._server = server
            self.port = int(server.server_address[1])
            self.ip = get_lan_ipv4()
            self._thread = threading.Thread(target=server.serve_forever,
                                            name="MechAbodePeripheralsPhoneServer",
                                            daemon=True)
            self._thread.start()
            return self.snapshot()

    def _make_server(self, port: int) -> ThreadingHTTPServer | None:
        owner = self

        class Handler(BaseHTTPRequestHandler):
            server_version = "MechAbodePeripherals/1.0"
            protocol_version = "HTTP/1.1"

            def log_message(self, _format: str, *_args: Any) -> None:
                return

            def _headers(self, status: int, content_type: str, length: int) -> None:
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(length))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Referrer-Policy", "no-referrer")
                self.send_header("Cross-Origin-Resource-Policy", "same-origin")
                self.send_header("Content-Security-Policy",
                                 "default-src 'self'; img-src 'self' data:; "
                                 "style-src 'self'; script-src 'self'; connect-src 'self'; "
                                 "base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
                self.end_headers()

            def _send_json(self, body: dict[str, Any], status: int = 200) -> None:
                encoded = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                self._headers(status, "application/json; charset=utf-8", len(encoded))
                try:
                    self.wfile.write(encoded)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass

            def _send_file(self, filename: str, content_type: str) -> None:
                path = (owner.web_root / filename).resolve()
                if owner.web_root not in path.parents or not path.is_file():
                    return self._send_json({"ok": False, "error": "File not found."}, 404)
                data = path.read_bytes()
                self._headers(200, content_type, len(data))
                try:
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass

            def _same_origin(self) -> bool:
                origin = str(self.headers.get("Origin") or "").strip()
                return not origin or origin.casefold() == f"http://{self.headers.get('Host', '')}".casefold()

            def do_GET(self) -> None:
                url = urlparse(self.path)
                if url.path in {"/", "/mouse"}:
                    return self._send_file("phone.html", "text/html; charset=utf-8")
                if url.path == "/phone.css":
                    return self._send_file("phone.css", "text/css; charset=utf-8")
                if url.path == "/phone.js":
                    return self._send_file("phone.js", "text/javascript; charset=utf-8")
                if url.path == "/api/mouse/state":
                    if not owner.controller.snapshot().get("enabled"):
                        return self._send_json({"ok": True, "enabled": False})
                    token = parse_qs(url.query).get("token", [""])[0]
                    try:
                        return self._send_json(owner.controller.handle_http({"op": "state", "token": token}))
                    except PermissionError as error:
                        return self._send_json({"ok": False, "enabled": False, "error": str(error)}, 403)
                if url.path == "/health":
                    return self._send_json({"ok": True, "service": "MechAbode Peripherals"})
                return self._send_json({"ok": False, "error": "Not found."}, 404)

            def do_POST(self) -> None:
                url = urlparse(self.path)
                if url.path not in {"/api/mouse/pair", "/api/mouse/input"}:
                    return self._send_json({"ok": False, "error": "Not found."}, 404)
                if not self._same_origin():
                    return self._send_json({"ok": False, "error": "Cross-origin request denied."}, 403)
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                except ValueError:
                    size = 0
                if size < 1 or size > 8192:
                    return self._send_json({"ok": False, "error": "Request size is invalid."}, 413)
                try:
                    payload = json.loads(self.rfile.read(size).decode("utf-8"))
                    if not isinstance(payload, dict):
                        raise ValueError("Request must be a JSON object.")
                    if url.path.endswith("/pair"):
                        payload["op"] = payload.get("op") if payload.get("op") in {"pair", "handshake"} else "pair"
                    return self._send_json(owner.controller.handle_http(payload))
                except PermissionError as error:
                    return self._send_json({"ok": False, "error": str(error)}, 403)
                except (ValueError, TypeError, json.JSONDecodeError) as error:
                    return self._send_json({"ok": False, "error": str(error)}, 400)
                except Exception:
                    return self._send_json({"ok": False, "error": "The input could not be sent."}, 500)

        try:
            server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
            server.daemon_threads = True
            server.timeout = 0.25
            return server
        except OSError:
            return None

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            running = self._server is not None
            return {"running": running, "port": self.port if running else 0,
                    "ip": self.ip if running else "",
                    "wifi_url": f"http://{self.ip}:{self.port}/mouse" if running and self.ip else "",
                    "usb_url": f"http://127.0.0.1:{self.port}/mouse" if running else ""}

    def stop(self) -> None:
        with self._lock:
            server, thread = self._server, self._thread
            self._server = None
            self._thread = None
            self.port = 0
            self.ip = ""
        if server:
            server.shutdown()
            server.server_close()
        if thread and thread.is_alive():
            thread.join(timeout=2)
