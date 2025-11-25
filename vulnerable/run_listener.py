from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse

class Listener(BaseHTTPRequestHandler):
    def do_GET(self):
        print("\n--- DATA RECEIVED ---")
        print("Path:", self.path)

        # Parse query params
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)

        print("Params:", params)
        print("---------------------\n")

        # Always respond OK
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 9000), Listener)
    print("Listening on http://127.0.0.1:9000/collect")
    server.serve_forever()
