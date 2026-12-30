#!/usr/bin/env python3
"""Capture server used to inspect what the lab sends.

Runs as the lab's "capture" service on the internal Docker network only. It is
not published to the host. It prints every request it receives, including the body.
Read its output with: docker compose logs -f capture
"""
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    server_version = "LabCapture/1.0"

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length).decode("utf-8", "replace")
        print("--- POST %s ---" % self.path, flush=True)
        for name, value in self.headers.items():
            print("%s: %s" % (name, value))
        print(body, flush=True)
        print("--- end of request ---", flush=True)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok": true}')

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"capture server: send a POST and it will be printed\n")

    def log_message(self, *_args):
        pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9099
    server = HTTPServer(("0.0.0.0", port), Handler)
    print("capture service (Lab by zayn-910) listening on port %d, internal network only" % port, flush=True)
    print("received requests will be printed here", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
