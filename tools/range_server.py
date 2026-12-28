"""A small web server for the chapters that measure requests: it serves one folder on this computer, waits
before every answer as a distant server would, and counts what it sends.

    from range_server import serve
    store = serve("data/layouts", delay=0.2)
    store.url             address to read from
    store.sent            bytes sent, one entry per request (0 for HEAD); clear() it before a measurement
    store.stop()

It answers range requests, which Python's own http.server does not. It listens on 127.0.0.1 only.

To look at the live map of Chapters 19 and 20 on your own computer:

    python tools/range_server.py data/demo 8000        then open http://127.0.0.1:8000/
"""

import mimetypes
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

mimetypes.add_type("text/javascript", ".mjs")                          # browsers refuse modules of another type


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128                    # DuckDB opens many connections at once; the default of 5 refuses some

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], ConnectionError):          # a reader may hang up early: no problem
            super().handle_error(request, client_address)


class Store:
    def __init__(self, folder, delay, port=0):
        self.folder, self.delay, self.sent = Path(folder).resolve(), delay, []
        self.server = Server(("127.0.0.1", port), type("Handler", (Handler,), {"store": self}))
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    store = None

    def log_message(self, *args):
        pass

    def answer(self, with_body):
        time.sleep(self.store.delay)
        path = (self.store.folder / unquote(urlsplit(self.path).path).lstrip("/")).resolve()
        if path.is_dir() and path.is_relative_to(self.store.folder):
            path = path / "index.html"
        if not (path.is_relative_to(self.store.folder) and path.is_file()):
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        size = path.stat().st_size
        part = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        first, last = 0, size - 1
        if part and part[1]:
            first, last = int(part[1]), min(int(part[2] or size - 1), size - 1)
        elif part and part[2]:                                         # bytes=-100 asks for the last 100
            first = max(0, size - int(part[2]))
        self.store.sent.append(last - first + 1 if with_body else 0)
        self.send_response(206 if part else 200)
        self.send_header("Content-Type", mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(last - first + 1))
        if part:
            self.send_header("Content-Range", f"bytes {first}-{last}/{size}")
        self.end_headers()
        if with_body:
            with open(path, "rb") as file:
                file.seek(first)
                self.wfile.write(file.read(last - first + 1))

    def do_GET(self):
        self.answer(True)

    def do_HEAD(self):
        self.answer(False)


def serve(folder, delay=0.0):
    return Store(folder, delay)


if __name__ == "__main__":
    store = Store(sys.argv[1] if len(sys.argv) > 1 else ".", 0.0, int(sys.argv[2]) if len(sys.argv) > 2 else 8000)
    print(f"serving {store.folder} at {store.url}/  (Ctrl+C stops it)")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        store.stop()
