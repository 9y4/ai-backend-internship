import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


STOCK = {"chair": 15, "sofa": 3, "desk": 6, "table": 0, "shelf": 2}


class SupplierHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        name = parse_qs(url.query).get("name", [""])[0].casefold()
        if url.path != "/stock" or name not in STOCK:
            self.send_error(404)
            return

        time.sleep(self.server.delay)
        body = json.dumps({"stock": STOCK[name]}).encode()
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            # The client may have timed out while waiting.
            return


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--delay", type=int, default=0, help="Wait this many seconds before replying")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", 9000), SupplierHandler) as server:
        server.delay = max(args.delay, 0)
        print("Mock supplier running on http://127.0.0.1:9000/stock")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
