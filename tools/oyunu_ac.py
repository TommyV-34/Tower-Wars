"""Oyunu yalnız bu bilgisayarda aç. Aynı klasör için tek sunucu kullan."""
import errno
import hashlib
from http.client import HTTPConnection, HTTPException
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import socket
import tempfile
from threading import Thread
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
HOST = "127.0.0.1"
PORT = 8766
SITE = hashlib.sha256(os.fsencode(os.path.normcase(str(ROOT)))).hexdigest()[:20]
PORT_FILE = Path(tempfile.gettempdir()) / ("KaleDuellosu-" + SITE + ".port")


class GameServer(ThreadingHTTPServer):
    allow_reuse_address = False
    request_queue_size = 128

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class GameFiles(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        # Serve the game, never directory listings, developer files or external links.
        path = Path(self.translate_path(self.path)).resolve()
        try:
            rel = path.relative_to(ROOT).as_posix()
        except ValueError:
            rel = ""
        if not path.is_file() or not (rel == "game.html" or rel.startswith(
                ("img/", "fonts/", "snd/", "Firtina/duello/"))):
            self.send_error(404)
            return None
        return super().send_head()

    def end_headers(self):
        self.send_header("X-Kale-Duellosu", SITE)
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


def is_game(port):
    connection = HTTPConnection(HOST, port, timeout=1)
    try:
        connection.request("HEAD", "/game.html")
        response = connection.getresponse()
        return response.status == 200 and response.getheader("X-Kale-Duellosu") == SITE
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def find_server():
    try:
        saved = int(PORT_FILE.read_text("ascii"))
    except (OSError, ValueError):
        saved = PORT
    if PORT <= saved <= 65535 and is_game(saved):
        return saved, None
    # Bind before launching the browser. A second click probes the occupied
    # socket and only reuses it if the served project matches this directory.
    for port in range(PORT, 65536):
        try:
            return port, GameServer((HOST, port), GameFiles)
        except OSError as exc:
            if exc.errno not in (errno.EADDRINUSE, errno.EACCES):
                raise
            if is_game(port):
                return port, None
    raise OSError("Boş bağlantı noktası bulunamadı.")


def open_browser(port):
    url = f"http://{HOST}:{port}/game.html"
    print(url, flush=True)
    if not webbrowser.open(url):
        print("Tarayıcı otomatik açılamadı. Yukarıdaki adresi tarayıcıda açın.")


def main():
    port, server = find_server()
    if server is None:
        open_browser(port)
        return
    with server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            if not is_game(port):
                raise OSError("Oyun dosyası sunucudan okunamadı.")
            PORT_FILE.write_text(str(port), encoding="ascii")
            print("Oyun açıkken bu pencereyi açık tutun. Kapatınca sunucu durur.")
            open_browser(port)
            thread.join()
        finally:
            server.shutdown()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except OSError as exc:
        raise SystemExit(f"Oyun açılamadı. {exc}")
