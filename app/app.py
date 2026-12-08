from http.server import HTTPServer, BaseHTTPRequestHandler
import socket

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        msg = f"Healthy! Served from {socket.gethostname()}\n"
        self.wfile.write(msg.encode())

HTTPServer(('0.0.0.0', 8080), Handler).serve_forever()
